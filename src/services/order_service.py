from typing import List, Tuple
from fastapi import HTTPException, status
from datetime import datetime

from models.post import SalePost, Order, SummaryPost
from models.marketplace import Marketplace
from models.user import User
from repositories.order_repository import OrderRepository
from repositories.post_repository import PostRepository


class OrderService:
    @staticmethod
    async def get_order(user_id: int, order_id: int) -> dict:
        order = OrderRepository.get_order_with_details(order_id)
        if not order:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Order not found",
            )

        if not OrderRepository.check_order_owner(order_id, user_id):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You do not have access to this order",
            )

        post = SalePost(id=order["post_id"])
        marketplace = Marketplace(id=order["marketplace_id"])

        return {
            "id": order["id"],
            "marketplace_id": order["marketplace_id"],
            "post_id": order["post_id"],
            "buyer_id": order["buyer_id"],
            "order_text": order["order_text"],
            "visibility": order["visibility"],
            "status": order["status"],
            "created_at": order["created_at"].isoformat(),
            "buyer_name": order["buyer_name"],
            "marketplace_name": marketplace.name if marketplace else None,
            "post_title": post.title if post else None,
        }

    @staticmethod
    async def get_orders_by_post(
        user_id: int, post_id: int, visibility: str = "public"
    ) -> List[dict]:
        post = PostRepository.get_sale_post_by_id(post_id)
        if not post:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Post not found",
            )

        if post["status"] not in ["active", "closed"]:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Post is not available",
            )

        if not PostRepository.check_marketplace_member(post["marketplace_id"], user_id):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You are not a member of this marketplace",
            )

        if visibility == "public":
            orders = OrderRepository.get_orders_by_post(post_id, visibility="public")
        else:
            orders = OrderRepository.get_orders_by_post(post_id)

        results = []
        for order in orders:
            results.append(
                {
                    "id": order["id"],
                    "marketplace_id": order["marketplace_id"],
                    "post_id": order["post_id"],
                    "buyer_id": order["buyer_id"],
                    "order_text": order["order_text"],
                    "visibility": order["visibility"],
                    "status": order["status"],
                    "created_at": order["created_at"].isoformat(),
                }
            )

        return results

    @staticmethod
    async def get_orders_owner_view(user_id: int, post_id: int) -> List[dict]:
        post = PostRepository.get_sale_post_by_id(post_id)
        if not post:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Post not found",
            )

        if post["status"] == "deleted":
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Post has been deleted",
            )

        if not PostRepository.check_marketplace_member(post["marketplace_id"], user_id):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You are not a member of this marketplace",
            )

        if not PostRepository.check_post_owner(post_id, user_id):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Only post owner can view all orders",
            )

        orders = OrderRepository.get_orders_with_buyer_info(post_id)
        results = []
        for order in orders:
            results.append(
                {
                    "id": order["id"],
                    "post_id": order["post_id"],
                    "buyer_id": order["buyer_id"],
                    "buyer_name": order["buyer_name"],
                    "order_text": order["order_text"],
                    "visibility": order["visibility"],
                    "status": order["status"],
                    "created_at": order["created_at"].isoformat(),
                }
            )

        return results

    @staticmethod
    async def create_order(
        user_id: int, post_id: int, order_text: str, visibility: str
    ) -> dict:
        post = PostRepository.get_sale_post_by_id(post_id)
        if not post:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Post not found",
            )

        if post["status"] not in ["active", "closed"]:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Post is not available for ordering",
            )

        if post["status"] == "closed":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Cannot place order - post is closed",
            )

        if not PostRepository.check_marketplace_member(post["marketplace_id"], user_id):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You are not a member of this marketplace",
            )

        if post["post_type"] == "timed":
            current_time = datetime.utcnow()
            if post["start_time"] and post["start_time"] > current_time:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Order window has not started yet",
                )
            if post["end_time"] and post["end_time"] <= current_time:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Order window has ended",
                )

        order = OrderRepository.create_order(
            post["marketplace_id"],
            post_id,
            user_id,
            order_text,
            visibility,
            "pending",
        )

        return {
            "id": order["id"],
            "marketplace_id": order["marketplace_id"],
            "post_id": order["post_id"],
            "buyer_id": order["buyer_id"],
            "order_text": order["order_text"],
            "visibility": order["visibility"],
            "status": order["status"],
            "created_at": order["created_at"].isoformat(),
        }

    @staticmethod
    async def update_order(user_id: int, order_id: int, **kwargs) -> dict:
        order = OrderRepository.get_order_by_id(order_id)
        if not order:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Order not found",
            )

        if not OrderRepository.check_order_buyer(order_id, user_id):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Only order buyer can update this order",
            )

        post = PostRepository.get_sale_post_by_id(order["post_id"])
        if post and post["status"] == "closed":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Cannot modify order - post is closed",
            )

        updated_order = OrderRepository.update_order(order_id, **kwargs)

        if not updated_order:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Failed to update order",
            )

        return {
            "id": updated_order["id"],
            "marketplace_id": updated_order["marketplace_id"],
            "post_id": updated_order["post_id"],
            "buyer_id": updated_order["buyer_id"],
            "order_text": updated_order["order_text"],
            "visibility": updated_order["visibility"],
            "status": updated_order["status"],
            "created_at": updated_order["created_at"].isoformat(),
        }

    @staticmethod
    async def cancel_order(user_id: int, order_id: int) -> None:
        order = OrderRepository.get_order_by_id(order_id)
        if not order:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Order not found",
            )

        if not OrderRepository.check_order_buyer(order_id, user_id):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Only order buyer can cancel this order",
            )

        post = PostRepository.get_sale_post_by_id(order["post_id"])
        if post and post["status"] == "closed":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Cannot cancel order - post is closed",
            )

        if order["status"] not in ["pending", "confirmed"]:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Cannot cancel order - already fulfilled or expired",
            )

        OrderRepository.update_order_status(order_id, "cancelled")

    @staticmethod
    async def update_order_status_admin(
        admin_id: int, order_id: int, status: str
    ) -> dict:
        order = OrderRepository.get_order_by_id(order_id)
        if not order:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Order not found",
            )

        updated_order = OrderRepository.update_order_status(order_id, status)

        if not updated_order:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Failed to update order",
            )

        return {
            "id": updated_order["id"],
            "marketplace_id": updated_order["marketplace_id"],
            "post_id": updated_order["post_id"],
            "buyer_id": updated_order["buyer_id"],
            "order_text": updated_order["order_text"],
            "visibility": updated_order["visibility"],
            "status": updated_order["status"],
            "created_at": updated_order["created_at"].isoformat(),
        }

    @staticmethod
    async def get_all_orders_admin(
        status: str = None, limit: int = 100, offset: int = 0
    ) -> dict:
        orders, total = OrderRepository.get_all_orders_for_admin(status, limit, offset)

        results = []
        for order in orders:
            results.append(
                {
                    "id": order["id"],
                    "marketplace_id": order["marketplace_id"],
                    "marketplace_name": order["marketplace_name"],
                    "post_id": order["post_id"],
                    "post_title": order["post_title"],
                    "buyer_id": order["buyer_id"],
                    "buyer_name": order["buyer_name"],
                    "order_text": order["order_text"],
                    "visibility": order["visibility"],
                    "status": order["status"],
                    "created_at": order["created_at"].isoformat(),
                }
            )

        return {"orders": results, "total": total}


class TimedOrderService:
    @staticmethod
    async def auto_close_timed_posts(current_time: datetime) -> List[int]:
        posts_to_close = PostRepository.get_sale_posts_for_status("active")
        posts_to_close = [
            post
            for post in posts_to_close
            if post["post_type"] == "timed" and post["end_time"] <= current_time
        ]

        closed_post_ids = []
        for post in posts_to_close:
            PostRepository.close_sale_post(post["id"], "closed")
            closed_post_ids.append(post["id"])

        return closed_post_ids

    @staticmethod
    async def generate_order_summaries(post_id: int, closure_type: str) -> dict:
        post = PostRepository.get_sale_post_by_id(post_id)
        if not post:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Post not found",
            )

        if post["status"] != "closed":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Cannot generate summary - post is not closed",
            )

        orders = OrderRepository.get_all_orders_for_summary(post_id)

        visible_orders = []
        hidden_order_placeholders = []

        for order in orders:
            if order["visibility"] == "public":
                visible_orders.append(f"- {order['buyer_name']}: {order['order_text']}")
            else:
                hidden_order_placeholders.append(
                    f"- {order['buyer_name']} has placed an order"
                )

        summary_content_public = "Order Summary:\n\n"
        if visible_orders:
            summary_content_public += "Visible Orders:\n"
            summary_content_public += "\n".join(visible_orders)
            summary_content_public += "\n\n"
        if hidden_order_placeholders:
            summary_content_public += "Hidden Orders:\n"
            summary_content_public += "\n".join(hidden_order_placeholders)

        summary_content_owner = "Order Summary (Owner View):\n\n"
        summary_content_owner += f"Total Orders: {len(orders)}\n"
        summary_content_owner += f"Visible Orders: {len(visible_orders)}\n"
        summary_content_owner += f"Hidden Orders: {len(hidden_order_placeholders)}\n\n"
        summary_content_owner += "All Orders:\n"
        for order in orders:
            summary_content_owner += f"- {order['buyer_name']} ({order['visibility']}): {order['order_text']}\n"

        summary_content_owner += f"\nClosure Type: {closure_type}\n"
        summary_content_owner += f"Generated At: {current_time.isoformat()}"

        summary = OrderRepository.create_summary_post(
            marketplace_id=post["marketplace_id"],
            source_post_id=post["id"],
            summary_content_public=summary_content_public,
            summary_content_owner=summary_content_owner,
            closure_type=closure_type,
        )

        return {
            "id": summary["id"],
            "marketplace_id": summary["marketplace_id"],
            "source_post_id": summary["source_post_id"],
            "summary_content_public": summary["summary_content_public"],
            "summary_content_owner": summary["summary_content_owner"],
            "closure_type": summary["closure_type"],
            "generated_at": summary["generated_at"].isoformat(),
        }

    @staticmethod
    async def process_timed_order_closures(current_time: datetime) -> dict:
        closed_post_ids = await TimedOrderService.auto_close_timed_posts(current_time)

        summaries = []
        for post_id in closed_post_ids:
            summary = await TimedOrderService.generate_order_summaries(
                post_id, "automatic"
            )
            summaries.append(summary)

        return {"closed_posts": closed_post_ids, "summaries": summaries}

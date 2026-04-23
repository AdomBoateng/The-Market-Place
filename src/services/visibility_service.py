from typing import List
from fastapi import HTTPException, status

from models.post import Order, SummaryPost
from repositories.order_repository import OrderRepository


class VisibilityService:
    @staticmethod
    def get_visible_orders_summary(
        post_id: int, visibility: str = "public"
    ) -> List[dict]:
        orders = OrderRepository.get_orders_for_summary_generation(post_id, visibility)

        results = []
        for order in orders:
            results.append(
                {
                    "id": order["id"],
                    "buyer_id": order["buyer_id"],
                    "buyer_name": order["buyer_name"],
                    "order_text": order["order_text"],
                    "visibility": order["visibility"],
                    "status": order["status"],
                }
            )

        return results

    @staticmethod
    def get_hidden_orders_summary(post_id: int) -> List[dict]:
        orders = OrderRepository.get_orders_for_summary_generation(
            post_id, visibility="hidden"
        )

        results = []
        for order in orders:
            results.append(
                {
                    "id": order["id"],
                    "buyer_id": order["buyer_id"],
                    "buyer_name": order["buyer_name"],
                    "visibility": order["visibility"],
                    "placeholder_text": f"{order['buyer_name']} has placed an order",
                }
            )

        return results

    @staticmethod
    def get_all_orders_for_owner(post_id: int) -> List[dict]:
        orders = OrderRepository.get_all_orders_for_summary(post_id)

        results = []
        for order in orders:
            results.append(
                {
                    "id": order["id"],
                    "buyer_id": order["buyer_id"],
                    "buyer_name": order["buyer_name"],
                    "order_text": order["order_text"],
                    "visibility": order["visibility"],
                    "status": order["status"],
                }
            )

        return results

    @staticmethod
    def get_order_visibility_status(
        order: Order, user_id: int, post_owner_id: int
    ) -> dict:
        if order.buyer_id == user_id or post_owner_id == user_id:
            return {
                "is_owner": True,
                "can_view_full_order": True,
                "order_data": {
                    "id": order["id"],
                    "order_text": order["order_text"],
                    "visibility": order["visibility"],
                },
            }
        else:
            if order.visibility == "public":
                return {
                    "is_owner": False,
                    "can_view_full_order": False,
                    "public_data": {
                        "buyer_name": "Buyer",
                        "order_text": order["order_text"],
                    },
                }
            else:
                return {
                    "is_owner": False,
                    "can_view_full_order": False,
                    "public_data": {
                        "buyer_name": "Buyer",
                        "placeholder_text": "has placed an order",
                    },
                }

    @staticmethod
    def build_summary_content(post_id: int, owner_view: bool = False) -> tuple:
        if owner_view:
            orders = VisibilityService.get_all_orders_for_owner(post_id)
            content_owner = "Order Summary (Owner View):\n\n"
            content_owner += f"Total Orders: {len(orders)}\n\n"
            content_owner += "All Orders:\n"
            for order in orders:
                content_owner += (
                    f"- {order['buyer_name']} ({order['visibility']}): "
                    f"{order['order_text']}\n"
                )
            return ("", content_owner)
        else:
            visible_orders = VisibilityService.get_visible_orders_summary(
                post_id, visibility="public"
            )
            hidden_orders = VisibilityService.get_hidden_orders_summary(post_id)

            content_public = "Order Summary:\n\n"
            content_public += "Visible Orders:\n"
            for order in visible_orders:
                content_public += f"- {order['buyer_name']}: {order['order_text']}\n"

            if hidden_orders:
                content_public += "\nHidden Orders:\n"
                for order in hidden_orders:
                    content_public += f"- {order['placeholder_text']}\n"

            content_owner = "Order Summary (Owner View):\n\n"
            content_owner += (
                f"Total Orders: {len(visible_orders) + len(hidden_orders)}\n"
            )
            content_owner += f"Visible Orders: {len(visible_orders)}\n"
            content_owner += f"Hidden Orders: {len(hidden_orders)}\n\n"
            content_owner += "All Orders:\n"
            for order in visible_orders:
                content_owner += f"- {order['buyer_name']}: {order['order_text']}\n"
            for order in hidden_orders:
                content_owner += f"- {order['buyer_name']}: (hidden order)\n"

            return (content_public, content_owner)

    @staticmethod
    def get_summary_for_post(source_post_id: int, owner_view: bool = False) -> dict:
        summary = OrderRepository.get_summary_post_by_source(source_post_id)
        if not summary:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Summary not found for this post",
            )

        if owner_view:
            return {
                "id": summary["id"],
                "source_post_id": summary["source_post_id"],
                "summary_content": summary["summary_content_owner"],
                "closure_type": summary["closure_type"],
                "generated_at": summary["generated_at"].isoformat()
                if summary.get("generated_at")
                else None,
            }
        else:
            return {
                "id": summary["id"],
                "source_post_id": summary["source_post_id"],
                "summary_content": summary["summary_content_public"],
                "closure_type": summary["closure_type"],
                "generated_at": summary["generated_at"].isoformat()
                if summary.get("generated_at")
                else None,
            }

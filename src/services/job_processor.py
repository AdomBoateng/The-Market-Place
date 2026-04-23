from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional
import logging

from models.post import SalePost, Order, SummaryPost
from models.user import User
from models.marketplace import Marketplace, MarketplaceMembership

from models.scheduler import JobTask, JobType, JobEvent, JobStatus
from repositories.scheduler_repository import RedisJobRepository
from repositories.order_repository import OrderRepository

logger = logging.getLogger(__name__)


class JobProcessor:
    def __init__(self, redis_repo: RedisJobRepository):
        self.redis_repo = redis_repo

    async def process_job(self, job_data: Dict[str, Any]) -> bool:
        job_type = JobType(job_data["job_type"])

        try:
            if job_type == JobType.TIMED_ORDER_CLOSE:
                closed_posts = await self._process_timed_order_close(job_data)
                job_data["closed_posts"] = closed_posts
            elif job_type == JobType.SUMMARY_GENERATION:
                summary = await self._process_summary_generation(job_data)
                job_data["summary"] = summary
            elif job_type == JobType.NOTIFICATION_SEND:
                await self._process_notification_send(job_data)
            elif job_type == JobType.AUDIT_LOG_CREATE:
                await self._process_audit_log_create(job_data)
            else:
                logger.warning(f"Unknown job type: {job_type}")
                return False

            return True
        except Exception as e:
            logger.error(f"Error processing job: {e}")
            return False

    async def _process_timed_order_close(self, job_data: Dict[str, Any]) -> List[int]:
        post_id = job_data["payload"].get("post_id")

        post = SalePost.query().filter(SalePost.id == post_id).first()
        if not post:
            raise ValueError(f"Post not found: {post_id}")

        if post.status != "active":
            raise ValueError(f"Post is not active: {post_id}")

        if post.post_type != "timed":
            raise ValueError(f"Post is not a timed post: {post_id}")

        current_time = datetime.utcnow()
        if post.end_time and post.end_time > current_time:
            raise ValueError(f"End time not reached for post: {post_id}")

        post.status = "closed"
        post.flush()

        return [post_id]

    async def _process_summary_generation(
        self, job_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        post_id = job_data["payload"].get("source_post_id")
        closure_type = job_data["payload"].get("closure_type", "automatic")

        post = SalePost.query().filter(SalePost.id == post_id).first()
        if not post:
            raise ValueError(f"Post not found: {post_id}")

        orders = OrderRepository.get_all_orders_for_summary(post_id)

        visible_orders = []
        hidden_order_placeholders = []

        for order in orders:
            if order.visibility == "public":
                visible_orders.append(f"- {order.buyer_name}: {order.order_text}")
            else:
                hidden_order_placeholders.append(
                    f"- {order.buyer_name} has placed an order"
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
            summary_content_owner += (
                f"- {order.buyer_name} ({order.visibility}): {order.order_text}\n"
            )

        summary_content_owner += f"\nClosure Type: {closure_type}\n"
        summary_content_owner += f"Generated At: {datetime.utcnow().isoformat()}"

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
            "closure_type": summary["closure_type"],
            "generated_at": summary["generated_at"].isoformat()
            if summary.get("generated_at")
            else None,
        }

    async def _process_notification_send(self, job_data: Dict[str, Any]) -> None:
        event = JobEvent(job_data["payload"].get("event"))
        marketplace_id = job_data["payload"].get("marketplace_id")
        user_id = job_data["payload"].get("user_id")

        if event == JobEvent.MARKETPLACE_CREATED:
            await self._send_marketplace_created_notification(marketplace_id, user_id)
        elif event == JobEvent.MARKETPLACE_JOINED:
            await self._send_marketplace_joined_notification(marketplace_id, user_id)
        elif event == JobEvent.MARKETPLACE_LEFT:
            await self._send_marketplace_left_notification(marketplace_id, user_id)
        elif event == JobEvent.MARKETPLACE_DELETED:
            await self._send_marketplace_deleted_notification(marketplace_id)
        elif event == JobEvent.BUYER_BANNED:
            await self._send_buyer_banned_notification(marketplace_id, user_id)
        elif event == JobEvent.BUYER_UNBANNED:
            await self._send_buyer_unbanned_notification(marketplace_id, user_id)
        elif event == JobEvent.POST_CREATED:
            await self._send_post_created_notification(
                job_data["payload"].get("post_id")
            )
        elif event == JobEvent.POST_CLOSED:
            await self._send_post_closed_notification(
                job_data["payload"].get("post_id")
            )
        elif event == JobEvent.POST_MANUALLY_CLOSED:
            await self._send_post_manually_closed_notification(
                job_data["payload"].get("post_id")
            )
        elif event == JobEvent.ORDER_PLACED:
            await self._send_order_placed_notification(
                job_data["payload"].get("order_id")
            )
        elif event == JobEvent.SUMMARY_GENERATED:
            await self._send_summary_generated_notification(
                job_data["payload"].get("summary_id")
            )

    async def _process_audit_log_create(self, job_data: Dict[str, Any]) -> None:
        actor_type = job_data["payload"].get("actor_type")
        actor_id = job_data["payload"].get("actor_id")
        action = job_data["payload"].get("action")
        entity_type = job_data["payload"].get("entity_type")
        entity_id = job_data["payload"].get("entity_id")
        metadata = job_data["payload"].get("metadata", {})

        if actor_type == "user":
            user = User.query().filter(User.id == actor_id).first()
            if not user:
                raise ValueError(f"User not found: {actor_id}")

        if entity_type == "marketplace" and entity_id:
            marketplace = (
                Marketplace.query().filter(Marketplace.id == entity_id).first()
            )
            if not marketplace:
                raise ValueError(f"Marketplace not found: {entity_id}")

    async def _send_marketplace_created_notification(
        self, marketplace_id: int, user_id: int
    ) -> None:
        pass

    async def _send_marketplace_joined_notification(
        self, marketplace_id: int, user_id: int
    ) -> None:
        pass

    async def _send_marketplace_left_notification(
        self, marketplace_id: int, user_id: int
    ) -> None:
        pass

    async def _send_marketplace_deleted_notification(self, marketplace_id: int) -> None:
        pass

    async def _send_buyer_banned_notification(
        self, marketplace_id: int, user_id: int
    ) -> None:
        pass

    async def _send_buyer_unbanned_notification(
        self, marketplace_id: int, user_id: int
    ) -> None:
        pass

    async def _send_post_created_notification(self, post_id: int) -> None:
        pass

    async def _send_post_closed_notification(self, post_id: int) -> None:
        pass

    async def _send_post_manually_closed_notification(self, post_id: int) -> None:
        pass

    async def _send_order_placed_notification(self, order_id: int) -> None:
        pass

    async def _send_summary_generated_notification(self, summary_id: int) -> None:
        pass

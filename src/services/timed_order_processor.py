from datetime import datetime
from typing import Optional
import logging

from models.post import SalePost, Order
from models.user import User

from models.scheduler import JobTask, JobType, JobEvent, JobStatus
from repositories.scheduler_repository import RedisJobRepository
from src.config.scheduler_settings import scheduler_settings

logger = logging.getLogger(__name__)


class TimedOrderProcessor:
    def __init__(self, redis_repo: RedisJobRepository = None):
        self.redis_repo = redis_repo or RedisJobRepository()

    async def process_timed_order_windows() -> dict:
        current_time = datetime.utcnow()

        timed_posts = (
            SalePost.query()
            .filter(
                SalePost.post_type == "timed",
                SalePost.status == "active",
                SalePost.end_time <= current_time,
            )
            .all()
        )

        closed_post_ids = []
        for post in timed_posts:
            post.status = "closed"
            closed_post_ids.append(post["id"])

        post.flush()

        return {
            "closed_posts": closed_post_ids,
            "count": len(closed_post_ids),
        }

    async def generate_order_summaries_for_closed_posts() -> list:
        from repositories.order_repository import OrderRepository
        from models.post import SummaryPost

        closed_posts = (
            SalePost.query()
            .filter(SalePost.status == "closed")
            .filter(
                ~SalePost.session.query(SummaryPost)
                .filter(SummaryPost.source_post_id == SalePost.id)
                .exists()
            )
            .all()
        )

        summaries = []
        for post in closed_posts:
            orders = OrderRepository.get_all_orders_for_summary(post["id"])

            visible_orders = []
            hidden_order_placeholders = []

            for order in orders:
                if order["visibility"] == "public":
                    visible_orders.append(
                        f"- {order['buyer_name']}: {order['order_text']}"
                    )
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
            summary_content_owner += (
                f"Hidden Orders: {len(hidden_order_placeholders)}\n\n"
            )
            summary_content_owner += "All Orders:\n"
            for order in orders:
                summary_content_owner += f"- {order['buyer_name']} ({order['visibility']}): {order['order_text']}\n"

            summary_content_owner += f"\nClosure Type: automatic\n"
            summary_content_owner += f"Generated At: {datetime.utcnow().isoformat()}"

            summary = OrderRepository.create_summary_post(
                marketplace_id=post["marketplace_id"],
                source_post_id=post["id"],
                summary_content_public=summary_content_public,
                summary_content_owner=summary_content_owner,
                closure_type="automatic",
            )

            summaries.append(
                {
                    "id": summary["id"],
                    "marketplace_id": summary["marketplace_id"],
                    "source_post_id": summary["source_post_id"],
                    "closure_type": summary["closure_type"],
                    "generated_at": summary["generated_at"].isoformat()
                    if summary.get("generated_at")
                    else None,
                }
            )

        return summaries

    async def schedule_timed_order_closures(self) -> None:
        pass

    async def get_pending_timed_closures() -> list:
        current_time = datetime.utcnow()

        pending_closures = (
            SalePost.query()
            .filter(
                SalePost.post_type == "timed",
                SalePost.status == "active",
                SalePost.end_time <= current_time,
            )
            .all()
        )

        return pending_closures

    async def get_post_summary(post_id: int) -> Optional[dict]:
        post = SalePost.query().filter(SalePost.id == post_id).first()
        if not post:
            return None

        if post.status != "closed":
            return None

        summary = OrderRepository.get_summary_post_by_source(post_id)
        if not summary:
            return None

        return {
            "id": summary["id"],
            "marketplace_id": summary["marketplace_id"],
            "source_post_id": summary["source_post_id"],
            "summary_content_public": summary["summary_content_public"],
            "summary_content_owner": summary["summary_content_owner"],
            "closure_type": summary["closure_type"],
            "generated_at": summary["generated_at"].isoformat()
            if summary.get("generated_at")
            else None,
        }

    def check_post_end_time(post: SalePost, current_time: datetime) -> bool:
        if post.post_type != "timed":
            return False

        if not post.end_time:
            return False

        return post.end_time <= current_time

from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional
import logging

from models.post import SalePost, Order, SummaryPost

from models.scheduler import JobTask, JobType, JobEvent, JobStatus
from repositories.scheduler_repository import RedisJobRepository

logger = logging.getLogger(__name__)


class JobDispatcher:
    def __init__(self, redis_repo: RedisJobRepository = None):
        self.redis_repo = redis_repo or RedisJobRepository()

    async def dispatch_marketplace_created(
        self, marketplace_id: int, owner_id: int
    ) -> None:
        job = JobTask(
            job_type=JobType.NOTIFICATION_SEND,
            payload={
                "event": JobEvent.MARKETPLACE_CREATED.value,
                "marketplace_id": marketplace_id,
                "user_id": owner_id,
            },
        )
        self.redis_repo.store_job(job)

    async def dispatch_marketplace_joined(
        self, marketplace_id: int, user_id: int
    ) -> None:
        job = JobTask(
            job_type=JobType.NOTIFICATION_SEND,
            payload={
                "event": JobEvent.MARKETPLACE_JOINED.value,
                "marketplace_id": marketplace_id,
                "user_id": user_id,
            },
        )
        self.redis_repo.store_job(job)

    async def dispatch_marketplace_left(
        self, marketplace_id: int, user_id: int
    ) -> None:
        job = JobTask(
            job_type=JobType.NOTIFICATION_SEND,
            payload={
                "event": JobEvent.MARKETPLACE_LEFT.value,
                "marketplace_id": marketplace_id,
                "user_id": user_id,
            },
        )
        self.redis_repo.store_job(job)

    async def dispatch_marketplace_deleted(self, marketplace_id: int) -> None:
        job = JobTask(
            job_type=JobType.NOTIFICATION_SEND,
            payload={
                "event": JobEvent.MARKETPLACE_DELETED.value,
                "marketplace_id": marketplace_id,
            },
        )
        self.redis_repo.store_job(job)

    async def dispatch_buyer_banned(self, marketplace_id: int, user_id: int) -> None:
        job = JobTask(
            job_type=JobType.NOTIFICATION_SEND,
            payload={
                "event": JobEvent.BUYER_BANNED.value,
                "marketplace_id": marketplace_id,
                "user_id": user_id,
            },
        )
        self.redis_repo.store_job(job)

    async def dispatch_buyer_unbanned(self, marketplace_id: int, user_id: int) -> None:
        job = JobTask(
            job_type=JobType.NOTIFICATION_SEND,
            payload={
                "event": JobEvent.BUYER_UNBANNED.value,
                "marketplace_id": marketplace_id,
                "user_id": user_id,
            },
        )
        self.redis_repo.store_job(job)

    async def dispatch_post_created(self, post_id: int) -> None:
        job = JobTask(
            job_type=JobType.NOTIFICATION_SEND,
            payload={
                "event": JobEvent.POST_CREATED.value,
                "post_id": post_id,
            },
        )
        self.redis_repo.store_job(job)

    async def dispatch_post_closed(self, post_id: int) -> None:
        job = JobTask(
            job_type=JobType.NOTIFICATION_SEND,
            payload={
                "event": JobEvent.POST_CLOSED.value,
                "post_id": post_id,
            },
        )
        self.redis_repo.store_job(job)

    async def dispatch_post_manually_closed(self, post_id: int) -> None:
        job = JobTask(
            job_type=JobType.NOTIFICATION_SEND,
            payload={
                "event": JobEvent.POST_MANUALLY_CLOSED.value,
                "post_id": post_id,
            },
        )
        self.redis_repo.store_job(job)

    async def dispatch_order_placed(self, order_id: int) -> None:
        job = JobTask(
            job_type=JobType.NOTIFICATION_SEND,
            payload={
                "event": JobEvent.ORDER_PLACED.value,
                "order_id": order_id,
            },
        )
        self.redis_repo.store_job(job)

    async def dispatch_summary_generated(self, summary_id: int) -> None:
        job = JobTask(
            job_type=JobType.NOTIFICATION_SEND,
            payload={
                "event": JobEvent.SUMMARY_GENERATED.value,
                "summary_id": summary_id,
            },
        )
        self.redis_repo.store_job(job)

    async def enqueue_timed_order_closures(self, current_time: datetime) -> List[str]:
        timed_posts = (
            SalePost.query()
            .filter(
                SalePost.post_type == "timed",
                SalePost.status == "active",
                SalePost.end_time <= current_time,
            )
            .all()
        )

        job_ids = []
        for post in timed_posts:
            job = JobTask(
                job_type=JobType.TIMED_ORDER_CLOSE,
                payload={"post_id": post["id"]},
                scheduled_at=current_time,
            )
            job_id = self.redis_repo.store_job(job)
            job_ids.append(job_id)

            summary_job = JobTask(
                job_type=JobType.SUMMARY_GENERATION,
                payload={
                    "source_post_id": post["id"],
                    "closure_type": "automatic",
                },
                scheduled_at=current_time + timedelta(seconds=60),
            )
            summary_job_id = self.redis_repo.store_job(summary_job)
            job_ids.append(summary_job_id)

        return job_ids

    async def enqueue_audit_log_for_order_closure(self, post_id: int) -> None:
        job = JobTask(
            job_type=JobType.AUDIT_LOG_CREATE,
            payload={
                "actor_type": "system",
                "action": "order_closure",
                "entity_type": "sale_post",
                "entity_id": post_id,
                "metadata": {
                    "closure_type": "automatic",
                    "timestamp": datetime.utcnow().isoformat(),
                },
            },
        )
        self.redis_repo.store_job(job)

    async def get_job_status(self, job_id: str) -> Optional[Dict[str, Any]]:
        job_detail = self.redis_repo.redis_client.get(f"job_detail:{job_id}")
        if job_detail:
            import json

            return json.loads(job_detail.decode("utf-8"))
        return None

    async def get_job_queue_stats(self) -> Dict[str, int]:
        return self.redis_repo.get_all_queue_depths()

    async def get_failed_jobs(self, job_type: JobType = None) -> List[Dict[str, Any]]:
        return self.redis_repo.get_failed_jobs(job_type)

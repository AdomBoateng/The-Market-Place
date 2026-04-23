from enum import Enum
from datetime import datetime, timedelta
from typing import Optional, Dict, Any


class JobStatus(Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    RETRYING = "retrying"
    DEAD_LETTER = "dead_letter"


class JobType(Enum):
    TIMED_ORDER_CLOSE = "timed_order_close"
    SUMMARY_GENERATION = "summary_generation"
    NOTIFICATION_SEND = "notification_send"
    AUDIT_LOG_CREATE = "audit_log_create"
    CLEANUP_SESSIONS = "cleanup_sessions"
    DAILY_REPORT = "daily_report"
    CHECK_STUCK_JOBS = "check_stuck_jobs"


class JobEvent(Enum):
    MARKETPLACE_CREATED = "marketplace.created"
    MARKETPLACE_JOINED = "marketplace.joined"
    MARKETPLACE_LEFT = "marketplace.left"
    MARKETPLACE_DELETED = "marketplace.deleted"
    BUYER_BANNED = "buyer.banned"
    BUYER_UNBANNED = "buyer.unbanned"
    POST_CREATED = "post.created"
    POST_CLOSED = "post.closed"
    POST_MANUALLY_CLOSED = "post.manually_closed"
    ORDER_PLACED = "order.placed"
    SUMMARY_GENERATED = "summary.generated"


class JobTask:
    def __init__(
        self,
        job_type: JobType,
        payload: Dict[str, Any],
        scheduled_at: Optional[datetime] = None,
        trigger_event: Optional[JobEvent] = None,
        max_retries: int = 3,
        backoff_base_seconds: int = 60,
    ):
        self.job_type = job_type
        self.payload = payload
        self.scheduled_at = scheduled_at
        self.trigger_event = trigger_event
        self.max_retries = max_retries
        self.backoff_base_seconds = backoff_base_seconds
        self.status = JobStatus.PENDING
        self.retry_count = 0
        self.next_retry_at: Optional[datetime] = None
        self.created_at = datetime.utcnow()
        self.updated_at = self.created_at

    def to_dict(self) -> Dict[str, Any]:
        return {
            "job_type": self.job_type.value,
            "payload": self.payload,
            "scheduled_at": self.scheduled_at.isoformat()
            if self.scheduled_at
            else None,
            "trigger_event": self.trigger_event.value if self.trigger_event else None,
            "max_retries": self.max_retries,
            "backoff_base_seconds": self.backoff_base_seconds,
            "status": self.status.value,
            "retry_count": self.retry_count,
            "next_retry_at": self.next_retry_at.isoformat()
            if self.next_retry_at
            else None,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
        }

    def record_retry(self) -> None:
        self.retry_count += 1
        self.status = JobStatus.RETRYING
        self.updated_at = datetime.utcnow()
        self.next_retry_at = self._calculate_next_retry()

    def _calculate_next_retry(self) -> Optional[datetime]:
        if self.retry_count >= self.max_retries:
            return None
        backoff_seconds = self.backoff_base_seconds * (2**self.retry_count)
        return datetime.utcnow() + timedelta(seconds=backoff_seconds)

    def mark_failed(self) -> None:
        self.status = JobStatus.FAILED
        self.updated_at = datetime.utcnow()
        self.next_retry_at = None

    def mark_completed(self) -> None:
        self.status = JobStatus.COMPLETED
        self.updated_at = datetime.utcnow()
        self.next_retry_at = None

    def mark_dead_letter(self) -> None:
        self.status = JobStatus.DEAD_LETTER
        self.updated_at = datetime.utcnow()
        self.next_retry_at = None

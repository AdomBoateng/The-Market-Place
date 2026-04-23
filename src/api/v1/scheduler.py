from typing import List, Dict, Any
from datetime import datetime

from fastapi import APIRouter, HTTPException, status, Depends
from src.database.session import supabase
from models.scheduler import JobTask, JobStatus, JobType, JobEvent
from src.config.scheduler_settings import scheduler_settings
from services.cron_scheduler import CronJobScheduler

router = APIRouter(
    prefix="/scheduler",
    tags=["scheduler"],
    responses={404: {"description": "Not found"}},
)


@router.get("/status")
async def get_scheduler_status():
    return {
        "scheduler": "running",
        "redis_url": scheduler_settings.redis_url,
        "settings": {
            "default_retries": scheduler_settings.job_default_retry_attempts,
            "backoff_base_seconds": scheduler_settings.job_backoff_base_seconds,
            "queue_depth_warning": scheduler_settings.max_queue_depth_warning,
        },
    }


@router.get("/queues")
async def get_queue_status():
    redis_repo = JobDispatcher().redis_repo
    depths = redis_repo.get_all_queue_depths()

    return {
        "queue_depths": depths,
        "total_active_jobs": sum(depths.values()),
        "settings": {
            "max_queue_depth_warning": scheduler_settings.max_queue_depth_warning,
        },
    }


@router.get("/failed-jobs")
async def get_failed_jobs(job_type: str = None):
    redis_repo = JobDispatcher().redis_repo

    if job_type:
        try:
            jt = JobType(job_type)
            failed_jobs = redis_repo.get_failed_jobs(jt)
        except ValueError:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid job type: {job_type}",
            )
    else:
        failed_jobs = redis_repo.get_failed_jobs()

    return {
        "failed_jobs": failed_jobs,
        "count": len(failed_jobs),
    }


@router.post("/jobs/enqueue/timed-order-close")
async def enqueue_timed_order_close(
    post_id: int,
    end_time: datetime,
):
    from models.post import SalePost

    result = (
        supabase.client.table("posts").select("*").eq("id", post_id).single().execute()
    )
    post = result.data
    if not post:
        raise HTTPException(
            status_code=404,
            detail=f"Post not found: {post_id}",
        )

    dispatcher = JobDispatcher()
    job = JobTask(
        job_type=JobType.TIMED_ORDER_CLOSE,
        payload={"post_id": post_id},
        scheduled_at=end_time,
    )
    job_id = dispatcher.redis_repo.store_job(job)

    return {
        "job_id": job_id,
        "message": "Timed order close job scheduled",
        "post_id": post_id,
        "scheduled_at": end_time.isoformat(),
    }


@router.post("/jobs/enqueue/summary-generation")
async def enqueue_summary_generation(
    post_id: int,
    closure_type: str = "automatic",
):
    from models.post import SalePost

    result = (
        supabase.client.table("posts").select("*").eq("id", post_id).single().execute()
    )
    post = result.data
    if not post:
        raise HTTPException(
            status_code=404,
            detail=f"Post not found: {post_id}",
        )

    dispatcher = JobDispatcher()
    job = JobTask(
        job_type=JobType.SUMMARY_GENERATION,
        payload={
            "source_post_id": post_id,
            "closure_type": closure_type,
        },
        scheduled_at=datetime.utcnow() + datetime(seconds=60),
    )
    job_id = dispatcher.redis_repo.store_job(job)

    return {
        "job_id": job_id,
        "message": "Summary generation job scheduled",
        "post_id": post_id,
    }


@router.post("/jobs/enqueue/event")
async def enqueue_event_job(
    event: JobEvent,
    marketplace_id: int = None,
    user_id: int = None,
    post_id: int = None,
    order_id: int = None,
):
    dispatcher = JobDispatcher()

    payload = {"event": event.value}
    if marketplace_id:
        payload["marketplace_id"] = marketplace_id
    if user_id:
        payload["user_id"] = user_id
    if post_id:
        payload["post_id"] = post_id
    if order_id:
        payload["order_id"] = order_id

    job = JobTask(
        job_type=JobType.NOTIFICATION_SEND,
        payload=payload,
    )
    job_id = dispatcher.redis_repo.store_job(job)

    return {
        "job_id": job_id,
        "message": "Event job queued",
        "event": event.value,
    }


@router.get("/cron/stats")
async def get_cron_stats():
    cron_scheduler = CronJobScheduler()
    metrics = await cron_scheduler.get_queue_metrics()

    return {
        "queue_metrics": metrics,
    }


@router.post("/cron/run/cleanup-sessions")
async def run_cleanup_sessions():
    cron_scheduler = CronJobScheduler()

    result = await cron_scheduler.run_cleanup_expired_sessions()

    return {
        "success": True,
        "result": result,
    }


@router.get("/metrics")
async def get_scheduler_metrics():
    scheduler = Scheduler()
    depths = scheduler.get_queue_depths()

    failed_jobs = scheduler.get_failed_jobs()

    return {
        "queue_depths": depths,
        "failed_jobs_count": len(failed_jobs),
        "settings": {
            "default_retries": scheduler_settings.job_default_retry_attempts,
            "backoff_base_seconds": scheduler_settings.job_backoff_base_seconds,
            "max_queue_depth_warning": scheduler_settings.max_queue_depth_warning,
        },
    }

from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional
import asyncio
import logging
import signal

from models.scheduler import JobTask, JobType, JobEvent, JobStatus
from repositories.scheduler_repository import RedisJobRepository
from services.job_processor import JobProcessor
from src.config.scheduler_settings import scheduler_settings

logger = logging.getLogger(__name__)


class Scheduler:
    def __init__(self, redis_repo: RedisJobRepository = None):
        self.redis_repo = redis_repo or RedisJobRepository()
        self.job_processor = JobProcessor(self.redis_repo)
        self.running = False
        self.processors: Dict[JobType, asyncio.Task] = {}
        self.cron_tasks: Dict[str, asyncio.Task] = {}
        self.shutdown_event = asyncio.Event()

    async def start(self) -> None:
        self.running = True
        logger.info("Starting scheduler...")

        for job_type in JobType:
            if job_type not in [
                JobType.CLEANUP_SESSIONS,
                JobType.DAILY_REPORT,
                JobType.CHECK_STUCK_JOBS,
            ]:
                self.processors[job_type] = asyncio.create_task(
                    self._process_job_type(job_type)
                )

        self.cron_tasks["cleanup_sessions"] = asyncio.create_task(
            self._run_cron_cleanup_sessions()
        )
        self.cron_tasks["daily_report"] = asyncio.create_task(
            self._run_cron_daily_report()
        )
        self.cron_tasks["check_stuck_jobs"] = asyncio.create_task(
            self._run_cron_check_stuck_jobs()
        )

        loop = asyncio.get_event_loop()
        for sig in [signal.SIGTERM, signal.SIGINT]:
            loop.add_signal_handler(sig, lambda: asyncio.create_task(self.stop()))

    async def stop(self) -> None:
        logger.info("Stopping scheduler...")
        self.running = False

        self.shutdown_event.set()

        for processor in self.processors.values():
            processor.cancel()

        for cron_task in self.cron_tasks.values():
            cron_task.cancel()

        await asyncio.gather(
            *self.processors.values(), *self.cron_tasks.values(), return_exceptions=True
        )

        self.processors.clear()
        self.cron_tasks.clear()

        self.redis_repo.close()

        logger.info("Scheduler stopped")

    async def _process_job_type(self, job_type: JobType) -> None:
        while self.running:
            try:
                job_data = self.redis_repo.get_next_job(job_type)

                if job_data:
                    job_id = job_data.get("id")

                    if not self.redis_repo.create_lock(
                        f"job_{job_id}", ttl_seconds=300
                    ):
                        continue

                    try:
                        success = await self.job_processor.process_job(job_data)

                        if success:
                            self.redis_repo.mark_job_completed(job_id)
                            logger.info(f"Job {job_id} completed successfully")
                        else:
                            self.redis_repo.mark_job_failed(
                                job_id, "Job processing failed"
                            )
                            logger.warning(f"Job {job_id} failed")
                    finally:
                        self.redis_repo.release_lock(f"job_{job_id}")
                else:
                    await asyncio.sleep(1)
            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.error(f"Error in job processor for {job_type}: {e}")
                await asyncio.sleep(5)

    async def _run_cron_cleanup_sessions(self) -> None:
        while self.running:
            try:
                if not self.redis_repo.create_cron_lock("cleanup_sessions"):
                    await asyncio.sleep(
                        scheduler_settings.cron_cleanup_interval_seconds
                    )
                    continue

                logger.info("Running cleanup sessions job...")

                await self._cleanup_expired_sessions()

                self.redis_repo.release_lock("cleanup_sessions")

                await asyncio.sleep(scheduler_settings.cron_cleanup_interval_seconds)
            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.error(f"Error in cleanup sessions cron: {e}")
                self.redis_repo.release_lock("cleanup_sessions")
                await asyncio.sleep(300)

    async def _run_cron_daily_report(self) -> None:
        while self.running:
            try:
                if not self.redis_repo.create_cron_lock("daily_report"):
                    await asyncio.sleep(
                        scheduler_settings.cron_daily_report_interval_seconds
                    )
                    continue

                logger.info("Running daily report job...")

                await self._generate_daily_report()

                self.redis_repo.release_lock("daily_report")

                await asyncio.sleep(
                    scheduler_settings.cron_daily_report_interval_seconds
                )
            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.error(f"Error in daily report cron: {e}")
                self.redis_repo.release_lock("daily_report")
                await asyncio.sleep(300)

    async def _run_cron_check_stuck_jobs(self) -> None:
        while self.running:
            try:
                if not self.redis_repo.create_cron_lock("check_stuck_jobs"):
                    await asyncio.sleep(
                        scheduler_settings.cron_stuck_job_check_interval_seconds
                    )
                    continue

                logger.info("Checking for stuck jobs...")

                stuck_jobs = await self._find_stuck_jobs()

                for job_data in stuck_jobs:
                    job_id = job_data.get("id")
                    job_type = job_data.get("job_type")

                    logger.warning(f"Found stuck job: {job_id} of type {job_type}")

                    self.redis_repo.mark_job_failed(
                        job_id, "Job was stuck and restarted"
                    )

                self.redis_repo.release_lock("check_stuck_jobs")

                await asyncio.sleep(
                    scheduler_settings.cron_stuck_job_check_interval_seconds
                )
            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.error(f"Error in stuck jobs check cron: {e}")
                self.redis_repo.release_lock("check_stuck_jobs")
                await asyncio.sleep(300)

    async def _cleanup_expired_sessions(self) -> None:
        pass

    async def _generate_daily_report(self) -> None:
        pass

    async def _find_stuck_jobs(self) -> List[Dict[str, Any]]:
        stuck_jobs = []

        job_details = {}

        for job_type in JobType:
            if job_type in [
                JobType.CLEANUP_SESSIONS,
                JobType.DAILY_REPORT,
                JobType.CHECK_STUCK_JOBS,
            ]:
                continue

            queue_keys = [
                f"job_queue:{job_type.value}",
                f"retry_queue:{job_type.value}",
            ]

            for queue_key in queue_keys:
                job_ids = self.redis_repo.redis_client.lrange(queue_key, 0, -1)
                for job_id in job_ids:
                    job_id_str = job_id.decode("utf-8")
                    detail_key = f"job_detail:{job_id_str}"
                    job_data = self.redis_repo.redis_client.get(detail_key)
                    if job_data:
                        job_details[job_id_str] = job_data.decode("utf-8")

        now = datetime.utcnow()

        for job_id, job_data_str in job_details.items():
            job_data = job_data_str
            if isinstance(job_data_str, str):
                import json

                job_data = json.loads(job_data_str)

            status = job_data.get("status")
            if status in [JobStatus.RUNNING.value, JobStatus.RETRYING.value]:
                created_at = job_data.get("created_at")
                if created_at:
                    if isinstance(created_at, str):
                        created_at = datetime.fromisoformat(created_at)
                    if now - created_at > timedelta(hours=1):
                        stuck_jobs.append(job_data)

        return stuck_jobs

    async def enqueue_job(self, job: JobTask) -> str:
        return self.redis_repo.store_job(job)

    async def enqueue_timed_order_close(
        self, post_id: int, scheduled_at: datetime
    ) -> str:
        job = JobTask(
            job_type=JobType.TIMED_ORDER_CLOSE,
            payload={"post_id": post_id},
            scheduled_at=scheduled_at,
        )
        return await self.enqueue_job(job)

    async def enqueue_summary_generation(
        self, post_id: int, closure_type: str = "automatic"
    ) -> str:
        job = JobTask(
            job_type=JobType.SUMMARY_GENERATION,
            payload={
                "source_post_id": post_id,
                "closure_type": closure_type,
            },
            scheduled_at=datetime.utcnow() + timedelta(seconds=60),
        )
        return await self.enqueue_job(job)

    async def enqueue_notification(self, event: JobEvent, **payload) -> str:
        job = JobTask(
            job_type=JobType.NOTIFICATION_SEND,
            payload={"event": event.value, **payload},
        )
        return await self.enqueue_job(job)

    async def enqueue_audit_log(self, **payload) -> str:
        job = JobTask(
            job_type=JobType.AUDIT_LOG_CREATE,
            payload=payload,
        )
        return await self.enqueue_job(job)

    def get_queue_depths(self) -> Dict[str, int]:
        return self.redis_repo.get_all_queue_depths()

    def get_failed_jobs(self, job_type: JobType = None) -> List[Dict[str, Any]]:
        return self.redis_repo.get_failed_jobs(job_type)

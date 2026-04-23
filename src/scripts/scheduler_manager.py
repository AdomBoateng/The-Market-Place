#!/usr/bin/env python3
"""
Scheduler Management Script for Quantum Marketplace

This script provides utilities for managing the scheduler service including:
- Starting/stopping the scheduler
- Checking job status
- Viewing failed jobs
- Running cron jobs manually
"""

import asyncio
import argparse
import logging
import sys

from services.scheduler import Scheduler
from services.cron_scheduler import CronJobScheduler
from services.job_dispatcher import JobDispatcher
from models.scheduler import JobType

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)


async def start_scheduler():
    """Start the scheduler service"""
    scheduler = Scheduler()

    try:
        await scheduler.start()
        print("Scheduler started. Press Ctrl+C to stop.")

        while True:
            await asyncio.sleep(1)
    except KeyboardInterrupt:
        print("\nStopping scheduler...")
        await scheduler.stop()


async def show_queue_status():
    """Show queue status"""
    dispatcher = JobDispatcher()
    depths = dispatcher.redis_repo.get_all_queue_depths()

    print("\n=== Queue Status ===")
    for job_type, depth in depths.items():
        print(f"{job_type}: {depth} jobs")

    print(f"\nTotal active jobs: {sum(depths.values())}")


async def show_failed_jobs():
    """Show failed jobs"""
    dispatcher = JobDispatcher()

    print("\n=== Failed Jobs ===")
    failed_jobs = dispatcher.redis_repo.get_failed_jobs()

    if not failed_jobs:
        print("No failed jobs found.")
        return

    for job in failed_jobs:
        print(f"\nJob ID: {job.get('id')}")
        print(f"  Type: {job.get('job_type')}")
        print(f"  Retry Count: {job.get('retry_count', 0)}")
        print(f"  Status: {job.get('status')}")
        if job.get("error_message"):
            print(f"  Error: {job.get('error_message')}")


async def run_cron_job(cron_name: str):
    """Run a cron job manually"""
    cron_scheduler = CronJobScheduler()

    print(f"\n=== Running {cron_name} ===")

    if cron_name == "cleanup_sessions":
        result = await cron_scheduler.run_cleanup_expired_sessions()
        print(f"Results: {result}")
    elif cron_name == "daily_report":
        result = await cron_scheduler.run_generate_daily_report()
        print(f"Results: {result}")
    elif cron_name == "check_stuck_jobs":
        result = await cron_scheduler.run_cleanup_stuck_jobs()
        print(f"Results: {result}")
    else:
        print(f"Unknown cron job: {cron_name}")
        return

    print(f"\n{cron_name} completed successfully")


async def test_job_dispatch():
    """Test job dispatching"""
    dispatcher = JobDispatcher()

    print("\n=== Testing Job Dispatch ===")

    from models.post import SalePost

    job = JobTask(
        job_type=JobType.TIMED_ORDER_CLOSE,
        payload={"post_id": 1},
        scheduled_at=datetime.utcnow() + timedelta(hours=1),
    )

    job_id = dispatcher.redis_repo.store_job(job)
    print(f"Test job scheduled: {job_id}")


async def main():
    parser = argparse.ArgumentParser(description="Scheduler Management Script")
    parser.add_argument(
        "command",
        choices=["start", "status", "failed", "cron", "test"],
        help="Command to execute",
    )
    parser.add_argument(
        "--cron-job",
        "-j",
        choices=["cleanup_sessions", "daily_report", "check_stuck_jobs"],
        help="Cron job to run",
    )

    args = parser.parse_args()

    if args.command == "start":
        await start_scheduler()
    elif args.command == "status":
        await show_queue_status()
    elif args.command == "failed":
        await show_failed_jobs()
    elif args.command == "cron":
        if not args.cron_job:
            print("Error: --cron-job/-j is required for cron command")
            sys.exit(1)
        await run_cron_job(args.cron_job)
    elif args.command == "test":
        await test_job_dispatch()


if __name__ == "__main__":
    asyncio.run(main())

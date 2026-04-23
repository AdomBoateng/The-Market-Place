# Scheduler Module

The scheduler module handles background job processing for the Quantum Marketplace.

## Features

- **Background Job Scheduler**: Process jobs asynchronously using Redis queues
- **Timed Order Management**: Auto-close timed posts and generate summaries
- **Cron Jobs**: Regular maintenance tasks (cleanup, reports, stuck job detection)
- **Event Notifications**: Send notifications for marketplace events
- **Audit Logging**: Record important system actions

## Architecture

```
FastAPI API -> Job Dispatcher -> Scheduler -> Redis Queue -> Job Processor -> Database
```

## Job Types

### Timed Order Jobs
- `timed_order_close`: Auto-close timed posts when end_time is reached
- `summary_generation`: Generate order summary after post closure

### Notification Jobs
- `notification_send`: Send notifications for various events

### Audit Jobs
- `audit_log_create`: Record important actions

### Cron Jobs
- `cleanup_sessions`: Remove inactive sessions
- `daily_report`: Generate daily statistics
- `check_stuck_jobs`: Detect and reset stuck jobs

## Events

The scheduler tracks these events:
- marketplace.created
- marketplace.joined
- marketplace.left
- marketplace.deleted
- buyer.banned
- buyer.unbanned
- post.created
- post.closed
- post.manually_closed
- order.placed
- summary.generated

## Configuration

```python
scheduler_settings = SchedulerSettings(
    redis_url="redis://localhost:6379/0",
    job_default_retry_attempts=3,
    job_backoff_base_seconds=60,
    max_queue_depth_warning=1000,
)
```

## API Endpoints

### GET /scheduler/status
Get scheduler status and configuration.

### GET /scheduler/queues
Get queue depths for each job type.

### GET /scheduler/failed-jobs
Get failed jobs (optionally filtered by type).

### POST /scheduler/jobs/enqueue/timed-order-close
Schedule a timed order closure.

### POST /scheduler/jobs/enqueue/summary-generation
Schedule summary generation.

### POST /scheduler/jobs/enqueue/event
Queue an event notification.

### GET /scheduler/metrics
Get comprehensive metrics.

## Management Script

Use the scheduler manager script:

```bash
# Start the scheduler
python -m scripts.scheduler_manager start

# Check queue status
python -m scripts.scheduler_manager status

# View failed jobs
python -m scripts.scheduler_manager failed

# Run a cron job manually
python -m scripts.scheduler_manager cron --cron-job cleanup_sessions
```

## Retry Logic

Jobs have automatic retry with exponential backoff:
- Max retries: Configurable (default: 3)
- Backoff base: 60 seconds
- Failure threshold: After max retries, jobs move to dead letter queue

## Monitoring

Monitor queue health:
```python
from services.cron_scheduler import CronJobScheduler

cron = CronJobScheduler()
metrics = await cron.monitor_queue_health()

if metrics["queue_health"] == "critical":
    # Alert: queues are overloaded
    pass
```

## Troubleshooting

1. **Jobs not processing**: Check Redis connectivity
2. **Job duplicates**: Verify lock mechanism is working
3. **Dead letter queue**: Check error messages in failed jobs
4. **Stuck jobs**: Run check_stuck_jobs cron job

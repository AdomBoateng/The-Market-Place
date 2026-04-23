from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field


class SchedulerSettings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env", case_sensitive=False, extra="allow"
    )

    redis_url: str = Field(default="redis://localhost:6379/0")
    redis_connection_pool_size: int = Field(default=10)
    job_default_retry_attempts: int = Field(default=3)
    job_backoff_base_seconds: int = Field(default=60)
    job_monitoring_interval_seconds: int = Field(default=60)
    cron_cleanup_interval_seconds: int = Field(default=3600)
    cron_daily_report_interval_seconds: int = Field(default=86400)
    cron_stuck_job_check_interval_seconds: int = Field(default=300)
    dead_letter_queue_enabled: bool = Field(default=True)
    max_queue_depth_warning: int = Field(default=1000)


scheduler_settings = SchedulerSettings()


scheduler_settings = SchedulerSettings()

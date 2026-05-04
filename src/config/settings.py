from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env", case_sensitive=False, extra="allow"
    )

    app_name: str = "Quantum Marketplace API"
    debug: bool = False
    environment: str = "development"

    supabase_url: str = Field(default="https://svjgeaiowrfwoqmbxhzf.supabase.co")
    supabase_service_key: str = Field(default="")
    supabase_anon_key: str = Field(default="")
    supabase_db_name: str = Field(default="postgres")

    jwt_secret_key: str = Field(default="")
    jwt_algorithm: str = "HS256"
    access_token_expiry_minutes: int = Field(default=30)
    refresh_token_expiry_days: int = Field(default=7)

    bcrypt_rounds: int = Field(default=12)
 
    redis_url: str = Field(default="redis://localhost:6379/0")
 
    rate_limit_requests: int = Field(default=100)

    rate_limit_window_seconds: int = Field(default=300)

    otp_expiry_minutes: int = Field(default=10)

    supabase_storage_bucket: str = Field(default="marketplace-images")
    supabase_s3_endpoint_url: str = Field(
        default="https://svjgeaiowrfwoqmbxhzf.storage.supabase.co/storage/v1/s3"
    )
    use_s3_compatible_mode: bool = Field(default=False)
    max_upload_size_mb: int = Field(default=5)
    allowed_image_types: list = Field(
        default=["image/jpeg", "image/png", "image/gif", "image/webp"]
    )
    cors_origins: list = Field(default=[])


settings = Settings()

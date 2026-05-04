from fastapi import Request, HTTPException
from datetime import datetime, timedelta
import redis
from src.config.settings import settings
import time
 
redis_client = redis.from_url(settings.redis_url)
 
 
def get_client_ip(request: Request) -> str:
    return request.client.host
 
 
def rate_limit_middleware(request: Request, endpoint: str) -> None:
    client_ip = get_client_ip(request)
    key = f"rate_limit:{client_ip}:{endpoint}"
 
    current_count = redis_client.incr(key)
 
    if current_count == 1:
        redis_client.expire(key, settings.rate_limit_window_seconds)
 
    if current_count > settings.rate_limit_requests:
        ttl = redis_client.ttl(key)
        raise HTTPException(
            status_code=429,
            detail="Rate limit exceeded. Try again later.",
            headers={"Retry-After": str(ttl)},
        )
 
 
def cleanup_rate_limit_store() -> None:
    # Redis automatically handles expiration via TTL
    pass


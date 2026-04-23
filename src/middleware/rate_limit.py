from fastapi import Request, HTTPException
from datetime import datetime, timedelta
from collections import defaultdict
from src.config.settings import settings
import time

rate_limit_store = defaultdict(list)


def get_client_ip(request: Request) -> str:
    return request.client.host


def rate_limit_middleware(request: Request, endpoint: str) -> None:
    client_ip = get_client_ip(request)
    now = time.time()
    window_start = now - settings.rate_limit_window_seconds

    key = f"{client_ip}:{endpoint}"

    rate_limit_store[key] = [t for t in rate_limit_store[key] if t > window_start]

    if len(rate_limit_store[key]) >= settings.rate_limit_requests:
        retry_after = int(
            settings.rate_limit_window_seconds - (now - rate_limit_store[key][0])
        )
        raise HTTPException(
            status_code=429,
            detail="Rate limit exceeded. Try again later.",
            headers={"Retry-After": str(retry_after)},
        )

    rate_limit_store[key].append(now)


def cleanup_rate_limit_store() -> None:
    now = time.time()
    window_start = now - settings.rate_limit_window_seconds

    for key in list(rate_limit_store.keys()):
        rate_limit_store[key] = [t for t in rate_limit_store[key] if t > window_start]
        if not rate_limit_store[key]:
            del rate_limit_store[key]

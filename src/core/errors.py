from fastapi import HTTPException, status
from typing import Optional
import random
import string
import logging

logger = logging.getLogger(__name__)


class AuthError(HTTPException):
    """Base exception for authentication errors"""

    def __init__(self, detail: str, status_code: int = status.HTTP_401_UNAUTHORIZED):
        super().__init__(status_code=status_code, detail=detail)


class UserNotFoundError(AuthError):
    def __init__(self):
        super().__init__(detail="User not found", status_code=status.HTTP_404_NOT_FOUND)


class InvalidCredentialsError(AuthError):
    def __init__(self):
        super().__init__(
            detail="Invalid credentials", status_code=status.HTTP_401_UNAUTHORIZED
        )


class UserAlreadyExistsError(HTTPException):
    def __init__(self, field: str = "User"):
        super().__init__(
            status_code=status.HTTP_400_BAD_REQUEST, detail=f"{field} already exists"
        )


class TokenError(HTTPException):
    def __init__(self, detail: str = "Invalid token"):
        super().__init__(status_code=status.HTTP_401_UNAUTHORIZED, detail=detail)


class RateLimitError(HTTPException):
    def __init__(self, retry_after: int = 300):
        super().__init__(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Rate limit exceeded. Try again later.",
            headers={"Retry-After": str(retry_after)},
        )


def generate_otp(length: int = 6) -> str:
    return "".join(random.choices(string.digits, k=length))


def format_phone_number(phone: str) -> str:
    phone = phone.strip()
    if phone.startswith("0"):
        return "+233" + phone[1:]
    elif phone.startswith("+233"):
        return phone
    return phone

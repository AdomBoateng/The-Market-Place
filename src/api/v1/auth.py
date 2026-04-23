from fastapi import APIRouter, HTTPException, status, Request
from pydantic import ValidationError

from src.database.session import supabase
from schemas.auth import (
    UserRegisterRequest,
    UserLoginRequest,
    ForgotPasswordRequest,
    ResetPasswordRequest,
    VerifyPhoneRequest,
    VerifyEmailRequest,
)
from services.auth_service import (
    register_user,
    login_user,
    forgot_password,
    reset_password,
    verify_phone,
    verify_email,
    request_otp_phone,
    request_otp_email,
)
from middleware.rate_limit import rate_limit_middleware
import logging

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/register")
async def register(request: Request, register_request: UserRegisterRequest):
    rate_limit_middleware(request, "register")

    try:
        result = await register_user(supabase, register_request)
        logger.info(f"User registered: {result['user']['email']}")
        return result
    except Exception as e:
        logger.error(f"Registration failed: {str(e)}")
        raise


@router.post("/login")
async def login(request: Request, login_request: UserLoginRequest):
    rate_limit_middleware(request, "login")

    try:
        result = await login_user(supabase, login_request)
        logger.info(f"User logged in: {result['user']['email']}")
        return result
    except Exception as e:
        logger.error(f"Login failed: {str(e)}")
        raise


@router.post("/forgot-password")
async def forgot_password_endpoint(
    request: Request, forgot_password_request: ForgotPasswordRequest
):
    rate_limit_middleware(request, "forgot-password")

    try:
        result = await forgot_password(supabase, forgot_password_request.identifier)
        logger.info(
            f"Password reset requested for: {forgot_password_request.identifier}"
        )
        return result
    except Exception as e:
        logger.error(f"Forgot password failed: {str(e)}")
        raise


@router.post("/reset-password")
async def reset_password_endpoint(
    request: Request, reset_password_request: ResetPasswordRequest
):
    rate_limit_middleware(request, "reset-password")

    try:
        result = await reset_password(
            supabase,
            reset_password_request.token,
            reset_password_request.new_password,
        )
        logger.info(
            f"Password reset successful for token: {reset_password_request.token[:10]}..."
        )
        return result
    except Exception as e:
        logger.error(f"Reset password failed: {str(e)}")
        raise


@router.post("/verify-phone")
async def verifyPhone_endpoint(
    request: Request, verify_phone_request: VerifyPhoneRequest
):
    rate_limit_middleware(request, "verify-phone")

    try:
        result = await verify_phone(
            supabase,
            verify_phone_request.phone_number,
            verify_phone_request.otp,
        )
        logger.info(f"Phone verified: {verify_phone_request.phone_number}")
        return result
    except Exception as e:
        logger.error(f"Phone verification failed: {str(e)}")
        raise


@router.post("/verify-email")
async def verify_email_endpoint(
    request: Request, verify_email_request: VerifyEmailRequest
):
    rate_limit_middleware(request, "verify-email")

    try:
        result = await verify_email(
            supabase,
            verify_email_request.email,
            verify_email_request.token,
        )
        logger.info(f"Email verified: {verify_email_request.email}")
        return result
    except Exception as e:
        logger.error(f"Email verification failed: {str(e)}")
        raise


@router.post("/request-otp-phone")
async def request_otp_phone_endpoint(
    request: Request, phone_request: VerifyPhoneRequest
):
    rate_limit_middleware(request, "request-otp")

    try:
        result = await request_otp_phone(supabase, phone_request.phone_number)
        logger.info(f"OTP requested for: {phone_request.phone_number}")
        return result
    except Exception as e:
        logger.error(f"OTP request failed: {str(e)}")
        raise


@router.post("/request-otp-email")
async def request_otp_email_endpoint(
    request: Request, email_request: VerifyEmailRequest
):
    rate_limit_middleware(request, "request-otp")

    try:
        result = await request_otp_email(supabase, email_request.email)
        logger.info(f"OTP requested for: {email_request.email}")
        return result
    except Exception as e:
        logger.error(f"OTP email request failed: {str(e)}")
        raise

# Quantum Marketplace - Auth Module Tests

import pytest
from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from unittest.mock import MagicMock, patch

from services.auth_service import (
    register_user,
    login_user,
    forgot_password,
    reset_password,
    verify_phone,
    verify_email,
)
from models.user import User


class TestAuthModule:
    """Test suite for authentication module."""

    @pytest.mark.asyncio
    async def test_register_user_success(self, db_session):
        """Test successful user registration."""
        from schemas.auth import UserRegisterRequest

        request = UserRegisterRequest(
            full_name="John Doe",
            phone_number="0241234570",
            email="john@example.com",
            password="TestPass123!",
        )

        result = await register_user(db_session, request)

        assert "user" in result
        assert result["user"]["email"] == "john@example.com"
        assert result["user"]["phone_number"] == "0241234570"
        assert "access_token" in result
        assert "refresh_token" in result

    @pytest.mark.asyncio
    async def test_register_user_duplicate_email(self, db_session, user):
        """Test registration with duplicate email."""
        from schemas.auth import UserRegisterRequest
        from fastapi import HTTPException

        request = UserRegisterRequest(
            full_name="John Doe",
            phone_number="0241234571",
            email=user.email,
            password="TestPass123!",
        )

        with pytest.raises(HTTPException) as exc_info:
            await register_user(db_session, request)

        assert exc_info.value.status_code == status.HTTP_400_BAD_REQUEST
        assert "Email already registered" in str(exc_info.value.detail)

    @pytest.mark.asyncio
    async def test_register_user_duplicate_phone(self, db_session, user):
        """Test registration with duplicate phone number."""
        from schemas.auth import UserRegisterRequest

        request = UserRegisterRequest(
            full_name="John Doe",
            phone_number=user.phone_number,
            email="new@example.com",
            password="TestPass123!",
        )

        with pytest.raises(HTTPException) as exc_info:
            await register_user(db_session, request)

        assert exc_info.value.status_code == status.HTTP_400_BAD_REQUEST
        assert "Phone already registered" in str(exc_info.value.detail)

    @pytest.mark.asyncio
    async def test_register_user_invalid_email(self, db_session):
        """Test registration with invalid email format."""
        from schemas.auth import UserRegisterRequest

        request = UserRegisterRequest(
            full_name="John Doe",
            phone_number="0241234572",
            email="invalid-email",
            password="TestPass123!",
        )

        with pytest.raises(HTTPException) as exc_info:
            await register_user(db_session, request)

        assert exc_info.value.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY

    @pytest.mark.asyncio
    async def test_register_user_short_password(self, db_session):
        """Test registration with short password."""
        from schemas.auth import UserRegisterRequest

        request = UserRegisterRequest(
            full_name="John Doe",
            phone_number="0241234573",
            email="shortpass@example.com",
            password="short",
        )

        with pytest.raises(HTTPException) as exc_info:
            await register_user(db_session, request)

        assert exc_info.value.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY

    @pytest.mark.asyncio
    async def test_login_success(self, db_session, user):
        """Test successful login."""
        from schemas.auth import UserLoginRequest

        request = UserLoginRequest(identifier=user.email, password="TestPass123!")

        result = await login_user(db_session, request)

        assert "access_token" in result
        assert "refresh_token" in result
        assert result["user"]["email"] == user.email

    @pytest.mark.asyncio
    async def test_login_with_phone(self, db_session, user):
        """Test login with phone number."""
        from schemas.auth import UserLoginRequest

        request = UserLoginRequest(
            identifier=user.phone_number, password="TestPass123!"
        )

        result = await login_user(db_session, request)

        assert "access_token" in result
        assert result["user"]["phone_number"] == user.phone_number

    @pytest.mark.asyncio
    async def test_login_invalid_credentials(self, db_session):
        """Test login with invalid credentials."""
        from schemas.auth import UserLoginRequest
        from fastapi import HTTPException

        request = UserLoginRequest(
            identifier="nonexistent@example.com", password="WrongPass123!"
        )

        with pytest.raises(HTTPException) as exc_info:
            await login_user(db_session, request)

        assert exc_info.value.status_code == status.HTTP_401_UNAUTHORIZED
        assert "Invalid credentials" in str(exc_info.value.detail)

    @pytest.mark.asyncio
    async def test_login_wrong_password(self, db_session, user):
        """Test login with wrong password."""
        from schemas.auth import UserLoginRequest
        from fastapi import HTTPException

        request = UserLoginRequest(identifier=user.email, password="WrongPass123!")

        with pytest.raises(HTTPException) as exc_info:
            await login_user(db_session, request)

        assert exc_info.value.status_code == status.HTTP_401_UNAUTHORIZED

    @pytest.mark.asyncio
    async def test_forgot_password_success(self, db_session, user):
        """Test successful password reset request."""
        with patch("services.auth_service.send_password_reset_email") as mock_send:
            result = await forgot_password(db_session, user.email)

            assert result["message"] == "Password reset instructions sent"
            mock_send.assert_called_once()

    @pytest.mark.asyncio
    async def test_forgot_password_nonexistent_user(self, db_session):
        """Test password reset for nonexistent user."""
        with patch("services.auth_service.send_password_reset_email") as mock_send:
            result = await forgot_password(db_session, "nonexistent@example.com")

            assert result["message"] == "Password reset instructions sent"
            mock_send.assert_not_called()

    @pytest.mark.asyncio
    async def test_reset_password_success(self, db_session, user):
        """Test successful password reset."""
        from schemas.auth import ResetPasswordRequest
        from services.auth_service import create_password_reset_token

        token = create_password_reset_token(user.email)
        request = ResetPasswordRequest(token=token, new_password="NewPass123!")

        result = await reset_password(db_session, token, "NewPass123!")

        assert result["message"] == "Password reset successful"

        user = db_session.query(User).filter(User.id == user.id).first()
        assert user.verify_password("NewPass123!")

    @pytest.mark.asyncio
    async def test_reset_password_invalid_token(self, db_session):
        """Test password reset with invalid token."""
        from schemas.auth import ResetPasswordRequest
        from fastapi import HTTPException

        request = ResetPasswordRequest(
            token="invalid-token", new_password="NewPass123!"
        )

        with pytest.raises(HTTPException) as exc_info:
            await reset_password(db_session, "invalid-token", "NewPass123!")

        assert exc_info.value.status_code == status.HTTP_400_BAD_REQUEST
        assert "Invalid or expired token" in str(exc_info.value.detail)

    @pytest.mark.asyncio
    async def test_verify_phone_success(self, db_session, user):
        """Test successful phone verification."""
        from schemas.auth import VerifyPhoneRequest
        from unittest.mock import patch

        with patch("services.auth_service.verify_otp") as mock_verify:
            mock_verify.return_value = True

            request = VerifyPhoneRequest(phone_number=user.phone_number, otp="123456")

            result = await verify_phone(db_session, user.phone_number, "123456")

            assert result["message"] == "Phone verified successfully"
            assert result["user"]["phone_verified"] == True

    @pytest.mark.asyncio
    async def test_verify_phone_invalid_otp(self, db_session, user):
        """Test phone verification with invalid OTP."""
        from schemas.auth import VerifyPhoneRequest
        from fastapi import HTTPException

        with patch("services.auth_service.verify_otp") as mock_verify:
            mock_verify.return_value = False

            with pytest.raises(HTTPException) as exc_info:
                await verify_phone(db_session, user.phone_number, "000000")

            assert exc_info.value.status_code == status.HTTP_400_BAD_REQUEST
            assert "Invalid OTP" in str(exc_info.value.detail)

    @pytest.mark.asyncio
    async def test_verify_email_success(self, db_session, user):
        """Test successful email verification."""
        from schemas.auth import VerifyEmailRequest
        from unittest.mock import patch
        from services.auth_service import create_email_verification_token

        token = create_email_verification_token(user.email)

        with patch("services.auth_service.verify_email_token") as mock_verify:
            mock_verify.return_value = True

            result = await verify_email(db_session, user.email, token)

            assert result["message"] == "Email verified successfully"
            assert result["user"]["email_verified"] == True

    @pytest.mark.asyncio
    async def test_verify_email_invalid_token(self, db_session):
        """Test email verification with invalid token."""
        from schemas.auth import VerifyEmailRequest
        from fastapi import HTTPException

        with patch("services.auth_service.verify_email_token") as mock_verify:
            mock_verify.return_value = False

            with pytest.raises(HTTPException) as exc_info:
                await verify_email(db_session, "test@example.com", "invalid-token")

            assert exc_info.value.status_code == status.HTTP_400_BAD_REQUEST
            assert "Invalid or expired token" in str(exc_info.value.detail)

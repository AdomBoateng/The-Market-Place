from pydantic import BaseModel, Field, EmailStr
from typing import Optional


class UserRegisterRequest(BaseModel):
    full_name: str = Field(..., min_length=1, max_length=255)
    phone_number: str = Field(..., min_length=8, max_length=20)
    email: EmailStr = Field(...)
    password: str = Field(..., min_length=8, max_length=128)


class UserLoginRequest(BaseModel):
    identifier: str = Field(..., description="Phone number or email")
    password: str = Field(..., min_length=8, max_length=128)


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    user: dict


class ForgotPasswordRequest(BaseModel):
    identifier: str = Field(..., description="Phone number or email")


class ResetPasswordRequest(BaseModel):
    token: str = Field(...)
    new_password: str = Field(..., min_length=8, max_length=128)


class VerifyPhoneRequest(BaseModel):
    phone_number: str = Field(...)
    otp: Optional[str] = Field(None, description="OTP code for verification")


class VerifyEmailRequest(BaseModel):
    email: str = Field(...)
    token: Optional[str] = Field(None, description="Token for verification")


class UserResponse(BaseModel):
    id: int
    full_name: str
    phone_number: str
    email: str
    phone_verified: bool
    email_verified: bool
    status: str
    created_at: str

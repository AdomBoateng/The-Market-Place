from pydantic import BaseModel, Field, EmailStr
from typing import Optional
from datetime import datetime


class AdminLoginRequest(BaseModel):
    email: EmailStr = Field(...)
    password: str = Field(..., min_length=8, max_length=128)


class AdminRegisterRequest(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    email: EmailStr = Field(...)
    password: str = Field(..., min_length=8, max_length=128)
    role: str = Field(default="moderator", pattern="^(admin|moderator)$")


class AdminTokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    admin: dict


class AdminResponse(BaseModel):
    id: int
    name: str
    email: str
    role: str
    status: str
    created_at: str


class AdminListResponse(BaseModel):
    id: int
    name: str
    email: str
    role: str
    status: str
    created_at: str


class SuspendUserRequest(BaseModel):
    suspend: bool = Field(...)


class DeactivateMarketplaceRequest(BaseModel):
    deactivate: bool = Field(...)


class AuditLogFilter(BaseModel):
    actor_type: Optional[str] = Field(default=None, pattern="^(user|admin|system)$")
    entity_type: Optional[str] = Field(default=None)
    action: Optional[str] = Field(default=None)
    start_date: Optional[datetime] = Field(default=None)
    end_date: Optional[datetime] = Field(default=None)
    page: int = Field(default=1, ge=1)
    page_size: int = Field(default=50, ge=1, le=100)


class DashboardMetrics(BaseModel):
    total_users: int
    total_marketplaces: int
    active_marketplaces: int
    orders_today: int
    banned_users: int
    flagged_marketplaces: int

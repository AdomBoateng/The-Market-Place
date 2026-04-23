from pydantic import BaseModel
from datetime import datetime
from typing import Optional, List


class UserBase(BaseModel):
    full_name: str
    phone_number: str
    email: str


class UserCreate(UserBase):
    password: str


class UserUpdate(BaseModel):
    full_name: Optional[str] = None
    phone_number: Optional[str] = None
    email: Optional[str] = None
    profile_image_url: Optional[str] = None


class User(UserBase):
    id: int
    phone_verified: bool = False
    email_verified: bool = False
    status: str = "active"
    profile_image_url: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

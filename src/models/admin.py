from pydantic import BaseModel
from datetime import datetime
from typing import Optional


class AdminBase(BaseModel):
    name: str
    email: str
    password: str
    role: str = "moderator"


class AdminCreate(AdminBase):
    pass


class AdminUpdate(BaseModel):
    name: Optional[str] = None
    role: Optional[str] = None
    status: Optional[str] = None


class Admin(AdminBase):
    id: int
    status: str = "active"
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

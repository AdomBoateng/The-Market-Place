from pydantic import BaseModel, Field
from typing import Optional


class PermissionCheckRequest(BaseModel):
    marketplace_id: int = Field(..., gt=0)
    action: str = Field(..., min_length=1)


class PermissionCheckResponse(BaseModel):
    allowed: bool
    role: str
    permissions: dict


class RoleUpdateRequest(BaseModel):
    new_role: str = Field(..., pattern="^(owner|buyer)$")


class DemoteOwnerRequest(BaseModel):
    user_id: int = Field(..., gt=0)

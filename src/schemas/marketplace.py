from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


class MarketplaceCreateRequest(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    category_or_goods: str = Field(..., min_length=1, max_length=255)
    terms_and_conditions: Optional[str] = None


class MarketplaceJoinRequest(BaseModel):
    code: str = Field(..., min_length=1)


class MarketplaceResponse(BaseModel):
    id: int
    name: str
    category_or_goods: str
    unique_code: str
    status: str
    created_at: str
    updated_at: Optional[str] = None
    deleted_at: Optional[str] = None


class MarketplaceDetailResponse(BaseModel):
    id: int
    name: str
    category_or_goods: str
    terms_and_conditions: Optional[str] = None
    unique_code: str
    status: str
    owner_id: int
    owner_name: str
    created_at: str
    updated_at: Optional[str] = None
    deleted_at: Optional[str] = None


class MarketplaceMembershipResponse(BaseModel):
    id: int
    user_id: int
    full_name: str
    phone_number: str
    role: str
    status: str
    joined_at: str
    left_at: Optional[str] = None
    banned_at: Optional[str] = None


class MarketplaceListResponse(BaseModel):
    marketplaces: List[MarketplaceResponse]
    total: int


class BanRequest(BaseModel):
    user_id: int = Field(..., gt=0)


class UnbanRequest(BaseModel):
    user_id: int = Field(..., gt=0)

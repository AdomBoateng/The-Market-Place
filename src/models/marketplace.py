from pydantic import BaseModel
from datetime import datetime
from typing import Optional


class MarketplaceBase(BaseModel):
    name: str
    category_or_goods: str
    terms_and_conditions: Optional[str] = None


class MarketplaceCreate(MarketplaceBase):
    pass


class MarketplaceUpdate(BaseModel):
    name: Optional[str] = None
    category_or_goods: Optional[str] = None
    terms_and_conditions: Optional[str] = None


class Marketplace(MarketplaceBase):
    id: int
    owner_id: int
    unique_code: str
    status: str = "active"
    created_at: datetime
    updated_at: datetime
    deleted_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class MarketplaceMembershipBase(BaseModel):
    marketplace_id: int
    user_id: int


class MarketplaceMembershipCreate(MarketplaceMembershipBase):
    role: str = "buyer"


class MarketplaceMembership(MarketplaceMembershipBase):
    id: int
    role: str = "buyer"
    status: str = "active"
    joined_at: datetime
    left_at: Optional[datetime] = None
    banned_at: Optional[datetime] = None

    class Config:
        from_attributes = True

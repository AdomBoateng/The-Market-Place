from pydantic import BaseModel
from datetime import datetime
from typing import Optional, List


class SalePostBase(BaseModel):
    marketplace_id: int
    owner_id: int
    title: str
    description: Optional[str] = None
    image_urls: Optional[List[str]] = None
    payment_method: Optional[str] = None
    payment_timing: Optional[str] = None
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None


class SalePostCreate(SalePostBase):
    post_type: str = "standard"
    title: str


class SalePostUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    image_urls: Optional[List[str]] = None
    payment_method: Optional[str] = None
    payment_timing: Optional[str] = None
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None


class SalePost(SalePostBase):
    id: int
    post_type: str = "standard"
    status: str = "active"
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class OrderBase(BaseModel):
    marketplace_id: int
    post_id: int
    buyer_id: int
    order_text: str
    visibility: str = "public"


class OrderCreate(OrderBase):
    status: str = "pending"


class OrderUpdate(BaseModel):
    order_text: Optional[str] = None
    visibility: Optional[str] = None
    status: Optional[str] = None


class Order(OrderBase):
    id: int
    status: str = "pending"
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class SummaryPostBase(BaseModel):
    marketplace_id: int
    source_post_id: int
    summary_content_public: str
    summary_content_owner: str


class SummaryPostCreate(SummaryPostBase):
    closure_type: str = "automatic"


class SummaryPost(SummaryPostBase):
    id: int
    closure_type: str = "automatic"
    generated_at: datetime

    class Config:
        from_attributes = True

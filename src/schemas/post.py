from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


class SalePostCreateRequest(BaseModel):
    marketplace_id: int = Field(..., gt=0)
    post_type: str = Field(default="standard", pattern="^(standard|timed)$")
    title: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None
    image_urls: Optional[List[str]] = None
    payment_method: Optional[str] = Field(default=None, pattern="^(cash|momo|both)$")
    payment_timing: Optional[str] = Field(
        default=None, pattern="^(before|after|flexible)$"
    )
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None


class SalePostResponse(BaseModel):
    id: int
    marketplace_id: int
    owner_id: int
    post_type: str
    title: str
    description: Optional[str]
    image_urls: Optional[List[str]]
    payment_method: Optional[str]
    payment_timing: Optional[str]
    start_time: Optional[str]
    end_time: Optional[str]
    status: str
    created_at: str
    updated_at: Optional[str] = None

    class Config:
        from_attributes = True


class SalePostListResponse(BaseModel):
    posts: List[SalePostResponse]
    total: int


class OrderCreateRequest(BaseModel):
    post_id: int = Field(..., gt=0)
    order_text: str = Field(..., min_length=1)
    visibility: str = Field(default="public", pattern="^(public|hidden)$")


class OrderResponse(BaseModel):
    id: int
    marketplace_id: int
    post_id: int
    buyer_id: int
    order_text: str
    visibility: str
    status: str
    created_at: str
    updated_at: Optional[str] = None

    class Config:
        from_attributes = True


class OrderListResponse(BaseModel):
    orders: List[OrderResponse]
    total: int


class OrderOwnerViewResponse(BaseModel):
    id: int
    post_id: int
    buyer_id: int
    buyer_name: str
    order_text: str
    visibility: str
    status: str
    created_at: str

    class Config:
        from_attributes = True


class SalePostCloseResponse(BaseModel):
    success: bool
    post_id: int
    status: str
    message: Optional[str] = None


class PostUpdateRequest(BaseModel):
    title: Optional[str] = Field(default=None, min_length=1, max_length=255)
    description: Optional[str] = None
    image_urls: Optional[List[str]] = None
    payment_method: Optional[str] = Field(default=None, pattern="^(cash|momo|both)$")
    payment_timing: Optional[str] = Field(
        default=None, pattern="^(before|after|flexible)$"
    )
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None


class OrderVisibilitySummaryRequest(BaseModel):
    post_id: int = Field(..., gt=0)
    visibility: str = Field(default="public", pattern="^(public|hidden)$")


class OrderSummaryGenerationRequest(BaseModel):
    post_id: int = Field(..., gt=0)
    closure_type: str = Field(..., pattern="^(manual|automatic)$")


class OrderSummaryResponse(BaseModel):
    id: int
    marketplace_id: int
    source_post_id: int
    summary_content_public: str
    summary_content_owner: str
    closure_type: str
    generated_at: str

    class Config:
        from_attributes = True

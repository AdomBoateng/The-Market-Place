from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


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


class OrderUpdateRequest(BaseModel):
    order_text: Optional[str] = Field(default=None, min_length=1)
    visibility: Optional[str] = Field(default=None, pattern="^(public|hidden)$")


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


class OrderStatusUpdateRequest(BaseModel):
    status: str = Field(
        ..., pattern="^(pending|confirmed|fulfilled|cancelled|expired)$"
    )


class OrderSummaryGenerationRequest(BaseModel):
    post_id: int = Field(..., gt=0)
    closure_type: str = Field(..., pattern="^(manual|automatic)$")


class AdminOrderResponse(BaseModel):
    id: int
    marketplace_id: int
    marketplace_name: str
    post_id: int
    post_title: str
    buyer_id: int
    buyer_name: str
    order_text: str
    visibility: str
    status: str
    created_at: str

    class Config:
        from_attributes = True


class AdminOrderListResponse(BaseModel):
    orders: List[AdminOrderResponse]
    total: int

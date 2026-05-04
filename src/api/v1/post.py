from fastapi import APIRouter, HTTPException, status, Depends, Request
from typing import Optional

from src.database.session import supabase
from schemas.post import (
    SalePostCreateRequest,
    SalePostResponse,
    SalePostListResponse,
    OrderCreateRequest,
    OrderResponse,
    OrderListResponse,
    SalePostCloseResponse,
    PostUpdateRequest,
    OrderVisibilitySummaryRequest,
    OrderSummaryGenerationRequest,
    OrderSummaryResponse,
)
from services.post_service import (
    create_sale_post,
    get_sale_posts,
    get_sale_post,
    update_sale_post,
    delete_sale_post,
    close_sale_post,
    place_order,
    get_orders,
    get_orders_owner_view,
    update_order_status_service,
)
from services.order_service import OrderService, TimedOrderService
from services.visibility_service import VisibilityService
from middleware.rate_limit import rate_limit_middleware
from core.jwt import verify_token
import logging

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/posts", tags=["Posts"])


def get_current_user(token: Optional[str] = None):
    if not token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required",
        )

    try:
        payload = verify_token(token)
        user_id = payload.get("user_id")
        if not user_id:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token payload",
            )

        from models.user import User

        result = (
            supabase.client.table("users")
            .select("id, full_name, email")
            .eq("id", user_id)
            .single()
            .execute()
        )
        user = result.data
        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="User not found",
            )

        return {
            "id": user["id"],
            "full_name": user["full_name"],
            "email": user["email"],
        }
    except Exception as e:
        logger.error(f"Token verification failed: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
        )


@router.post("/marketplaces/{marketplace_id}", response_model=SalePostResponse)
async def create_post(
    request: Request,
    marketplace_id: int,
    post_request: SalePostCreateRequest,
    current_user: dict = Depends(get_current_user),
):
    rate_limit_middleware(request, "create_post")

    try:
        result = await create_sale_post(
            supabase.client, current_user["id"], post_request
        )
        logger.info(f"Sale post created: {result.id} by user: {current_user['id']}")
        return result
    except Exception as e:
        logger.error(f"Sale post creation failed: {str(e)}")
        raise


@router.get("/marketplaces/{marketplace_id}", response_model=SalePostListResponse)
async def get_posts(
    request: Request,
    marketplace_id: int,
    current_user: dict = Depends(get_current_user),
    limit: int = 10,
    offset: int = 0,
):
    rate_limit_middleware(request, "get_posts")
 
    try:
        result = await get_sale_posts(
            supabase.client, current_user["id"], marketplace_id, limit=limit, offset=offset
        )
        return result
    except Exception as e:
        logger.error(f"Get posts failed: {str(e)}")
        raise



@router.get("/{post_id}", response_model=SalePostResponse)
async def get_post(
    request: Request,
    post_id: int,
    current_user: dict = Depends(get_current_user),
):
    rate_limit_middleware(request, "get_post")

    try:
        result = await get_sale_post(supabase.client, current_user["id"], post_id)
        return result
    except Exception as e:
        logger.error(f"Get post failed: {str(e)}")
        raise


@router.patch("/{post_id}", response_model=SalePostResponse)
async def update_post(
    request: Request,
    post_id: int,
    post_request: PostUpdateRequest,
    current_user: dict = Depends(get_current_user),
):
    rate_limit_middleware(request, "update_post")

    try:
        result = await update_sale_post(
            supabase.client, current_user["id"], post_id, post_request
        )
        logger.info(f"Sale post updated: {post_id}")
        return result
    except Exception as e:
        logger.error(f"Sale post update failed: {str(e)}")
        raise


@router.delete("/{post_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_post(
    request: Request,
    post_id: int,
    current_user: dict = Depends(get_current_user),
):
    rate_limit_middleware(request, "delete_post")

    try:
        await delete_sale_post(supabase.client, current_user["id"], post_id)
        logger.info(f"Sale post deleted: {post_id}")
    except Exception as e:
        logger.error(f"Sale post deletion failed: {str(e)}")
        raise


@router.post("/{post_id}/close", response_model=SalePostCloseResponse)
async def close_post(
    request: Request,
    post_id: int,
    manual: bool = True,
    current_user: dict = Depends(get_current_user),
):
    rate_limit_middleware(request, "close_post")

    try:
        result = await close_sale_post(
            supabase.client, current_user["id"], post_id, manual
        )
        logger.info(f"Sale post closed: {post_id}")
        return result
    except Exception as e:
        logger.error(f"Close post failed: {str(e)}")
        raise


@router.post("", response_model=OrderResponse)
async def place_order_endpoint(
    request: Request,
    order_request: OrderCreateRequest,
    current_user: dict = Depends(get_current_user),
):
    rate_limit_middleware(request, "place_order")

    try:
        result = await place_order(supabase.client, current_user["id"], order_request)
        logger.info(f"Order placed: {result.id} for post: {result.post_id}")
        return result
    except Exception as e:
        logger.error(f"Place order failed: {str(e)}")
        raise


@router.get("/{post_id}/orders", response_model=OrderListResponse)
async def get_orders(
    request: Request,
    post_id: int,
    current_user: dict = Depends(get_current_user),
    limit: int = 10,
    offset: int = 0,
):
    rate_limit_middleware(request, "get_orders")
 
    try:
        result = await get_orders(
            supabase.client, current_user["id"], post_id, limit=limit, offset=offset
        )
        return result
    except Exception as e:
        logger.error(f"Get orders failed: {str(e)}")
        raise



@router.get("/{post_id}/orders/owner-view", response_model=OrderListResponse)
async def get_orders_owner_view_endpoint(
    request: Request,
    post_id: int,
    current_user: dict = Depends(get_current_user),
    limit: int = 10,
    offset: int = 0,
):
    rate_limit_middleware(request, "get_orders_owner_view")
 
    try:
        result = await get_orders_owner_view(
            supabase.client, current_user["id"], post_id, limit=limit, offset=offset
        )
        return result
    except Exception as e:
        logger.error(f"Get orders (owner view) failed: {str(e)}")
        raise



@router.patch("/orders/{order_id}/status", response_model=OrderResponse)
async def update_order_status(
    request: Request,
    order_id: int,
    status: str,
    current_user: dict = Depends(get_current_user),
):
    rate_limit_middleware(request, "update_order_status")

    try:
        result = await update_order_status_service(
            supabase.client, current_user["id"], order_id, status
        )
        logger.info(f"Order status updated: {order_id} to {status}")
        return result
    except Exception as e:
        logger.error(f"Update order status failed: {str(e)}")
        raise


@router.get("/{post_id}/orders/visibility-summary", response_model=OrderListResponse)
async def get_orders_with_visibility_summary(
    request: Request,
    post_id: int,
    visibility: str = "public",
    current_user: dict = Depends(get_current_user),
    limit: int = 10,
    offset: int = 0,
):
    rate_limit_middleware(request, "get_orders_visibility_summary")
 
    try:
        from services.post_service import get_orders
 
        result = await get_orders(
            supabase.client, current_user["id"], post_id, visibility, limit=limit, offset=offset
        )
        return result
    except Exception as e:
        logger.error(f"Get orders with visibility summary failed: {str(e)}")
        raise



@router.post("/{post_id}/summary/generate", response_model=OrderSummaryResponse)
async def generate_order_summary(
    request: Request,
    post_id: int,
    summary_request: OrderSummaryGenerationRequest,
    current_user: dict = Depends(get_current_user),
):
    rate_limit_middleware(request, "generate_order_summary")

    try:
        result = await TimedOrderService.generate_order_summaries(
            supabase.client, post_id, summary_request.closure_type
        )
        logger.info(f"Order summary generated for post: {post_id}")
        return result
    except Exception as e:
        logger.error(f"Generate order summary failed: {str(e)}")
        raise


@router.get("/{post_id}/summary", response_model=OrderSummaryResponse)
async def get_order_summary(
    request: Request,
    post_id: int,
    owner_view: bool = False,
    current_user: dict = Depends(get_current_user),
):
    rate_limit_middleware(request, "get_order_summary")

    try:
        result = await VisibilityService.get_summary_for_post(
            supabase.client, post_id, owner_view
        )
        return result
    except Exception as e:
        logger.error(f"Get order summary failed: {str(e)}")
        raise


@router.get("/summary/visible-orders", response_model=list)
async def get_visible_orders_summary(
    request: Request,
    visibility: str = "public",
    current_user: dict = Depends(get_current_user),
):
    rate_limit_middleware(request, "get_visible_orders_summary")

    try:
        from services.visibility_service import VisibilityService

        result = VisibilityService.get_visible_orders_summary(
            supabase.client, visibility
        )
        return result
    except Exception as e:
        logger.error(f"Get visible orders summary failed: {str(e)}")
        raise


@router.post("/orders/bulk-status", response_model=list)
async def update_orders_status_bulk(
    request: Request,
    order_ids: list,
    status: str,
    current_user: dict = Depends(get_current_user),
):
    rate_limit_middleware(request, "update_orders_status_bulk")

    try:
        from services.order_service import OrderService
        from repositories.order_repository import OrderRepository

        results = []
        for order_id in order_ids:
            result = await OrderService.update_order_status_admin(
                supabase.client, current_user["id"], order_id, status
            )
            results.append(result)
        logger.info(f"Updated {len(order_ids)} orders to status: {status}")
        return results
    except Exception as e:
        logger.error(f"Bulk update order status failed: {str(e)}")
        raise

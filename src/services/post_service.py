from typing import List, Optional
from fastapi import HTTPException, status
from datetime import datetime
from models.post import SalePost, Order, SummaryPost
from models.marketplace import Marketplace, MarketplaceMembership
from repositories.post_repository import PostRepository
from repositories.order_repository import OrderRepository
from schemas.post import (
    SalePostCreateRequest,
    SalePostResponse,
    SalePostListResponse,
    OrderCreateRequest,
    OrderResponse,
    OrderOwnerViewResponse,
    SalePostCloseResponse,
    PostUpdateRequest,
    OrderListResponse,
)


async def create_sale_post(
    user_id: int, request: SalePostCreateRequest
) -> SalePostResponse:
    marketplace = PostRepository.get_marketplace_by_id(request.marketplace_id)
    if not marketplace:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Marketplace not found",
        )

    if marketplace.status == "deleted":
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Marketplace has been deleted",
        )

    if not PostRepository.check_marketplace_member(request.marketplace_id, user_id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You are not a member of this marketplace",
        )

    if marketplace.owner_id != user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only marketplace owners can create sale posts",
        )

    post_type = request.post_type if request.post_type else "standard"

    post = PostRepository.create_sale_post(
        request.marketplace_id,
        user_id,
        post_type,
        request.title,
        request.description,
        request.image_urls,
        request.payment_method,
        request.payment_timing,
        request.start_time,
        request.end_time,
    )

    return SalePostResponse(
        id=post["id"],
        marketplace_id=post["marketplace_id"],
        owner_id=post["owner_id"],
        post_type=post["post_type"],
        title=post["title"],
        description=post["description"],
        image_urls=eval(post["image_urls"]) if post.get("image_urls") else None,
        payment_method=post["payment_method"],
        payment_timing=post["payment_timing"],
        start_time=post["start_time"].isoformat() if post.get("start_time") else None,
        end_time=post["end_time"].isoformat() if post.get("end_time") else None,
        status=post["status"],
        created_at=post["created_at"].isoformat() if post.get("created_at") else None,
        updated_at=post["updated_at"].isoformat() if post.get("updated_at") else None,
    )


async def get_sale_posts(user_id: int, marketplace_id: int) -> SalePostListResponse:
    marketplace = PostRepository.get_marketplace_by_id(marketplace_id)
    if not marketplace:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Marketplace not found",
        )

    if marketplace.status == "deleted":
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Marketplace has been deleted",
        )

    posts = PostRepository.get_sale_post_by_marketplace(marketplace_id)

    results = []
    for post in posts:
        if post.status == "deleted":
            continue

        if not PostRepository.check_marketplace_member(marketplace_id, user_id):
            continue

        results.append(
            SalePostResponse(
                id=post["id"],
                marketplace_id=post["marketplace_id"],
                owner_id=post["owner_id"],
                post_type=post["post_type"],
                title=post["title"],
                description=post["description"],
                image_urls=eval(post["image_urls"]) if post.get("image_urls") else None,
                payment_method=post["payment_method"],
                payment_timing=post["payment_timing"],
                start_time=post["start_time"].isoformat()
                if post.get("start_time")
                else None,
                end_time=post["end_time"].isoformat() if post.get("end_time") else None,
                status=post["status"],
                created_at=post["created_at"].isoformat()
                if post.get("created_at")
                else None,
                updated_at=post["updated_at"].isoformat()
                if post.get("updated_at")
                else None,
            )
        )

    return SalePostListResponse(posts=results, total=len(results))


async def get_sale_post(user_id: int, post_id: int) -> SalePostResponse:
    post = PostRepository.get_sale_post_by_id(post_id)
    if not post:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Post not found",
        )

    if post.status == "deleted":
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Post has been deleted",
        )

    if post.status not in ["active", "closed"]:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Post is not available",
        )

    marketplace = PostRepository.get_marketplace_by_id(post["marketplace_id"])
    if not marketplace or marketplace.status == "deleted":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied - marketplace not accessible",
        )

    if not PostRepository.check_marketplace_member(post["marketplace_id"], user_id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You are not a member of this marketplace",
        )

    return SalePostResponse(
        id=post["id"],
        marketplace_id=post["marketplace_id"],
        owner_id=post["owner_id"],
        post_type=post["post_type"],
        title=post["title"],
        description=post["description"],
        image_urls=eval(post["image_urls"]) if post.get("image_urls") else None,
        payment_method=post["payment_method"],
        payment_timing=post["payment_timing"],
        start_time=post["start_time"].isoformat() if post.get("start_time") else None,
        end_time=post["end_time"].isoformat() if post.get("end_time") else None,
        status=post["status"],
        created_at=post["created_at"].isoformat() if post.get("created_at") else None,
        updated_at=post["updated_at"].isoformat() if post.get("updated_at") else None,
    )


async def update_sale_post(
    user_id: int, post_id: int, request: PostUpdateRequest
) -> SalePostResponse:
    post = PostRepository.get_sale_post_by_id(post_id)
    if not post:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Post not found",
        )

    if post.status == "deleted":
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Post has been deleted",
        )

    if not PostRepository.check_post_owner(post_id, user_id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only post owner can update this post",
        )

    updated_post = PostRepository.update_sale_post(
        post_id,
        request.title,
        request.description,
        request.image_urls,
        request.payment_method,
        request.payment_timing,
        request.start_time,
        request.end_time,
    )

    if not updated_post:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Failed to update post",
        )

    return SalePostResponse(
        id=updated_post["id"],
        marketplace_id=updated_post["marketplace_id"],
        owner_id=updated_post["owner_id"],
        post_type=updated_post["post_type"],
        title=updated_post["title"],
        description=updated_post["description"],
        image_urls=eval(updated_post["image_urls"])
        if updated_post.get("image_urls")
        else None,
        payment_method=updated_post["payment_method"],
        payment_timing=updated_post["payment_timing"],
        start_time=updated_post["start_time"].isoformat()
        if updated_post.get("start_time")
        else None,
        end_time=updated_post["end_time"].isoformat()
        if updated_post.get("end_time")
        else None,
        status=updated_post["status"],
        created_at=updated_post["created_at"].isoformat()
        if updated_post.get("created_at")
        else None,
        updated_at=updated_post["updated_at"].isoformat()
        if updated_post.get("updated_at")
        else None,
    )


async def delete_sale_post(user_id: int, post_id: int) -> None:
    post = PostRepository.get_sale_post_by_id(post_id)
    if not post:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Post not found",
        )

    if post.status == "deleted":
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Post has already been deleted",
        )

    if not PostRepository.check_post_owner(post_id, user_id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only post owner can delete this post",
        )

    if not PostRepository.soft_delete_post(post_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Failed to delete post",
        )


async def close_sale_post(
    user_id: int, post_id: int, manual: bool = True
) -> SalePostCloseResponse:
    post = PostRepository.get_sale_post_by_id(post_id)
    if not post:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Post not found",
        )

    if post.status == "deleted":
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Post has been deleted",
        )

    if post.status == "closed":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Post is already closed",
        )

    if not PostRepository.check_post_owner(post_id, user_id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only post owner can close this post",
        )

    current_time = datetime.utcnow()

    if post.post_type == "timed" and post.end_time and post.end_time <= current_time:
        status = "closed"
    elif manual:
        status = "closed"
    else:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot close post automatically before end time",
        )

    closed_post = PostRepository.close_sale_post(post_id, status)

    if not closed_post:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Failed to close post",
        )

    return SalePostCloseResponse(
        success=True,
        post_id=closed_post["id"],
        status=closed_post["status"],
        message="Post closed successfully"
        if manual
        else "Post automatically closed at end time",
    )


async def place_order(user_id: int, request: OrderCreateRequest) -> OrderResponse:
    post = PostRepository.get_sale_post_by_id(request.post_id)
    if not post:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Post not found",
        )

    if post.status not in ["active", "closed"]:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Post is not available for ordering",
        )

    marketplace = PostRepository.get_marketplace_by_id(post["marketplace_id"])
    if not marketplace or marketplace.status == "deleted":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Marketplace not accessible",
        )

    if not PostRepository.check_marketplace_member(post["marketplace_id"], user_id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You are not a member of this marketplace",
        )

    current_time = datetime.utcnow()

    if post.post_type == "timed":
        if post.start_time and post.start_time > current_time:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Order window has not started yet",
            )
        if post.end_time and post.end_time <= current_time:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Order window has ended",
            )

    order = PostRepository.create_order(
        post["marketplace_id"],
        request.post_id,
        user_id,
        request.order_text,
        request.visibility,
        "pending",
    )

    return OrderResponse(
        id=order["id"],
        marketplace_id=order["marketplace_id"],
        post_id=order["post_id"],
        buyer_id=order["buyer_id"],
        order_text=order["order_text"],
        visibility=order["visibility"],
        status=order["status"],
        created_at=order["created_at"].isoformat() if order.get("created_at") else None,
        updated_at=order["updated_at"].isoformat() if order.get("updated_at") else None,
    )


async def get_orders(
    user_id: int, post_id: int, owner_view: bool = False
) -> OrderListResponse:
    post = PostRepository.get_sale_post_by_id(post_id)
    if not post:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Post not found",
        )

    if post.status == "deleted":
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Post has been deleted",
        )

    marketplace = PostRepository.get_marketplace_by_id(post["marketplace_id"])
    if not marketplace or marketplace.status == "deleted":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Marketplace not accessible",
        )

    if not PostRepository.check_marketplace_member(post["marketplace_id"], user_id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You are not a member of this marketplace",
        )

    if owner_view:
        if not PostRepository.check_post_owner(post_id, user_id):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Only post owner can view all orders",
            )
        orders = PostRepository.get_orders_with_buyer_info(post_id)
        return OrderListResponse(
            posts=[
                OrderOwnerViewResponse(
                    id=order["id"],
                    post_id=order["post_id"],
                    buyer_id=order["buyer_id"],
                    buyer_name=order["buyer_name"],
                    order_text=order["order_text"],
                    visibility=order["visibility"],
                    status=order["status"],
                    created_at=order["created_at"].isoformat()
                    if order.get("created_at")
                    else None,
                )
                for order in orders
            ],
            total=len(orders),
        )
    else:
        orders = PostRepository.get_orders_by_post(post_id, visibility="public")
        return OrderListResponse(
            orders=[
                OrderResponse(
                    id=order["id"],
                    marketplace_id=order["marketplace_id"],
                    post_id=order["post_id"],
                    buyer_id=order["buyer_id"],
                    order_text=order["order_text"],
                    visibility=order["visibility"],
                    status=order["status"],
                    created_at=order["created_at"].isoformat()
                    if order.get("created_at")
                    else None,
                    updated_at=order["updated_at"].isoformat()
                    if order.get("updated_at")
                    else None,
                )
                for order in orders
            ],
            total=len(orders),
        )


async def get_orders_owner_view(user_id: int, post_id: int) -> OrderListResponse:
    return await get_orders(user_id, post_id, owner_view=True)


async def update_order_status_service(
    user_id: int, order_id: int, status: str
) -> OrderResponse:
    order = PostRepository.get_order_by_id(order_id)
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Order not found",
        )

    post = PostRepository.get_sale_post_by_id(order["post_id"])
    if not post:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Post not found",
        )

    if post.status == "closed":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot modify order - post is closed",
        )

    if order.buyer_id != user_id and not PostRepository.check_post_owner(
        order["post_id"], user_id
    ):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have permission to update this order",
        )

    if status not in ["pending", "confirmed", "fulfilled", "cancelled", "expired"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid status",
        )

    updated_order = PostRepository.update_order_status(order_id, status)

    if not updated_order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Failed to update order",
        )

    return OrderResponse(
        id=updated_order["id"],
        marketplace_id=updated_order["marketplace_id"],
        post_id=updated_order["post_id"],
        buyer_id=updated_order["buyer_id"],
        order_text=updated_order["order_text"],
        visibility=updated_order["visibility"],
        status=updated_order["status"],
        created_at=updated_order["created_at"].isoformat()
        if updated_order.get("created_at")
        else None,
        updated_at=updated_order["updated_at"].isoformat()
        if updated_order.get("updated_at")
        else None,
    )

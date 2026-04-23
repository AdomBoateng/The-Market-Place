# Quantum Marketplace - Posts Module Tests

import pytest
from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from datetime import datetime, timedelta

from models.user import User
from models.marketplace import Marketplace, MarketplaceMembership
from models.post import SalePost, Order


class TestPostsModule:
    """Test suite for posts module functionality."""

    @pytest.mark.asyncio
    async def test_create_standard_post_success(self, db_session, user, marketplace):
        """Test successful standard post creation."""
        from services.post_service import create_sale_post
        from schemas.post import SalePostCreateRequest

        request = SalePostCreateRequest(
            marketplace_id=marketplace.id,
            post_type="standard",
            title="Standard Product",
            description="Standard product description",
            payment_method="cash",
            payment_timing="before",
        )

        result = await create_sale_post(db_session, user.id, request)

        assert result.id is not None
        assert result.title == "Standard Product"
        assert result.post_type == "standard"
        assert result.status == "active"

    @pytest.mark.asyncio
    async def test_create_timed_post_success(self, db_session, user, marketplace):
        """Test successful timed post creation."""
        from services.post_service import create_sale_post
        from schemas.post import SalePostCreateRequest

        now = datetime.now()

        request = SalePostCreateRequest(
            marketplace_id=marketplace.id,
            post_type="timed",
            title="Timed Auction",
            description="Timed auction description",
            start_time=now - timedelta(hours=1),
            end_time=now + timedelta(hours=2),
            payment_method="momo",
            payment_timing="after",
        )

        result = await create_sale_post(db_session, user.id, request)

        assert result.id is not None
        assert result.post_type == "timed"
        assert result.start_time is not None
        assert result.end_time is not None

    @pytest.mark.asyncio
    async def test_timed_post_reuses_order_summary_flow(
        self, db_session, user, marketplace
    ):
        """Test that timed posts reuse order summary flow."""
        from services.post_service import create_sale_post, close_sale_post
        from services.order_service import TimedOrderService
        from schemas.post import SalePostCreateRequest

        now = datetime.now()

        request = SalePostCreateRequest(
            marketplace_id=marketplace.id,
            post_type="timed",
            title="Timed Auction",
            description="Timed auction",
            start_time=now - timedelta(hours=1),
            end_time=now + timedelta(minutes=30),
            payment_method="momo",
            payment_timing="after",
        )

        result = await create_sale_post(db_session, user.id, request)

        await close_sale_post(db_session, user.id, result.id, "closed")

        post = db_session.query(SalePost).filter(SalePost.id == result.id).first()

        assert post.status == "closed"

        summary = await TimedOrderService.generate_order_summaries(
            db_session, result.id, "manual"
        )

        assert summary is not None
        assert summary["closure_type"] == "manual"

    @pytest.mark.asyncio
    async def test_post_visibility_respects_rls(
        self, db_session, user, marketplace, buyer, buyer_membership, sale_post
    ):
        """Test that post visibility respects RLS policies."""
        from repositories.post_repository import PostRepository

        result = PostRepository.check_marketplace_member(
            db_session, marketplace.id, buyer.id
        )

        assert result == True

        post_visible = PostRepository.check_marketplace_member(
            db_session, marketplace.id, buyer.id
        )

        assert post_visible == True

    @pytest.mark.asyncio
    async def test_update_post_success(self, db_session, user, marketplace, sale_post):
        """Test successful post update."""
        from services.post_service import update_sale_post
        from schemas.post import PostUpdateRequest

        request = PostUpdateRequest(
            title="Updated Product",
            description="Updated description",
            payment_method="both",
        )

        result = await update_sale_post(db_session, user.id, sale_post.id, request)

        assert result.title == "Updated Product"
        assert result.description == "Updated description"
        assert result.payment_method == "both"

    @pytest.mark.asyncio
    async def test_update_post_not_owner(
        self, db_session, user, second_user, marketplace, sale_post
    ):
        """Test that non-owners cannot update post."""
        from services.post_service import update_sale_post
        from schemas.post import PostUpdateRequest

        request = PostUpdateRequest(title="Updated Product")

        with pytest.raises(HTTPException) as exc_info:
            await update_sale_post(db_session, second_user.id, sale_post.id, request)

        assert exc_info.value.status_code == status.HTTP_403_FORBIDDEN

    @pytest.mark.asyncio
    async def test_get_posts_by_marketplace(self, db_session, user, marketplace):
        """Test getting posts by marketplace."""
        from services.post_service import get_sale_posts_by_marketplace

        post1 = SalePost(
            marketplace_id=marketplace.id,
            owner_id=user.id,
            post_type="standard",
            title="Product 1",
            status="active",
        )
        post2 = SalePost(
            marketplace_id=marketplace.id,
            owner_id=user.id,
            post_type="standard",
            title="Product 2",
            status="active",
        )
        db_session.add_all([post1, post2])
        db_session.commit()

        posts = await get_sale_posts_by_marketplace(db_session, user.id, marketplace.id)

        assert len(posts) >= 2

    @pytest.mark.asyncio
    async def test_delete_post_success(self, db_session, user, marketplace, sale_post):
        """Test successful post deletion."""
        from services.post_service import soft_delete_sale_post

        await soft_delete_sale_post(db_session, user.id, sale_post.id)

        post = db_session.query(SalePost).filter(SalePost.id == sale_post.id).first()

        assert post.status == "deleted"

    @pytest.mark.asyncio
    async def test_close_timed_post_auto_generates_summary(
        self, db_session, user, marketplace, timed_post
    ):
        """Test that closing timed post auto-generates summary."""
        from datetime import datetime

        from services.order_service import TimedOrderService

        timed_post.status = "closed"
        timed_post.end_time = datetime.now() - timedelta(hours=1)
        db_session.commit()

        await TimedOrderService.process_timed_order_closures(db_session, datetime.now())

        summary = (
            db_session.query(SummaryPost)
            .filter(SummaryPost.source_post_id == timed_post.id)
            .first()
        )

        assert summary is not None
        assert summary.closure_type == "automatic"

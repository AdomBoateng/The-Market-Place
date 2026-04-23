# Quantum Marketplace - Timed Order Closure Tests

import pytest
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from unittest.mock import patch, MagicMock

from models.user import User
from models.marketplace import Marketplace, MarketplaceMembership
from models.post import SalePost, Order
from services.order_service import TimedOrderService


class TestTimedOrderClosure:
    """Test suite for timed order closure functionality."""

    @pytest.mark.asyncio
    async def test_orders_auto_close_at_end_time(
        self, db_session, user, marketplace, second_user, second_marketplace
    ):
        """Test that timed orders auto-close at end_time."""
        now = datetime.now()

        post = SalePost(
            marketplace_id=marketplace.id,
            owner_id=user.id,
            post_type="timed",
            title="Timed Post",
            description="Timed post description",
            start_time=now - timedelta(hours=1),
            end_time=now + timedelta(minutes=30),
            payment_method="cash",
            payment_timing="before",
            status="active",
        )
        db_session.add(post)

        order1 = Order(
            marketplace_id=marketplace.id,
            post_id=post.id,
            buyer_id=user.id,
            order_text="Order 1",
            visibility="public",
            status="pending",
        )
        order2 = Order(
            marketplace_id=marketplace.id,
            post_id=post.id,
            buyer_id=second_user.id,
            order_text="Order 2",
            visibility="hidden",
            status="pending",
        )
        db_session.add_all([order1, order2])
        db_session.commit()

        await TimedOrderService.auto_close_timed_posts(
            db_session, now + timedelta(hours=1)
        )

        post = db_session.query(SalePost).filter(SalePost.id == post.id).first()

        assert post.status == "closed"

    @pytest.mark.asyncio
    async def test_summaries_generated_after_auto_closure(
        self, db_session, user, marketplace, second_user, second_marketplace
    ):
        """Test that summaries are generated after timed order auto-closure."""
        now = datetime.now()

        post = SalePost(
            marketplace_id=marketplace.id,
            owner_id=user.id,
            post_type="timed",
            title="Timed Post",
            description="Timed post description",
            start_time=now - timedelta(hours=1),
            end_time=now + timedelta(minutes=30),
            payment_method="cash",
            payment_timing="before",
            status="active",
        )
        db_session.add(post)

        order = Order(
            marketplace_id=marketplace.id,
            post_id=post.id,
            buyer_id=user.id,
            order_text="Test order",
            visibility="public",
            status="pending",
        )
        db_session.add(order)
        db_session.commit()

        result = await TimedOrderService.process_timed_order_closures(
            db_session, now + timedelta(hours=1)
        )

        assert post.id in result["closed_posts"]
        assert len(result["summaries"]) == 1

        summary = (
            db_session.query(SummaryPost)
            .filter(SummaryPost.source_post_id == post.id)
            .first()
        )

        assert summary is not None
        assert summary.closure_type == "automatic"

    @pytest.mark.asyncio
    async def test_manual_close_by_owner_triggers_same_flow(
        self, db_session, user, marketplace, sale_post
    ):
        """Test that manual close by owner triggers same flow as auto-close."""
        from services.post_service import close_sale_post

        result = await close_sale_post(db_session, user.id, sale_post.id, "closed")

        assert result["success"] == True
        assert result["status"] == "closed"

    @pytest.mark.asyncio
    async def test_manual_close_generates_summary(
        self, db_session, user, marketplace, sale_post
    ):
        """Test that manual close generates summary."""
        from services.post_service import close_sale_post
        from services.order_service import TimedOrderService
        from datetime import datetime

        await close_sale_post(db_session, user.id, sale_post.id, "closed")

        summary = await TimedOrderService.generate_order_summaries(
            db_session, sale_post.id, "manual"
        )

        assert summary["closure_type"] == "manual"

    @pytest.mark.asyncio
    async def test_no_orders_can_be_placed_after_closure(
        self, db_session, user, marketplace, timed_post
    ):
        """Test that no orders can be placed after closure."""
        from services.order_service import OrderService

        timed_post.status = "closed"
        db_session.commit()

        with pytest.raises(Exception):
            await OrderService.create_order(
                db_session, user.id, timed_post.id, "New order", "public"
            )

    @pytest.mark.asyncio
    async def test_orders_before_start_time_cannot_be_placed(
        self, db_session, user, marketplace
    ):
        """Test that orders cannot be placed before start_time."""
        from services.order_service import OrderService
        from models.post import SalePost
        from datetime import datetime, timedelta

        now = datetime.now()

        post = SalePost(
            marketplace_id=marketplace.id,
            owner_id=user.id,
            post_type="timed",
            title="Future Post",
            description="Future post description",
            start_time=now + timedelta(hours=2),
            end_time=now + timedelta(hours=3),
            payment_method="cash",
            payment_timing="before",
            status="active",
        )
        db_session.add(post)
        db_session.commit()

        with pytest.raises(Exception):
            await OrderService.create_order(
                db_session, user.id, post.id, "Order", "public"
            )

    @pytest.mark.asyncio
    async def test_orders_after_end_time_cannot_be_placed(
        self, db_session, user, marketplace
    ):
        """Test that orders cannot be placed after end_time."""
        from services.order_service import OrderService
        from models.post import SalePost
        from datetime import datetime, timedelta

        now = datetime.now()

        post = SalePost(
            marketplace_id=marketplace.id,
            owner_id=user.id,
            post_type="timed",
            title="Past Post",
            description="Past post description",
            start_time=now - timedelta(hours=3),
            end_time=now - timedelta(hours=1),
            payment_method="cash",
            payment_timing="before",
            status="active",
        )
        db_session.add(post)
        db_session.commit()

        with pytest.raises(Exception):
            await OrderService.create_order(
                db_session, user.id, post.id, "Order", "public"
            )

    @pytest.mark.asyncio
    async def test_closure_type_recorded_correctly(
        self, db_session, user, marketplace, sale_post
    ):
        """Test that closure type is recorded correctly in summary."""
        from services.order_service import TimedOrderService

        sale_post.status = "closed"
        db_session.commit()

        summary = await TimedOrderService.generate_order_summaries(
            db_session, sale_post.id, "automatic"
        )

        assert summary["closure_type"] == "automatic"

        summary2 = await TimedOrderService.generate_order_summaries(
            db_session, sale_post.id, "manual"
        )

        assert summary2["closure_type"] == "manual"

    @pytest.mark.asyncio
    async def test_multiple_posts_close_independently(
        self, db_session, user, marketplace, second_user, second_marketplace
    ):
        """Test that multiple timed posts close independently."""
        now = datetime.now()

        post1 = SalePost(
            marketplace_id=marketplace.id,
            owner_id=user.id,
            post_type="timed",
            title="Post 1",
            description="Post 1 description",
            start_time=now - timedelta(hours=1),
            end_time=now + timedelta(minutes=30),
            payment_method="cash",
            payment_timing="before",
            status="active",
        )

        post2 = SalePost(
            marketplace_id=marketplace.id,
            owner_id=user.id,
            post_type="timed",
            title="Post 2",
            description="Post 2 description",
            start_time=now - timedelta(hours=1),
            end_time=now + timedelta(hours=1),
            payment_method="cash",
            payment_timing="before",
            status="active",
        )

        db_session.add_all([post1, post2])
        db_session.commit()

        result = await TimedOrderService.process_timed_order_closures(
            db_session, now + timedelta(hours=2)
        )

        assert len(result["closed_posts"]) == 2
        assert post1.id in result["closed_posts"]
        assert post2.id in result["closed_posts"]

    @pytest.mark.asyncio
    async def test_standard_posts_not_affected_by_timed_closures(
        self, db_session, user, marketplace, sale_post
    ):
        """Test that standard posts are not affected by timed closures."""
        from datetime import datetime

        current_time = datetime.now()

        await TimedOrderService.auto_close_timed_posts(
            db_session, current_time + timedelta(hours=1)
        )

        sale_post = (
            db_session.query(SalePost).filter(SalePost.id == sale_post.id).first()
        )

        assert sale_post.status == "active"

    @pytest.mark.asyncio
    async def test_non_timed_orders_not_closed(
        self, db_session, user, marketplace, sale_post
    ):
        """Test that non-timed orders are not closed automatically."""
        now = datetime.now()

        await TimedOrderService.auto_close_timed_posts(
            db_session, now + timedelta(hours=1)
        )

        post = db_session.query(SalePost).filter(SalePost.id == sale_post.id).first()

        assert post.status == "active"

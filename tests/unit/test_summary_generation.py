# Quantum Marketplace - Summary Generation Tests

import pytest
from datetime import datetime, timedelta
from sqlalchemy.orm import Session

from models.user import User
from models.marketplace import Marketplace, MarketplaceMembership
from models.post import SalePost, Order, SummaryPost
from services.order_service import TimedOrderService


class TestSummaryGeneration:
    """Test suite for summary generation functionality."""

    @pytest.mark.asyncio
    async def test_hidden_orders_show_placeholder_in_public_summary(
        self, db_session, user, marketplace, second_user, second_marketplace
    ):
        """Test that hidden orders show placeholder in public summary."""
        now = datetime.now()

        post = SalePost(
            marketplace_id=marketplace.id,
            owner_id=user.id,
            post_type="standard",
            title="Test Post",
            description="Test description",
            payment_method="cash",
            payment_timing="before",
            status="closed",
        )
        db_session.add(post)

        order1 = Order(
            marketplace_id=marketplace.id,
            post_id=post.id,
            buyer_id=user.id,
            order_text="Visible order",
            visibility="public",
            status="fulfilled",
        )

        order2 = Order(
            marketplace_id=marketplace.id,
            post_id=post.id,
            buyer_id=second_user.id,
            order_text="Hidden order",
            visibility="hidden",
            status="fulfilled",
        )

        db_session.add_all([order1, order2])
        db_session.commit()

        summary = await TimedOrderService.generate_order_summaries(
            db_session, post.id, "manual"
        )

        assert "Visible order" in summary["summary_content_public"]
        assert "Hidden order" not in summary["summary_content_public"]
        assert "has placed an order" in summary["summary_content_public"]

    @pytest.mark.asyncio
    async def test_owner_summary_shows_full_contents(
        self, db_session, user, marketplace, second_user, second_marketplace
    ):
        """Test that owner summary shows full contents including hidden orders."""
        now = datetime.now()

        post = SalePost(
            marketplace_id=marketplace.id,
            owner_id=user.id,
            post_type="standard",
            title="Test Post",
            description="Test description",
            payment_method="cash",
            payment_timing="before",
            status="closed",
        )
        db_session.add(post)

        order1 = Order(
            marketplace_id=marketplace.id,
            post_id=post.id,
            buyer_id=user.id,
            order_text="Visible order",
            visibility="public",
            status="fulfilled",
        )

        order2 = Order(
            marketplace_id=marketplace.id,
            post_id=post.id,
            buyer_id=second_user.id,
            order_text="Hidden order",
            visibility="hidden",
            status="fulfilled",
        )

        db_session.add_all([order1, order2])
        db_session.commit()

        summary = await TimedOrderService.generate_order_summaries(
            db_session, post.id, "manual"
        )

        assert "Visible order" in summary["summary_content_owner"]
        assert "Hidden order" in summary["summary_content_owner"]
        assert "Total Orders: 2" in summary["summary_content_owner"]

    @pytest.mark.asyncio
    async def test_closure_type_recorded_in_summary(
        self, db_session, user, marketplace, sale_post
    ):
        """Test that closure type is recorded in summary."""
        summary = await TimedOrderService.generate_order_summaries(
            db_session, sale_post.id, "automatic"
        )

        assert summary["closure_type"] == "automatic"
        assert "Closure Type: automatic" in summary["summary_content_owner"]

        summary2 = await TimedOrderService.generate_order_summaries(
            db_session, sale_post.id, "manual"
        )

        assert summary2["closure_type"] == "manual"
        assert "Closure Type: manual" in summary2["summary_content_owner"]

    @pytest.mark.asyncio
    async def test_summary_records_generation_timestamp(
        self, db_session, user, marketplace, sale_post
    ):
        """Test that summary records generation timestamp."""
        before_generate = datetime.now()

        summary = await TimedOrderService.generate_order_summaries(
            db_session, sale_post.id, "manual"
        )

        after_generate = datetime.now()

        summary_record = (
            db_session.query(SummaryPost)
            .filter(SummaryPost.id == summary["id"])
            .first()
        )

        assert summary_record.generated_at >= before_generate
        assert summary_record.generated_at <= after_generate

    @pytest.mark.asyncio
    async def test_summary_contains_total_counts(
        self, db_session, user, marketplace, second_user, second_marketplace
    ):
        """Test that summary contains total order counts."""
        now = datetime.now()

        post = SalePost(
            marketplace_id=marketplace.id,
            owner_id=user.id,
            post_type="standard",
            title="Test Post",
            description="Test description",
            payment_method="cash",
            payment_timing="before",
            status="closed",
        )
        db_session.add(post)

        for i in range(3):
            order = Order(
                marketplace_id=marketplace.id,
                post_id=post.id,
                buyer_id=user.id,
                order_text=f"Order {i}",
                visibility="public",
                status="fulfilled",
            )
            db_session.add(order)

        hidden_order = Order(
            marketplace_id=marketplace.id,
            post_id=post.id,
            buyer_id=second_user.id,
            order_text="Hidden order",
            visibility="hidden",
            status="fulfilled",
        )
        db_session.add(hidden_order)

        db_session.commit()

        summary = await TimedOrderService.generate_order_summaries(
            db_session, post.id, "manual"
        )

        assert "Total Orders: 4" in summary["summary_content_owner"]
        assert "Visible Orders: 3" in summary["summary_content_owner"]
        assert "Hidden Orders: 1" in summary["summary_content_owner"]

    @pytest.mark.asyncio
    async def test_only_closed_posts_can_generate_summary(
        self, db_session, user, marketplace, sale_post
    ):
        """Test that only closed posts can generate summaries."""
        sale_post.status = "active"
        db_session.commit()

        with pytest.raises(Exception):
            await TimedOrderService.generate_order_summaries(
                db_session, sale_post.id, "manual"
            )

    @pytest.mark.asyncio
    async def test_summary_post_created_in_database(
        self, db_session, user, marketplace, sale_post
    ):
        """Test that summary post is created in database."""
        sale_post.status = "closed"
        db_session.commit()

        await TimedOrderService.generate_order_summaries(
            db_session, sale_post.id, "manual"
        )

        summary = (
            db_session.query(SummaryPost)
            .filter(SummaryPost.source_post_id == sale_post.id)
            .first()
        )

        assert summary is not None
        assert summary.marketplace_id == marketplace.id
        assert summary.source_post_id == sale_post.id

    @pytest.mark.asyncio
    async def test_summary_shows_order_buyer_names(
        self, db_session, user, marketplace, second_user, second_marketplace
    ):
        """Test that summary shows order buyer names."""
        now = datetime.now()

        post = SalePost(
            marketplace_id=marketplace.id,
            owner_id=user.id,
            post_type="standard",
            title="Test Post",
            description="Test description",
            payment_method="cash",
            payment_timing="before",
            status="closed",
        )
        db_session.add(post)

        order = Order(
            marketplace_id=marketplace.id,
            post_id=post.id,
            buyer_id=second_user.id,
            order_text="Test order",
            visibility="public",
            status="fulfilled",
        )
        db_session.add(order)
        db_session.commit()

        summary = await TimedOrderService.generate_order_summaries(
            db_session, post.id, "manual"
        )

        assert second_user.full_name in summary["summary_content_public"]
        assert second_user.full_name in summary["summary_content_owner"]

    @pytest.mark.asyncio
    async def test_empty_post_has_valid_summary(self, db_session, user, marketplace):
        """Test that post with no orders has valid summary."""
        now = datetime.now()

        post = SalePost(
            marketplace_id=marketplace.id,
            owner_id=user.id,
            post_type="standard",
            title="Empty Post",
            description="Empty post description",
            payment_method="cash",
            payment_timing="before",
            status="closed",
        )
        db_session.add(post)
        db_session.commit()

        summary = await TimedOrderService.generate_order_summaries(
            db_session, post.id, "manual"
        )

        assert summary is not None
        assert "Total Orders: 0" in summary["summary_content_owner"]

    @pytest.mark.asyncio
    async def test_summary_preserves_original_visibility(
        self, db_session, user, marketplace, second_user, second_marketplace
    ):
        """Test that summary preserves original visibility settings."""
        now = datetime.now()

        post = SalePost(
            marketplace_id=marketplace.id,
            owner_id=user.id,
            post_type="standard",
            title="Test Post",
            description="Test description",
            payment_method="cash",
            payment_timing="before",
            status="closed",
        )
        db_session.add(post)

        order1 = Order(
            marketplace_id=marketplace.id,
            post_id=post.id,
            buyer_id=user.id,
            order_text="Public order",
            visibility="public",
            status="fulfilled",
        )

        order2 = Order(
            marketplace_id=marketplace.id,
            post_id=post.id,
            buyer_id=second_user.id,
            order_text="Hidden order",
            visibility="hidden",
            status="fulfilled",
        )

        db_session.add_all([order1, order2])
        db_session.commit()

        summary = await TimedOrderService.generate_order_summaries(
            db_session, post.id, "manual"
        )

        assert "Public order" in summary["summary_content_public"]
        assert "Hidden order" not in summary["summary_content_public"]
        assert "Hidden order" in summary["summary_content_owner"]

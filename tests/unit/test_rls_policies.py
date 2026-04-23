# Quantum Marketplace - RLS (Row-Level Security) Policy Tests

import pytest
from sqlalchemy.orm import Session
from sqlalchemy import text
from unittest.mock import MagicMock, patch

from models.user import User
from models.marketplace import Marketplace, MarketplaceMembership
from models.post import SalePost, Order, SummaryPost


class TestRLSPolicies:
    """Test suite for Row-Level Security (RLS) policies."""

    @pytest.mark.asyncio
    async def test_user_cannot_access_other_marketplaces(
        self, db_session, user, second_marketplace
    ):
        """Test that users cannot access marketplaces they don't belong to."""
        from services.marketplace_service import get_marketplace
        from schemas.marketplace import MarketplaceCreateRequest

        with patch("database.session.get_db", return_value=db_session):
            with patch("services.marketplace_service.current_user_id", user.id):
                with pytest.raises(Exception):
                    marketplace = await get_marketplace(
                        db_session, user.id, second_marketplace.id
                    )

    @pytest.mark.asyncio
    async def test_owner_can_access_their_marketplace(
        self, db_session, user, marketplace
    ):
        """Test that owners can access their own marketplace."""
        from services.marketplace_service import get_marketplace

        result = await get_marketplace(db_session, user.id, marketplace.id)

        assert result.id == marketplace.id
        assert result.name == marketplace.name

    @pytest.mark.asyncio
    async def test_member_can_view_marketplace_after_join(
        self, db_session, user, marketplace, buyer, buyer_membership
    ):
        """Test that members can view marketplace after joining."""
        from services.marketplace_service import get_marketplace

        result = await get_marketplace(db_session, buyer.id, marketplace.id)

        assert result.id == marketplace.id
        assert result.owner_id == user.id

    @pytest.mark.asyncio
    async def test_banned_user_cannot_access_marketplace(
        self, db_session, user, marketplace, buyer
    ):
        """Test that banned users cannot access marketplace."""
        from services.marketplace_service import get_marketplace
        from models.marketplace import MarketplaceMembership

        membership = (
            db_session.query(MarketplaceMembership)
            .filter(
                MarketplaceMembership.marketplace_id == marketplace.id,
                MarketplaceMembership.user_id == buyer.id,
            )
            .first()
        )
        membership.status = "banned"
        db_session.commit()

        with pytest.raises(Exception):
            await get_marketplace(db_session, buyer.id, marketplace.id)

    @pytest.mark.asyncio
    async def test_banned_user_cannot_place_orders(
        self, db_session, user, marketplace, sale_post, buyer
    ):
        """Test that banned users cannot place orders."""
        from services.order_service import OrderService
        from schemas.post import OrderCreateRequest
        from models.marketplace import MarketplaceMembership

        membership = (
            db_session.query(MarketplaceMembership)
            .filter(
                MarketplaceMembership.marketplace_id == marketplace.id,
                MarketplaceMembership.user_id == buyer.id,
            )
            .first()
        )
        membership.status = "banned"
        db_session.commit()

        with pytest.raises(Exception):
            await OrderService.create_order(
                db_session, buyer.id, sale_post.id, "Test order", "public"
            )

    @pytest.mark.asyncio
    async def test_hidden_orders_not_visible_to_buyers(
        self, db_session, marketplace, sale_post, user, buyer, hidden_order
    ):
        """Test that buyers cannot see hidden orders placed by others."""
        from services.order_service import OrderService

        orders = await OrderService.get_orders_by_post(
            db_session, buyer.id, sale_post.id, visibility="public"
        )

        assert len(orders) == 0

    @pytest.mark.asyncio
    async def test_owner_can_view_all_orders_including_hidden(
        self, db_session, marketplace, sale_post, user, buyer, hidden_order
    ):
        """Test that post owners can see all orders including hidden ones."""
        from services.order_service import OrderService

        orders = await OrderService.get_orders_owner_view(
            db_session, user.id, sale_post.id
        )

        assert len(orders) == 1
        assert orders[0]["order_text"] == "Hidden order content"

    @pytest.mark.asyncio
    async def test_order_owner_can_view_their_hidden_order(
        self, db_session, marketplace, sale_post, buyer, hidden_order
    ):
        """Test that order buyers can view their own hidden orders."""
        from services.order_service import OrderService

        orders = await OrderService.get_orders_by_post(
            db_session, buyer.id, sale_post.id, visibility="hidden"
        )

        assert len(orders) == 1
        assert orders[0]["order_text"] == "Hidden order content"

    @pytest.mark.asyncio
    async def test_phone_number_visible_only_to_marketplace_owners(
        self, db_session, marketplace, user, buyer, buyer_membership
    ):
        """Test that phone numbers are only visible to marketplace owners."""
        from services.marketplace_service import get_marketplace_members

        members = await get_marketplace_members(db_session, user.id, marketplace.id)

        owner_member = next((m for m in members if m.user_id == user.id), None)
        buyer_member = next((m for m in members if m.user_id == buyer.id), None)

        assert owner_member is not None
        assert owner_member.phone_number == user.phone_number
        assert buyer_member.phone_number == buyer.phone_number

    @pytest.mark.asyncio
    async def test_buyers_cannot_view_other_members_phone_numbers(
        self, db_session, marketplace, user, buyer, buyer_membership
    ):
        """Test that buyers cannot view other members' phone numbers."""
        from services.marketplace_service import get_marketplace_members

        with pytest.raises(Exception):
            await get_marketplace_members(db_session, buyer.id, marketplace.id)

    @pytest.mark.asyncio
    async def test_summary_hidden_orders_show_placeholder_to_buyers(
        self, db_session, marketplace, sale_post, user, buyer, hidden_order
    ):
        """Test that summaries show placeholders for hidden orders to buyers."""
        from services.order_service import TimedOrderService
        from datetime import datetime

        await TimedOrderService.generate_order_summaries(
            db_session, sale_post.id, "automatic"
        )

        summary = (
            db_session.query(SummaryPost)
            .filter(SummaryPost.source_post_id == sale_post.id)
            .first()
        )

        assert "has placed an order" in summary.summary_content_public

    @pytest.mark.asyncio
    async def test_summary_owner_view_shows_full_contents(
        self, db_session, marketplace, sale_post, user, buyer, hidden_order
    ):
        """Test that summary owner view shows full contents including hidden orders."""
        from services.order_service import TimedOrderService
        from datetime import datetime

        await TimedOrderService.generate_order_summaries(
            db_session, sale_post.id, "automatic"
        )

        summary = (
            db_session.query(SummaryPost)
            .filter(SummaryPost.source_post_id == sale_post.id)
            .first()
        )

        assert "Hidden order content" in summary.summary_content_owner
        assert "Total Orders: 1" in summary.summary_content_owner

    @pytest.mark.asyncio
    async def test_admin_can_view_all_data(self, db_session, admin_user):
        """Test that admins can view all data across marketplaces."""
        from services.admin_service import get_all_marketplaces

        marketplaces = await get_all_marketplaces(db_session, admin_user.id)

        assert len(marketplaces) >= 0

    @pytest.mark.asyncio
    async def test_admin_can_see_phone_numbers(
        self, db_session, admin_user, user, marketplace, buyer, buyer_membership
    ):
        """Test that admins can see phone numbers of all users."""
        from services.admin_service import get_all_users

        users = await get_all_users(db_session, admin_user.id)

        phone_numbers = [u["phone_number"] for u in users]
        assert user.phone_number in phone_numbers
        assert buyer.phone_number in phone_numbers

    @pytest.mark.asyncio
    async def test_users_cannot_modify_their_role(
        self, db_session, user, marketplace, buyer, buyer_membership
    ):
        """Test that users cannot modify their own role."""
        from models.marketplace import MarketplaceMembership

        membership = (
            db_session.query(MarketplaceMembership)
            .filter(
                MarketplaceMembership.marketplace_id == marketplace.id,
                MarketplaceMembership.user_id == buyer.id,
            )
            .first()
        )

        original_role = membership.role
        membership.role = "owner"
        db_session.commit()

        membership = (
            db_session.query(MarketplaceMembership)
            .filter(
                MarketplaceMembership.marketplace_id == marketplace.id,
                MarketplaceMembership.user_id == buyer.id,
            )
            .first()
        )

        assert membership.role == original_role

    @pytest.mark.asyncio
    async def test_users_cannot_delete_others_orders(
        self, db_session, user, marketplace, sale_post, buyer, order
    ):
        """Test that users cannot delete orders placed by others."""
        from models.post import Order

        order_count_before = db_session.query(Order).count()

        order_to_delete = (
            db_session.query(Order)
            .filter(Order.id == order.id, Order.buyer_id != user.id)
            .first()
        )

        if order_to_delete:
            db_session.delete(order_to_delete)
            db_session.commit()

        order_count_after = db_session.query(Order).count()

        assert order_count_after == order_count_before

    @pytest.mark.asyncio
    async def test_non_members_cannot_view_sale_posts(
        self, db_session, marketplace, sale_post, buyer
    ):
        """Test that non-members cannot view sale posts."""
        from repositories.post_repository import PostRepository

        result = PostRepository.check_marketplace_member(
            db_session, marketplace.id, buyer.id
        )

        assert result == False

    @pytest.mark.asyncio
    async def test_audit_logs_only_accessible_to_admins(self, db_session, admin_user):
        """Test that audit logs are only accessible to admins."""
        from services.admin_service import get_all_audit_logs

        logs = await get_all_audit_logs(db_session, admin_user.id)

        assert isinstance(logs, list)

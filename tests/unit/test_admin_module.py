# Quantum Marketplace - Admin Module Tests

import pytest
from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from models.user import User
from models.marketplace import Marketplace, MarketplaceMembership
from models.admin import Admin
from models.post import SalePost, Order


class TestAdminModule:
    """Test suite for admin module functionality."""

    @pytest.mark.asyncio
    async def test_admin_can_view_all_marketplaces(
        self, db_session, admin_user, user, marketplace, second_user, second_marketplace
    ):
        """Test that admins can view all marketplaces."""
        from services.admin_service import get_all_marketplaces

        marketplaces = await get_all_marketplaces(db_session, admin_user.id)

        assert len(marketplaces) >= 2

    @pytest.mark.asyncio
    async def test_admin_can_view_all_users(
        self, db_session, admin_user, user, second_user
    ):
        """Test that admins can view all users."""
        from services.admin_service import get_all_users

        users = await get_all_users(db_session, admin_user.id)

        assert len(users) >= 2

        user_emails = [u["email"] for u in users]
        assert user.email in user_emails
        assert second_user.email in user_emails

    @pytest.mark.asyncio
    async def test_admin_can_suspend_users(self, db_session, admin_user, user):
        """Test that admins can suspend users."""
        from services.admin_service import suspend_user

        result = await suspend_user(db_session, admin_user.id, user.id)

        user = db_session.query(User).filter(User.id == user.id).first()

        assert user.status == "suspended"

    @pytest.mark.asyncio
    async def test_admin_can_deactivate_marketplaces(
        self, db_session, admin_user, marketplace
    ):
        """Test that admins can deactivate marketplaces."""
        from services.admin_service import deactivate_marketplace

        result = await deactivate_marketplace(db_session, admin_user.id, marketplace.id)

        marketplace = (
            db_session.query(Marketplace)
            .filter(Marketplace.id == marketplace.id)
            .first()
        )

        assert marketplace.status == "suspended"

    @pytest.mark.asyncio
    async def test_admin_can_view_all_orders(
        self, db_session, admin_user, user, marketplace, sale_post
    ):
        """Test that admins can view all orders across marketplaces."""
        from services.admin_service import get_all_orders

        order = Order(
            marketplace_id=marketplace.id,
            post_id=sale_post.id,
            buyer_id=user.id,
            order_text="Test order",
            visibility="public",
            status="pending",
        )
        db_session.add(order)
        db_session.commit()

        result = await get_all_orders(db_session, admin_user.id)

        assert len(result["orders"]) >= 1

    @pytest.mark.asyncio
    async def test_admin_can_view_all_orders_with_details(
        self, db_session, admin_user, user, marketplace, sale_post
    ):
        """Test that admins can view orders with complete details."""
        from services.admin_service import get_all_orders

        order = Order(
            marketplace_id=marketplace.id,
            post_id=sale_post.id,
            buyer_id=user.id,
            order_text="Test order",
            visibility="public",
            status="pending",
        )
        db_session.add(order)
        db_session.commit()

        result = await get_all_orders(db_session, admin_user.id)

        order_data = result["orders"][0]

        assert "id" in order_data
        assert "marketplace_id" in order_data
        assert "marketplace_name" in order_data
        assert "post_id" in order_data
        assert "post_title" in order_data
        assert "buyer_id" in order_data
        assert "buyer_name" in order_data
        assert "order_text" in order_data
        assert "visibility" in order_data
        assert "status" in order_data

    @pytest.mark.asyncio
    async def test_admin_can_view_audit_logs(self, db_session, admin_user):
        """Test that admins can view audit logs."""
        from services.admin_service import get_all_audit_logs

        logs = await get_all_audit_logs(db_session, admin_user.id)

        assert isinstance(logs, list)

    @pytest.mark.asyncio
    async def test_non_admin_cannot_view_all_marketplaces(self, db_session, user):
        """Test that non-admins cannot view all marketplaces."""
        from services.admin_service import get_all_marketplaces

        with pytest.raises(Exception):
            await get_all_marketplaces(db_session, user.id)

    @pytest.mark.asyncio
    async def test_admin_can_update_order_status(
        self, db_session, admin_user, user, marketplace, sale_post
    ):
        """Test that admins can update order status."""
        from services.admin_service import update_order_status

        order = Order(
            marketplace_id=marketplace.id,
            post_id=sale_post.id,
            buyer_id=user.id,
            order_text="Test order",
            visibility="public",
            status="pending",
        )
        db_session.add(order)
        db_session.commit()

        result = await update_order_status(
            db_session, admin_user.id, order.id, "confirmed"
        )

        order = db_session.query(Order).filter(Order.id == order.id).first()

        assert order.status == "confirmed"

    @pytest.mark.asyncio
    async def test_admin_cannot_be_suspended_by_non_admin(
        self, db_session, admin_user, user
    ):
        """Test that admins cannot be suspended by non-admins."""
        from services.admin_service import suspend_user

        with pytest.raises(Exception):
            await suspend_user(db_session, user.id, admin_user.id)

    @pytest.mark.asyncio
    async def test_admin_can_view_all_users_phone_numbers(
        self, db_session, admin_user, user, second_user
    ):
        """Test that admins can view phone numbers of all users."""
        from services.admin_service import get_all_users

        users = await get_all_users(db_session, admin_user.id)

        phone_numbers = [u["phone_number"] for u in users]

        assert user.phone_number in phone_numbers
        assert second_user.phone_number in phone_numbers

    @pytest.mark.asyncio
    async def test_admin_can_deactivate_marketplace_with_members(
        self, db_session, admin_user, user, marketplace, buyer, buyer_membership
    ):
        """Test that admins can deactivate marketplaces with active members."""
        from services.admin_service import deactivate_marketplace

        result = await deactivate_marketplace(db_session, admin_user.id, marketplace.id)

        marketplace = (
            db_session.query(Marketplace)
            .filter(Marketplace.id == marketplace.id)
            .first()
        )

        assert marketplace.status == "suspended"

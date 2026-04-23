# Quantum Marketplace - Ban/Unban Tests

import pytest
from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from unittest.mock import patch

from models.user import User
from models.marketplace import Marketplace, MarketplaceMembership
from services.marketplace_service import ban_user, unban_user
from schemas.marketplace import BanRequest, UnbanRequest


class TestBanUnban:
    """Test suite for user ban/unban functionality."""

    @pytest.mark.asyncio
    async def test_owner_can_ban_user(
        self, db_session, user, marketplace, buyer, buyer_membership
    ):
        """Test that marketplace owners can ban users."""
        ban_request = BanRequest(user_id=buyer.id)

        await ban_user(db_session, user.id, marketplace.id, ban_request)

        membership = (
            db_session.query(MarketplaceMembership)
            .filter(
                MarketplaceMembership.marketplace_id == marketplace.id,
                MarketplaceMembership.user_id == buyer.id,
            )
            .first()
        )

        assert membership.status == "banned"
        assert membership.banned_at is not None

    @pytest.mark.asyncio
    async def test_banned_user_cannot_view_marketplace(
        self, db_session, user, marketplace, buyer, buyer_membership
    ):
        """Test that banned users cannot view marketplace details."""
        from services.marketplace_service import get_marketplace

        ban_request = BanRequest(user_id=buyer.id)
        await ban_user(db_session, user.id, marketplace.id, ban_request)

        with pytest.raises(HTTPException) as exc_info:
            await get_marketplace(db_session, buyer.id, marketplace.id)

        assert exc_info.value.status_code == status.HTTP_403_FORBIDDEN
        assert "banned" in str(exc_info.value.detail).lower()

    @pytest.mark.asyncio
    async def test_banned_user_cannot_place_orders(
        self, db_session, user, marketplace, sale_post, buyer, buyer_membership
    ):
        """Test that banned users cannot place orders."""
        from services.order_service import OrderService

        ban_request = BanRequest(user_id=buyer.id)
        await ban_user(db_session, user.id, marketplace.id, ban_request)

        with pytest.raises(HTTPException) as exc_info:
            await OrderService.create_order(
                db_session, buyer.id, sale_post.id, "Test order", "public"
            )

        assert exc_info.value.status_code == status.HTTP_403_FORBIDDEN

    @pytest.mark.asyncio
    async def test_banned_user_cannot_rejoin_marketplace(
        self, db_session, user, marketplace, buyer, buyer_membership
    ):
        """Test that banned users cannot rejoin marketplace."""
        from services.marketplace_service import join_marketplace

        ban_request = BanRequest(user_id=buyer.id)
        await ban_user(db_session, user.id, marketplace.id, ban_request)

        with pytest.raises(HTTPException) as exc_info:
            await join_marketplace(
                db_session,
                buyer.id,
                MarketplaceCreateRequest(code=marketplace.unique_code),
            )

        assert exc_info.value.status_code == status.HTTP_403_FORBIDDEN
        assert "banned" in str(exc_info.value.detail).lower()

    @pytest.mark.asyncio
    async def test_non_owner_cannot_ban_users(
        self, db_session, user, marketplace, buyer, second_user, second_marketplace
    ):
        """Test that non-owners cannot ban users."""
        ban_request = BanRequest(user_id=buyer.id)

        with pytest.raises(HTTPException) as exc_info:
            await ban_user(db_session, buyer.id, marketplace.id, ban_request)

        assert exc_info.value.status_code == status.HTTP_403_FORBIDDEN
        assert "owner" in str(exc_info.value.detail).lower()

    @pytest.mark.asyncio
    async def test_unban_restores_access(
        self, db_session, user, marketplace, buyer, buyer_membership
    ):
        """Test that unban restores user access to marketplace."""
        from services.marketplace_service import get_marketplace

        ban_request = BanRequest(user_id=buyer.id)
        await ban_user(db_session, user.id, marketplace.id, ban_request)

        unban_request = UnbanRequest(user_id=buyer.id)
        await unban_user(db_session, user.id, marketplace.id, unban_request)

        membership = (
            db_session.query(MarketplaceMembership)
            .filter(
                MarketplaceMembership.marketplace_id == marketplace.id,
                MarketplaceMembership.user_id == buyer.id,
            )
            .first()
        )

        assert membership.status == "active"
        assert membership.banned_at is None

        result = await get_marketplace(db_session, buyer.id, marketplace.id)

        assert result.id == marketplace.id

    @pytest.mark.asyncio
    async def test_unban_restores_order_placement(
        self, db_session, user, marketplace, sale_post, buyer, buyer_membership
    ):
        """Test that unban restores user ability to place orders."""
        from services.order_service import OrderService

        ban_request = BanRequest(user_id=buyer.id)
        await ban_user(db_session, user.id, marketplace.id, ban_request)

        unban_request = UnbanRequest(user_id=buyer.id)
        await unban_user(db_session, user.id, marketplace.id, unban_request)

        order = await OrderService.create_order(
            db_session, buyer.id, sale_post.id, "Test order", "public"
        )

        assert order is not None
        assert order["status"] == "pending"

    @pytest.mark.asyncio
    async def test_banning_non_member_does_nothing(
        self, db_session, user, marketplace, second_user
    ):
        """Test that banning a user who is not a member does nothing."""
        ban_request = BanRequest(user_id=second_user.id)

        result = await ban_user(db_session, user.id, marketplace.id, ban_request)

        membership = (
            db_session.query(MarketplaceMembership)
            .filter(
                MarketplaceMembership.marketplace_id == marketplace.id,
                MarketplaceMembership.user_id == second_user.id,
            )
            .first()
        )

        assert membership is None

    @pytest.mark.asyncio
    async def test_unbanning_non_banned_user_does_nothing(
        self, db_session, user, marketplace, buyer, buyer_membership
    ):
        """Test that unbanning a user who is not banned does nothing."""
        unban_request = UnbanRequest(user_id=buyer.id)

        result = await unban_user(db_session, user.id, marketplace.id, unban_request)

        membership = (
            db_session.query(MarketplaceMembership)
            .filter(
                MarketplaceMembership.marketplace_id == marketplace.id,
                MarketplaceMembership.user_id == buyer.id,
            )
            .first()
        )

        assert membership.status == "active"

    @pytest.mark.asyncio
    async def test_unban_by_non_owner_fails(
        self, db_session, user, marketplace, buyer, buyer_membership
    ):
        """Test that non-owners cannot unban users."""
        ban_request = BanRequest(user_id=buyer.id)
        await ban_user(db_session, user.id, marketplace.id, ban_request)

        unban_request = UnbanRequest(user_id=buyer.id)

        with pytest.raises(HTTPException) as exc_info:
            await unban_user(db_session, buyer.id, marketplace.id, unban_request)

        assert exc_info.value.status_code == status.HTTP_403_FORBIDDEN

    @pytest.mark.asyncio
    async def test_banned_user_cannot_view_marketplace_members(
        self, db_session, user, marketplace, buyer, buyer_membership
    ):
        """Test that banned users cannot view marketplace members list."""
        from services.marketplace_service import get_marketplace_members

        ban_request = BanRequest(user_id=buyer.id)
        await ban_user(db_session, user.id, marketplace.id, ban_request)

        with pytest.raises(HTTPException) as exc_info:
            await get_marketplace_members(db_session, buyer.id, marketplace.id)

        assert exc_info.value.status_code == status.HTTP_403_FORBIDDEN

    @pytest.mark.asyncio
    async def test_banned_user_cannot_leave_marketplace(
        self, db_session, user, marketplace, buyer, buyer_membership
    ):
        """Test that banned users cannot leave marketplace."""
        from services.marketplace_service import leave_marketplace

        ban_request = BanRequest(user_id=buyer.id)
        await ban_user(db_session, user.id, marketplace.id, ban_request)

        with pytest.raises(HTTPException) as exc_info:
            await leave_marketplace(db_session, buyer.id, marketplace.id)

        assert exc_info.value.status_code == status.HTTP_403_FORBIDDEN

    @pytest.mark.asyncio
    async def test_ban_records_timestamp(
        self, db_session, user, marketplace, buyer, buyer_membership
    ):
        """Test that ban records include timestamp."""
        ban_request = BanRequest(user_id=buyer.id)

        before_ban = db_session.func.now()
        await ban_user(db_session, user.id, marketplace.id, ban_request)
        after_ban = db_session.func.now()

        membership = (
            db_session.query(MarketplaceMembership)
            .filter(
                MarketplaceMembership.marketplace_id == marketplace.id,
                MarketplaceMembership.user_id == buyer.id,
            )
            .first()
        )

        assert membership.banned_at >= before_ban
        assert membership.banned_at <= after_ban

    @pytest.mark.asyncio
    async def test_unban_clears_timestamp(
        self, db_session, user, marketplace, buyer, buyer_membership
    ):
        """Test that unban clears the banned timestamp."""
        ban_request = BanRequest(user_id=buyer.id)
        await ban_user(db_session, user.id, marketplace.id, ban_request)

        unban_request = UnbanRequest(user_id=buyer.id)
        await unban_user(db_session, user.id, marketplace.id, unban_request)

        membership = (
            db_session.query(MarketplaceMembership)
            .filter(
                MarketplaceMembership.marketplace_id == marketplace.id,
                MarketplaceMembership.user_id == buyer.id,
            )
            .first()
        )

        assert membership.banned_at is None

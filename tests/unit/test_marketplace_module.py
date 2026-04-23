# Quantum Marketplace - Marketplace Module Tests

import pytest
from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from unittest.mock import patch

from models.user import User
from models.marketplace import Marketplace, MarketplaceMembership
from services.marketplace_service import (
    create_marketplace,
    get_marketplace,
    update_marketplace,
    delete_marketplace,
    join_marketplace,
    leave_marketplace,
    get_marketplace_members,
    ban_user,
    unban_user,
)
from schemas.marketplace import MarketplaceCreateRequest, BanRequest, UnbanRequest
from schemas.marketplace import MarketplaceCreateRequest as JoinRequest


class TestMarketplaceModule:
    """Test suite for marketplace module functionality."""

    @pytest.mark.asyncio
    async def test_create_marketplace_success(self, db_session, user):
        """Test successful marketplace creation."""
        request = MarketplaceCreateRequest(
            name="Test Marketplace",
            category_or_goods="Electronics",
            terms_and_conditions="No refunds",
        )

        result = await create_marketplace(db_session, user.id, request)

        assert result.id is not None
        assert result.name == "Test Marketplace"
        assert result.category_or_goods == "Electronics"
        assert result.unique_code is not None
        assert result.status == "active"

    @pytest.mark.asyncio
    async def test_create_marketplace_sets_owner(self, db_session, user):
        """Test that marketplace creation sets owner correctly."""
        request = MarketplaceCreateRequest(
            name="Test Marketplace",
            category_or_goods="Electronics",
            terms_and_conditions="No refunds",
        )

        result = await create_marketplace(db_session, user.id, request)

        marketplace = (
            db_session.query(Marketplace).filter(Marketplace.id == result.id).first()
        )

        assert marketplace.owner_id == user.id

        membership = (
            db_session.query(MarketplaceMembership)
            .filter(
                MarketplaceMembership.marketplace_id == marketplace.id,
                MarketplaceMembership.user_id == user.id,
            )
            .first()
        )

        assert membership.role == "owner"
        assert membership.status == "active"

    @pytest.mark.asyncio
    async def test_get_marketplace_success(self, db_session, user, marketplace):
        """Test getting marketplace details."""
        result = await get_marketplace(db_session, user.id, marketplace.id)

        assert result.id == marketplace.id
        assert result.name == marketplace.name
        assert result.owner_id == user.id
        assert result.owner_name == user.full_name

    @pytest.mark.asyncio
    async def test_get_marketplace_not_found(self, db_session, user):
        """Test getting non-existent marketplace."""
        with pytest.raises(HTTPException) as exc_info:
            await get_marketplace(db_session, user.id, 99999)

        assert exc_info.value.status_code == status.HTTP_404_NOT_FOUND

    @pytest.mark.asyncio
    async def test_update_marketplace_success(self, db_session, user, marketplace):
        """Test successful marketplace update."""
        request = MarketplaceCreateRequest(
            name="Updated Marketplace",
            category_or_goods="Clothing",
            terms_and_conditions="Exchange policy",
        )

        result = await update_marketplace(db_session, user.id, marketplace.id, request)

        assert result.name == "Updated Marketplace"
        assert result.category_or_goods == "Clothing"

    @pytest.mark.asyncio
    async def test_update_marketplace_not_owner(
        self, db_session, user, second_user, marketplace
    ):
        """Test that non-owners cannot update marketplace."""
        request = MarketplaceCreateRequest(
            name="Updated Marketplace",
            category_or_goods="Clothing",
            terms_and_conditions="Exchange policy",
        )

        with pytest.raises(HTTPException) as exc_info:
            await update_marketplace(
                db_session, second_user.id, marketplace.id, request
            )

        assert exc_info.value.status_code == status.HTTP_403_FORBIDDEN

    @pytest.mark.asyncio
    async def test_delete_marketplace_success(self, db_session, user, marketplace):
        """Test successful marketplace deletion (soft delete)."""
        await delete_marketplace(db_session, user.id, marketplace.id)

        marketplace = (
            db_session.query(Marketplace)
            .filter(Marketplace.id == marketplace.id)
            .first()
        )

        assert marketplace.status == "deleted"
        assert marketplace.deleted_at is not None

    @pytest.mark.asyncio
    async def test_delete_marketplace_not_owner(
        self, db_session, user, second_user, marketplace
    ):
        """Test that non-owners cannot delete marketplace."""
        with pytest.raises(HTTPException) as exc_info:
            await delete_marketplace(db_session, second_user.id, marketplace.id)

        assert exc_info.value.status_code == status.HTTP_403_FORBIDDEN

    @pytest.mark.asyncio
    async def test_join_marketplace_success(self, db_session, user, marketplace, buyer):
        """Test successful marketplace joining."""
        request = JoinRequest(code=marketplace.unique_code)

        result = await join_marketplace(db_session, buyer.id, request)

        assert result.id == marketplace.id

        membership = (
            db_session.query(MarketplaceMembership)
            .filter(
                MarketplaceMembership.marketplace_id == marketplace.id,
                MarketplaceMembership.user_id == buyer.id,
            )
            .first()
        )

        assert membership.role == "buyer"
        assert membership.status == "active"

    @pytest.mark.asyncio
    async def test_join_marketplace_not_found(self, db_session, buyer):
        """Test joining non-existent marketplace."""
        request = JoinRequest(code="nonexistentcode")

        with pytest.raises(HTTPException) as exc_info:
            await join_marketplace(db_session, buyer.id, request)

        assert exc_info.value.status_code == status.HTTP_404_NOT_FOUND

    @pytest.mark.asyncio
    async def test_join_marketplace_already_member(
        self, db_session, user, marketplace, buyer, buyer_membership
    ):
        """Test joining marketplace already member of."""
        request = JoinRequest(code=marketplace.unique_code)

        with pytest.raises(HTTPException) as exc_info:
            await join_marketplace(db_session, buyer.id, request)

        assert exc_info.value.status_code == status.HTTP_400_BAD_REQUEST

    @pytest.mark.asyncio
    async def test_leave_marketplace_success(
        self, db_session, user, marketplace, buyer, buyer_membership
    ):
        """Test successful marketplace leaving."""
        await leave_marketplace(db_session, buyer.id, marketplace.id)

        membership = (
            db_session.query(MarketplaceMembership)
            .filter(
                MarketplaceMembership.marketplace_id == marketplace.id,
                MarketplaceMembership.user_id == buyer.id,
            )
            .first()
        )

        assert membership.status == "left"
        assert membership.left_at is not None

    @pytest.mark.asyncio
    async def test_leave_marketplace_not_member(
        self, db_session, user, marketplace, second_user
    ):
        """Test leaving marketplace not member of."""
        with pytest.raises(HTTPException) as exc_info:
            await leave_marketplace(db_session, second_user.id, marketplace.id)

        assert exc_info.value.status_code == status.HTTP_403_FORBIDDEN

    @pytest.mark.asyncio
    async def test_leave_marketplace_owner_cannot_leave(
        self, db_session, user, marketplace
    ):
        """Test that owners cannot leave their own marketplace."""
        with pytest.raises(HTTPException) as exc_info:
            await leave_marketplace(db_session, user.id, marketplace.id)

        assert exc_info.value.status_code == status.HTTP_400_BAD_REQUEST
        assert "owner" in str(exc_info.value.detail).lower()

    @pytest.mark.asyncio
    async def test_get_marketplace_members_success(
        self, db_session, user, marketplace, buyer, buyer_membership
    ):
        """Test getting marketplace members."""
        members = await get_marketplace_members(db_session, user.id, marketplace.id)

        assert len(members) == 2

        user_member = next((m for m in members if m.user_id == user.id), None)
        assert user_member is not None
        assert user_member.role == "owner"

    @pytest.mark.asyncio
    async def test_get_marketplace_members_not_member(
        self, db_session, user, marketplace, second_user
    ):
        """Test getting members of marketplace not member of."""
        with pytest.raises(HTTPException) as exc_info:
            await get_marketplace_members(db_session, second_user.id, marketplace.id)

        assert exc_info.value.status_code == status.HTTP_403_FORBIDDEN

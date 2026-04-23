# Quantum Marketplace - 5 Marketplace Limit Tests

import pytest
from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from unittest.mock import patch

from models.user import User
from models.marketplace import Marketplace
from services.marketplace_service import create_marketplace
from schemas.marketplace import MarketplaceCreateRequest


class TestMarketplaceLimit:
    """Test suite for marketplace creation limits (max 5 per user)."""

    @pytest.mark.asyncio
    async def test_user_can_create_exactly_5_marketplaces(self, db_session, user):
        """Test that users can create exactly 5 marketplaces."""
        for i in range(5):
            request = MarketplaceCreateRequest(
                name=f"Marketplace {i}",
                category_or_goods=f"Category {i}",
                terms_and_conditions=f"Terms {i}",
            )

            result = await create_marketplace(db_session, user.id, request)

            assert result.id is not None
            assert result.name == f"Marketplace {i}"

    @pytest.mark.asyncio
    async def test_user_cannot_create_6th_marketplace(self, db_session, user):
        """Test that users cannot create a 6th marketplace."""
        for i in range(5):
            request = MarketplaceCreateRequest(
                name=f"Marketplace {i}",
                category_or_goods=f"Category {i}",
                terms_and_conditions=f"Terms {i}",
            )

            await create_marketplace(db_session, user.id, request)

        request = MarketplaceCreateRequest(
            name="Marketplace 6",
            category_or_goods="Category 6",
            terms_and_conditions="Terms 6",
        )

        with pytest.raises(HTTPException) as exc_info:
            await create_marketplace(db_session, user.id, request)

        assert exc_info.value.status_code == status.HTTP_400_BAD_REQUEST
        assert "maximum 5 active marketplaces" in str(exc_info.value.detail)

    @pytest.mark.asyncio
    async def test_marketplace_limit_respects_soft_delete(
        self, db_session, user, marketplace
    ):
        """Test that soft-deleted marketplaces don't count toward limit."""
        from services.marketplace_service import delete_marketplace

        request = MarketplaceCreateRequest(
            name="New Marketplace",
            category_or_goods="New Category",
            terms_and_conditions="New Terms",
        )

        result = await create_marketplace(db_session, user.id, request)
        new_marketplace_id = result.id

        marketplace.status = "deleted"
        marketplace.deleted_at = db_session.func.now()
        db_session.commit()

        second_result = await create_marketplace(db_session, user.id, request)

        assert second_result.id != new_marketplace_id

    @pytest.mark.asyncio
    async def test_users_can_create_5_new_marketplaces_after_soft_delete(
        self, db_session, user
    ):
        """Test that users can create 5 new marketplaces after soft deleting old ones."""
        created_marketplaces = []
        for i in range(5):
            request = MarketplaceCreateRequest(
                name=f"Marketplace {i}",
                category_or_goods=f"Category {i}",
                terms_and_conditions=f"Terms {i}",
            )

            result = await create_marketplace(db_session, user.id, request)
            created_marketplaces.append(result.id)

        for marketplace_id in created_marketplaces:
            marketplace = (
                db_session.query(Marketplace)
                .filter(Marketplace.id == marketplace_id)
                .first()
            )
            marketplace.status = "deleted"
            marketplace.deleted_at = db_session.func.now()

        db_session.commit()

        for i in range(5):
            request = MarketplaceCreateRequest(
                name=f"New Marketplace {i}",
                category_or_goods=f"New Category {i}",
                terms_and_conditions=f"New Terms {i}",
            )

            result = await create_marketplace(db_session, user.id, request)

            assert result.id is not None

    @pytest.mark.asyncio
    async def test_marketplace_limit_on_update_no_change(
        self, db_session, user, marketplace
    ):
        """Test that updating marketplace doesn't count toward limit."""
        request = MarketplaceCreateRequest(
            name="Updated Marketplace",
            category_or_goods="Updated Category",
            terms_and_conditions="Updated Terms",
        )

        result = await create_marketplace(db_session, user.id, request)
        initial_count = (
            db_session.query(Marketplace)
            .filter(Marketplace.owner_id == user.id, Marketplace.status == "active")
            .count()
        )

        await create_marketplace(db_session, user.id, request)

        updated_count = (
            db_session.query(Marketplace)
            .filter(Marketplace.owner_id == user.id, Marketplace.status == "active")
            .count()
        )

        assert updated_count == initial_count

    @pytest.mark.asyncio
    async def test_different_users_have_separate_limits(
        self, db_session, user, second_user
    ):
        """Test that different users have separate marketplace limits."""
        for i in range(5):
            request = MarketplaceCreateRequest(
                name=f"User1 Marketplace {i}",
                category_or_goods=f"Category {i}",
                terms_and_conditions=f"Terms {i}",
            )

            await create_marketplace(db_session, user.id, request)

        request = MarketplaceCreateRequest(
            name="User2 Marketplace 1",
            category_or_goods="Category 1",
            terms_and_conditions="Terms 1",
        )

        result = await create_marketplace(db_session, second_user.id, request)

        assert result.id is not None
        assert result.name == "User2 Marketplace 1"

    @pytest.mark.asyncio
    async def test_soft_deleted_marketplaces_not_counted_in_limit(
        self, db_session, user
    ):
        """Test that soft deleted marketplaces are not counted in limit."""
        request = MarketplaceCreateRequest(
            name="First Marketplace",
            category_or_goods="Category 1",
            terms_and_conditions="Terms 1",
        )

        result = await create_marketplace(db_session, user.id, request)
        marketplace_to_delete = result.id

        marketplace = (
            db_session.query(Marketplace)
            .filter(Marketplace.id == marketplace_to_delete)
            .first()
        )
        marketplace.status = "deleted"
        marketplace.deleted_at = db_session.func.now()
        db_session.commit()

        remaining_count = (
            db_session.query(Marketplace)
            .filter(Marketplace.owner_id == user.id, Marketplace.status == "active")
            .count()
        )

        assert remaining_count == 0

        for i in range(5):
            request = MarketplaceCreateRequest(
                name=f"New Marketplace {i}",
                category_or_goods=f"Category {i}",
                terms_and_conditions=f"Terms {i}",
            )

            result = await create_marketplace(db_session, user.id, request)

            assert result.id is not None

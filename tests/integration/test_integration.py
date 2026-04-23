# Quantum Marketplace - Integration Tests

import pytest
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from unittest.mock import patch, MagicMock

from models.user import User
from models.marketplace import Marketplace, MarketplaceMembership
from models.post import SalePost, Order, SummaryPost


class TestIntegration:
    """Integration tests for complete user journeys."""

    @pytest.mark.asyncio
    async def test_full_user_journey_register_join_place_order(self, db_session):
        """Test complete user journey: register → join marketplace → place order."""
        from services.auth_service import register_user
        from services.marketplace_service import join_marketplace
        from services.order_service import OrderService
        from schemas.auth import UserRegisterRequest
        from schemas.marketplace import MarketplaceCreateRequest

        user_data = UserRegisterRequest(
            full_name="John Doe",
            phone_number="0241234590",
            email="johnjourney@example.com",
            password="TestPass123!",
        )

        register_result = await register_user(db_session, user_data)
        user_id = register_result["user"]["id"]

        marketplace = Marketplace(
            owner_id=user_id,
            name="Test Marketplace",
            category_or_goods="Electronics",
            unique_code="journey123",
            status="active",
        )
        db_session.add(marketplace)
        membership = MarketplaceMembership(
            marketplace_id=marketplace.id,
            user_id=user_id,
            role="owner",
            status="active",
        )
        db_session.add(membership)

        post = SalePost(
            marketplace_id=marketplace.id,
            owner_id=user_id,
            post_type="standard",
            title="Test Product",
            description="Test product",
            payment_method="cash",
            payment_timing="before",
            status="active",
        )
        db_session.add(post)
        db_session.commit()

        join_request = MarketplaceCreateRequest(code="journey123")
        join_result = await join_marketplace(db_session, user_id, join_request)

        order_request = {
            "post_id": post.id,
            "order_text": "I want to buy this product",
            "visibility": "public",
        }

        order = await OrderService.create_order(
            db_session, user_id, post.id, "I want to buy this product", "public"
        )

        assert order is not None
        assert order["status"] == "pending"
        assert order["post_id"] == post.id
        assert order["buyer_id"] == user_id

    @pytest.mark.asyncio
    async def test_full_owner_journey_create_post_close_generate_summary(
        self, db_session
    ):
        """Test complete owner journey: register → create marketplace → post → close → summary."""
        from services.auth_service import register_user
        from services.marketplace_service import create_marketplace
        from services.order_service import OrderService, TimedOrderService
        from services.post_service import close_sale_post
        from schemas.auth import UserRegisterRequest
        from schemas.marketplace import MarketplaceCreateRequest

        user_data = UserRegisterRequest(
            full_name="Jane Owner",
            phone_number="0241234591",
            email="janeowner@example.com",
            password="OwnerPass123!",
        )

        register_result = await register_user(db_session, user_data)
        user_id = register_result["user"]["id"]

        marketplace_data = MarketplaceCreateRequest(
            name="Owner Marketplace",
            category_or_goods="Clothing",
            terms_and_conditions="Exchange policy",
        )

        marketplace_result = await create_marketplace(
            db_session, user_id, marketplace_data
        )

        post = SalePost(
            marketplace_id=marketplace_result.id,
            owner_id=user_id,
            post_type="timed",
            title="Timed Auction",
            description="Timed auction",
            start_time=datetime.now() - timedelta(hours=1),
            end_time=datetime.now() + timedelta(hours=1),
            payment_method="momo",
            payment_timing="after",
            status="active",
        )
        db_session.add(post)
        db_session.commit()

        order = Order(
            marketplace_id=marketplace_result.id,
            post_id=post.id,
            buyer_id=user_id,
            order_text="Bid 1",
            visibility="public",
            status="pending",
        )
        db_session.add(order)
        db_session.commit()

        result = await close_sale_post(db_session, user_id, post.id, "closed")
        assert result["success"] == True

        summary = await TimedOrderService.generate_order_summaries(
            db_session, post.id, "manual"
        )

        assert summary is not None
        assert summary["closure_type"] == "manual"
        assert summary["source_post_id"] == post.id

    @pytest.mark.asyncio
    async def test_marketplace_ban_unban_full_flow(self, db_session):
        """Test complete ban/unban flow: ban user → user cannot access → unban → user can access."""
        from services.marketplace_service import (
            create_marketplace,
            ban_user,
            unban_user,
            join_marketplace,
            get_marketplace,
        )
        from services.auth_service import register_user
        from schemas.auth import UserRegisterRequest
        from schemas.marketplace import (
            MarketplaceCreateRequest,
            BanRequest,
            UnbanRequest,
        )

        owner_data = UserRegisterRequest(
            full_name="Owner",
            phone_number="0241234592",
            email="ownerban@example.com",
            password="OwnerPass123!",
        )

        register_result = await register_user(db_session, owner_data)
        owner_id = register_result["user"]["id"]

        marketplace_data = MarketplaceCreateRequest(
            name="Ban Test Marketplace",
            category_or_goods="Test",
            terms_and_conditions="Test terms",
        )

        marketplace_result = await create_marketplace(
            db_session, owner_id, marketplace_data
        )

        buyer_data = UserRegisterRequest(
            full_name="Buyer",
            phone_number="0241234593",
            email="buyerban@example.com",
            password="BuyerPass123!",
        )

        register_result = await register_user(db_session, buyer_data)
        buyer_id = register_result["user"]["id"]

        join_request = MarketplaceCreateRequest(code=marketplace_result.unique_code)
        await join_marketplace(db_session, buyer_id, join_request)

        ban_request = BanRequest(user_id=buyer_id)
        await ban_user(db_session, owner_id, marketplace_result.id, ban_request)

        with pytest.raises(Exception):
            await get_marketplace(db_session, buyer_id, marketplace_result.id)

        unban_request = UnbanRequest(user_id=buyer_id)
        await unban_user(db_session, owner_id, marketplace_result.id, unban_request)

        marketplace = await get_marketplace(db_session, buyer_id, marketplace_result.id)
        assert marketplace.id == marketplace_result.id

    @pytest.mark.asyncio
    async def test_hidden_order_visibility_flows(self, db_session):
        """Test complete hidden order visibility flow."""
        from services.marketplace_service import create_marketplace
        from services.auth_service import register_user
        from services.order_service import OrderService
        from schemas.auth import UserRegisterRequest
        from schemas.marketplace import MarketplaceCreateRequest

        buyer1_data = UserRegisterRequest(
            full_name="Buyer1",
            phone_number="0241234594",
            email="buyer1hidden@example.com",
            password="BuyerPass123!",
        )

        register_result = await register_user(db_session, buyer1_data)
        buyer1_id = register_result["user"]["id"]

        marketplace_data = MarketplaceCreateRequest(
            name="Hidden Order Marketplace",
            category_or_goods="Electronics",
            terms_and_conditions="Test",
        )

        marketplace_result = await create_marketplace(
            db_session, buyer1_id, marketplace_data
        )

        buyer2_data = UserRegisterRequest(
            full_name="Buyer2",
            phone_number="0241234595",
            email="buyer2hidden@example.com",
            password="BuyerPass123!",
        )

        register_result = await register_user(db_session, buyer2_data)
        buyer2_id = register_result["user"]["id"]

        join_request = MarketplaceCreateRequest(code=marketplace_result.unique_code)
        await join_marketplace(db_session, buyer2_id, join_request)

        post = SalePost(
            marketplace_id=marketplace_result.id,
            owner_id=buyer1_id,
            post_type="standard",
            title="Product",
            description="Test product",
            payment_method="cash",
            payment_timing="before",
            status="active",
        )
        db_session.add(post)
        db_session.commit()

        hidden_order = await OrderService.create_order(
            db_session, buyer2_id, post.id, "Hidden order", "hidden"
        )

        orders_visible_to_buyer2 = await OrderService.get_orders_by_post(
            db_session, buyer2_id, post.id, "public"
        )
        assert len(orders_visible_to_buyer2) == 0

        orders_visible_to_owner = await OrderService.get_orders_owner_view(
            db_session, buyer1_id, post.id
        )
        assert len(orders_visible_to_owner) == 1
        assert orders_visible_to_owner[0]["order_text"] == "Hidden order"

    @pytest.mark.asyncio
    async def test_order_edit_and_cancel_flow(self, db_session):
        """Test complete order edit and cancel flow."""
        from services.marketplace_service import create_marketplace
        from services.auth_service import register_user
        from services.order_service import OrderService
        from schemas.auth import UserRegisterRequest
        from schemas.marketplace import MarketplaceCreateRequest

        buyer_data = UserRegisterRequest(
            full_name="Buyer",
            phone_number="0241234596",
            email="buyeredit@example.com",
            password="BuyerPass123!",
        )

        register_result = await register_user(db_session, buyer_data)
        buyer_id = register_result["user"]["id"]

        marketplace_data = MarketplaceCreateRequest(
            name="Order Edit Marketplace",
            category_or_goods="Electronics",
            terms_and_conditions="Test",
        )

        marketplace_result = await create_marketplace(
            db_session, buyer_id, marketplace_data
        )

        post = SalePost(
            marketplace_id=marketplace_result.id,
            owner_id=buyer_id,
            post_type="standard",
            title="Product",
            description="Test product",
            payment_method="cash",
            payment_timing="before",
            status="active",
        )
        db_session.add(post)
        db_session.commit()

        order = await OrderService.create_order(
            db_session, buyer_id, post.id, "Original order", "public"
        )

        updated_order = await OrderService.update_order(
            db_session, buyer_id, order["id"], order_text="Updated order"
        )

        assert updated_order["order_text"] == "Updated order"

        await OrderService.cancel_order(db_session, buyer_id, order["id"])

        from models.post import Order as OrderModel

        updated_order_model = (
            db_session.query(OrderModel).filter(OrderModel.id == order["id"]).first()
        )

        assert updated_order_model.status == "cancelled"

    @pytest.mark.asyncio
    async def test_multiple_users_multiple_marketplaces(self, db_session):
        """Test multiple users with multiple marketplaces."""
        from services.auth_service import register_user
        from services.marketplace_service import create_marketplace
        from schemas.auth import UserRegisterRequest
        from schemas.marketplace import MarketplaceCreateRequest

        users = []
        for i in range(3):
            user_data = UserRegisterRequest(
                full_name=f"User {i}",
                phone_number=f"024123459{i + 6}",
                email=f"user{i}multi@example.com",
                password="UserPass123!",
            )

            result = await register_user(db_session, user_data)
            users.append(result["user"]["id"])

        marketplaces = []
        for user_id in users:
            for j in range(2):
                marketplace_data = MarketplaceCreateRequest(
                    name=f"User {user_id} Marketplace {j}",
                    category_or_goods=f"Category {j}",
                    terms_and_conditions="Test",
                )

                result = await create_marketplace(db_session, user_id, marketplace_data)
                marketplaces.append(result.id)

        assert len(marketplaces) == 6

        for user_id in users:
            marketplaces_count = len(
                [
                    m
                    for m in marketplaces
                    if db_session.query(Marketplace)
                    .filter(Marketplace.id == m)
                    .first()
                    .owner_id
                    == user_id
                ]
            )
            assert marketplaces_count == 2

# Quantum Marketplace - Orders Module Tests

import pytest
from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from datetime import datetime, timedelta

from models.user import User
from models.marketplace import Marketplace, MarketplaceMembership
from models.post import SalePost, Order


class TestOrdersModule:
    """Test suite for orders module functionality."""

    @pytest.mark.asyncio
    async def test_create_order_success(
        self, db_session, user, marketplace, sale_post, buyer, buyer_membership
    ):
        """Test successful order creation."""
        from services.order_service import OrderService

        order = await OrderService.create_order(
            db_session, buyer.id, sale_post.id, "Test order", "public"
        )

        assert order is not None
        assert order["status"] == "pending"
        assert order["buyer_id"] == buyer.id
        assert order["post_id"] == sale_post.id

    @pytest.mark.asyncio
    async def test_order_visibility_public_visible_to_all(
        self,
        db_session,
        user,
        marketplace,
        sale_post,
        buyer,
        buyer_membership,
        hidden_order,
    ):
        """Test that public orders are visible to all members."""
        from services.order_service import OrderService

        orders = await OrderService.get_orders_by_post(
            db_session, buyer.id, sale_post.id, visibility="public"
        )

        assert len(orders) >= 1

    @pytest.mark.asyncio
    async def test_order_visibility_hidden_not_visible_to_others(
        self,
        db_session,
        user,
        marketplace,
        sale_post,
        buyer,
        buyer_membership,
        hidden_order,
    ):
        """Test that hidden orders are not visible to other members."""
        from services.order_service import OrderService

        orders = await OrderService.get_orders_by_post(
            db_session, buyer.id, sale_post.id, visibility="public"
        )

        assert len(orders) == 0

    @pytest.mark.asyncio
    async def test_order_owner_can_view_hidden_order(
        self,
        db_session,
        user,
        marketplace,
        sale_post,
        buyer,
        buyer_membership,
        hidden_order,
    ):
        """Test that order owner can view hidden order."""
        from services.order_service import OrderService

        orders = await OrderService.get_orders_by_post(
            db_session, buyer.id, sale_post.id, visibility="hidden"
        )

        assert len(orders) >= 1
        assert orders[0]["order_text"] == "Hidden order content"

    @pytest.mark.asyncio
    async def test_post_owner_can_view_all_orders(
        self,
        db_session,
        user,
        marketplace,
        sale_post,
        buyer,
        buyer_membership,
        hidden_order,
    ):
        """Test that post owner can view all orders."""
        from services.order_service import OrderService

        orders = await OrderService.get_orders_owner_view(
            db_session, user.id, sale_post.id
        )

        assert len(orders) >= 1
        assert orders[0]["buyer_id"] == buyer.id

    @pytest.mark.asyncio
    async def test_update_order_success(
        self, db_session, user, marketplace, sale_post, buyer, buyer_membership
    ):
        """Test successful order update."""
        from services.order_service import OrderService

        order = await OrderService.create_order(
            db_session, buyer.id, sale_post.id, "Original order", "public"
        )

        updated_order = await OrderService.update_order(
            db_session, buyer.id, order["id"], order_text="Updated order"
        )

        assert updated_order["order_text"] == "Updated order"

    @pytest.mark.asyncio
    async def test_update_order_not_buyer(
        self, db_session, user, marketplace, sale_post, buyer, buyer_membership
    ):
        """Test that non-buyers cannot update order."""
        from services.order_service import OrderService

        order = await OrderService.create_order(
            db_session, buyer.id, sale_post.id, "Original order", "public"
        )

        with pytest.raises(Exception):
            await OrderService.update_order(
                db_session, user.id, order["id"], order_text="Updated order"
            )

    @pytest.mark.asyncio
    async def test_cancel_order_success(
        self, db_session, user, marketplace, sale_post, buyer, buyer_membership
    ):
        """Test successful order cancellation."""
        from services.order_service import OrderService

        order = await OrderService.create_order(
            db_session, buyer.id, sale_post.id, "Test order", "public"
        )

        await OrderService.cancel_order(db_session, buyer.id, order["id"])

        order = db_session.query(Order).filter(Order.id == order["id"]).first()

        assert order.status == "cancelled"

    @pytest.mark.asyncio
    async def test_cancel_order_not_buyer(
        self, db_session, user, marketplace, sale_post, buyer, buyer_membership
    ):
        """Test that non-buyers cannot cancel order."""
        from services.order_service import OrderService

        order = await OrderService.create_order(
            db_session, buyer.id, sale_post.id, "Test order", "public"
        )

        with pytest.raises(Exception):
            await OrderService.cancel_order(db_session, user.id, order["id"])

    @pytest.mark.asyncio
    async def test_order_status_transitions(
        self, db_session, user, marketplace, sale_post, buyer, buyer_membership
    ):
        """Test order status transitions."""
        from services.order_service import OrderService

        order = await OrderService.create_order(
            db_session, buyer.id, sale_post.id, "Test order", "public"
        )

        assert order["status"] == "pending"

        from services.admin_service import update_order_status

        order = await update_order_status(db_session, user.id, order["id"], "confirmed")

        order_db = db_session.query(Order).filter(Order.id == order["id"]).first()

        assert order_db.status == "confirmed"

        order = await update_order_status(db_session, user.id, order["id"], "fulfilled")

        order_db = db_session.query(Order).filter(Order.id == order["id"]).first()

        assert order_db.status == "fulfilled"

    @pytest.mark.asyncio
    async def test_get_orders_by_marketplace(
        self, db_session, user, marketplace, sale_post, buyer, buyer_membership
    ):
        """Test getting orders by marketplace."""
        from services.order_service import OrderService

        order1 = await OrderService.create_order(
            db_session, buyer.id, sale_post.id, "Order 1", "public"
        )
        order2 = await OrderService.create_order(
            db_session, buyer.id, sale_post.id, "Order 2", "public"
        )

        orders = await OrderService.get_orders_by_post(
            db_session, buyer.id, sale_post.id
        )

        assert len(orders) >= 2

    @pytest.mark.asyncio
    async def test_buyer_can_view_their_orders(
        self, db_session, user, marketplace, sale_post, buyer, buyer_membership
    ):
        """Test that buyers can view their own orders."""
        from services.order_service import OrderService

        order = await OrderService.create_order(
            db_session, buyer.id, sale_post.id, "Test order", "public"
        )

        orders = await OrderService.get_orders_by_post(
            db_session, buyer.id, sale_post.id
        )

        assert len(orders) >= 1
        assert any(o["buyer_id"] == buyer.id for o in orders)

    @pytest.mark.asyncio
    async def test_cannot_order_closed_post(
        self, db_session, user, marketplace, sale_post, buyer, buyer_membership
    ):
        """Test that orders cannot be placed on closed posts."""
        from services.order_service import OrderService

        sale_post.status = "closed"
        db_session.commit()

        with pytest.raises(Exception):
            await OrderService.create_order(
                db_session, buyer.id, sale_post.id, "Test order", "public"
            )

    @pytest.mark.asyncio
    async def test_order_belongs_to_marketplace(
        self, db_session, user, marketplace, sale_post, buyer, buyer_membership
    ):
        """Test that order belongs to correct marketplace."""
        from services.order_service import OrderService

        order = await OrderService.create_order(
            db_session, buyer.id, sale_post.id, "Test order", "public"
        )

        assert order["marketplace_id"] == marketplace.id

# Test fixtures for Quantum Marketplace

import pytest
from datetime import datetime, timedelta
from unittest.mock import MagicMock, patch

from models.user import User, UserCreate, UserUpdate
from models.marketplace import Marketplace, MarketplaceMembership
from models.post import SalePost, Order, SummaryPost


@pytest.fixture
def user_data():
    """Test user data."""
    return {
        "full_name": "Test User",
        "phone_number": "0241234567",
        "email": "test@example.com",
        "password": "hashed_password",
    }


@pytest.fixture
def marketplace_data():
    """Test marketplace data."""
    return {
        "name": "Test Marketplace",
        "category_or_goods": "Electronics",
        "terms_and_conditions": "No refunds",
        "unique_code": "testcode123",
        "status": "active",
    }


@pytest.fixture
def sale_post_data():
    """Test sale post data."""
    return {
        "marketplace_id": 1,
        "post_type": "standard",
        "title": "Test Product",
        "description": "A test product",
        "payment_method": "cash",
        "payment_timing": "before",
        "status": "active",
    }


@pytest.fixture
def timed_post_data():
    """Test timed sale post data."""
    now = datetime.now()
    return {
        "marketplace_id": 1,
        "post_type": "timed",
        "title": "Timed Auction",
        "description": "Timed auction",
        "start_time": now - timedelta(hours=1),
        "end_time": now + timedelta(hours=2),
        "payment_method": "momo",
        "payment_timing": "after",
        "status": "active",
    }


@pytest.fixture
def order_data():
    """Test order data."""
    return {
        "marketplace_id": 1,
        "post_id": 1,
        "buyer_id": 1,
        "order_text": "I want to buy this",
        "visibility": "public",
        "status": "pending",
    }


@pytest.fixture
def user(user_data):
    """Create a mock user (Pydantic model)."""
    user_data["id"] = 1
    user_data["phone_verified"] = False
    user_data["email_verified"] = False
    user_data["status"] = "active"
    user_data["created_at"] = datetime.now()
    user_data["updated_at"] = datetime.now()
    return User(**user_data)


@pytest.fixture
def marketplace(user, marketplace_data):
    """Create a mock marketplace (Pydantic model)."""
    marketplace_data["id"] = 1
    marketplace_data["owner_id"] = user.id
    marketplace = Marketplace(**marketplace_data)
    marketplace.memberships = []
    return marketplace


@pytest.fixture
def sale_post(marketplace, user, sale_post_data):
    """Create a mock sale post (Pydantic model)."""
    sale_post_data["id"] = 1
    sale_post_data["owner_id"] = user.id
    post = SalePost(**sale_post_data)
    post.orders = []
    return post


@pytest.fixture
def order(marketplace, sale_post, user, order_data):
    """Create a mock order (Pydantic model)."""
    order_data["id"] = 1
    order = Order(**order_data)
    return order


@pytest.fixture
def buyer():
    """Create a mock buyer user (Pydantic model)."""
    buyer_data = {
        "full_name": "Buyer User",
        "phone_number": "0241234569",
        "email": "buyer@example.com",
        "id": 2,
        "phone_verified": False,
        "email_verified": False,
        "status": "active",
        "created_at": datetime.now(),
        "updated_at": datetime.now(),
    }
    return User(**buyer_data)


@pytest.fixture
def buyer_membership(marketplace, buyer):
    """Create a mock membership for buyer (Pydantic model)."""
    membership = MarketplaceMembership(
        marketplace_id=marketplace.id, user_id=buyer.id, role="buyer", status="active"
    )
    return membership


@pytest.fixture
def hidden_order(marketplace, sale_post, buyer, order_data):
    """Create a mock hidden order (Pydantic model)."""
    order_data["id"] = 2
    order = Order(**order_data)
    return order


@pytest.fixture
def admin_user():
    """Create a mock admin user (Pydantic model)."""
    admin_data = {
        "full_name": "Admin User",
        "phone_number": "0241234570",
        "email": "admin@example.com",
        "id": 3,
        "phone_verified": False,
        "email_verified": False,
        "status": "active",
        "created_at": datetime.now(),
        "updated_at": datetime.now(),
    }
    return User(**admin_data)

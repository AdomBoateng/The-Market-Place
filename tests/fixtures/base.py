# Test fixtures for Quantum Marketplace

import pytest
from datetime import datetime, timedelta
from unittest.mock import MagicMock, patch

from models.user import User, UserCreate, UserUpdate
from models.marketplace import Marketplace, MarketplaceMembership
from models.post import SalePost, Order, SummaryPost
from models.admin import Admin
from models.audit_log import AuditLog
from models.scheduler import JobTask, JobStatus, JobType, JobEvent


@pytest.fixture(scope="function")
def mock_db_session():
    """Create a mock database session for Supabase operations."""
    mock_session = MagicMock()
    return mock_session


@pytest.fixture
def user(mock_db_session, test_user_data):
    """Create a test user (Pydantic model)."""
    user_data = {
        **test_user_data,
        "id": 1,
        "phone_verified": False,
        "email_verified": False,
        "status": "active",
        "created_at": datetime.now(),
        "updated_at": datetime.now(),
    }
    return User(**user_data)


@pytest.fixture
def admin_user(mock_db_session, test_admin_data):
    """Create a test admin user (Pydantic model)."""
    admin_data = {
        **test_admin_data,
        "id": 2,
        "status": "active",
        "created_at": datetime.now(),
        "updated_at": datetime.now(),
    }
    return Admin(**admin_data)


@pytest.fixture
def marketplace(mock_db_session, user, marketplace_data):
    """Create a test marketplace (Pydantic model)."""
    marketplace_data["id"] = 1
    marketplace_data["owner_id"] = user.id
    marketplace = Marketplace(**marketplace_data)
    marketplace.memberships = [
        MarketplaceMembership(
            marketplace_id=1, user_id=user.id, role="owner", status="active"
        )
    ]
    return marketplace


@pytest.fixture
def second_user(mock_db_session):
    """Create a second test user (Pydantic model)."""
    user_data = {
        "full_name": "Second User",
        "phone_number": "0241234568",
        "email": "second@example.com",
        "id": 3,
        "phone_verified": False,
        "email_verified": False,
        "status": "active",
        "created_at": datetime.now(),
        "updated_at": datetime.now(),
    }
    return User(**user_data)


@pytest.fixture
def second_marketplace(mock_db_session, second_user, marketplace_data):
    """Create a second marketplace for testing isolation (Pydantic model)."""
    marketplace_data["id"] = 2
    marketplace_data["owner_id"] = second_user.id
    marketplace = Marketplace(**marketplace_data)
    marketplace.memberships = [
        MarketplaceMembership(
            marketplace_id=2, user_id=second_user.id, role="owner", status="active"
        )
    ]
    return marketplace


@pytest.fixture
def sale_post(mock_db_session, marketplace, user):
    """Create a test sale post (Pydantic model)."""
    post_data = {
        "marketplace_id": marketplace.id,
        "owner_id": user.id,
        "post_type": "standard",
        "title": "Test Product",
        "description": "Test description",
        "payment_method": "cash",
        "payment_timing": "before",
        "status": "active",
        "id": 1,
    }
    post = SalePost(**post_data)
    post.orders = []
    return post


@pytest.fixture
def timed_post(mock_db_session, marketplace, user):
    """Create a test timed sale post (Pydantic model)."""
    now = datetime.now()
    post_data = {
        "marketplace_id": marketplace.id,
        "owner_id": user.id,
        "post_type": "timed",
        "title": "Timed Auction",
        "description": "Timed auction post",
        "start_time": now - timedelta(hours=1),
        "end_time": now + timedelta(hours=2),
        "payment_method": "momo",
        "payment_timing": "after",
        "status": "active",
        "id": 2,
    }
    post = SalePost(**post_data)
    return post


@pytest.fixture
def order(mock_db_session, marketplace, sale_post, user):
    """Create a test order (Pydantic model)."""
    order_data = {
        "marketplace_id": marketplace.id,
        "post_id": sale_post.id,
        "buyer_id": user.id,
        "order_text": "I want to buy this",
        "visibility": "public",
        "status": "pending",
        "id": 1,
    }
    order = Order(**order_data)
    return order


@pytest.fixture
def buyer(mock_db_session):
    """Create a test buyer user (Pydantic model)."""
    user_data = {
        "full_name": "Buyer User",
        "phone_number": "0241234569",
        "email": "buyer@example.com",
        "id": 4,
        "phone_verified": False,
        "email_verified": False,
        "status": "active",
        "created_at": datetime.now(),
        "updated_at": datetime.now(),
    }
    return User(**user_data)


@pytest.fixture
def buyer_membership(mock_db_session, marketplace, buyer):
    """Create membership for buyer (Pydantic model)."""
    membership = MarketplaceMembership(
        marketplace_id=marketplace.id, user_id=buyer.id, role="buyer", status="active"
    )
    return membership


@pytest.fixture
def hidden_order(mock_db_session, marketplace, sale_post, buyer):
    """Create a hidden order (Pydantic model)."""
    order_data = {
        "marketplace_id": marketplace.id,
        "post_id": sale_post.id,
        "buyer_id": buyer.id,
        "order_text": "Hidden order content",
        "visibility": "hidden",
        "status": "pending",
        "id": 2,
    }
    order = Order(**order_data)
    return order

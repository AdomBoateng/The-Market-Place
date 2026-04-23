# Test fixtures for Quantum Marketplace API

import pytest
from fastapi.testclient import TestClient
from unittest.mock import MagicMock, patch

from main import app


@pytest.fixture
def client():
    """Create a test client."""
    return TestClient(app)


@pytest.fixture
def auth_headers(user):
    """Create authentication headers."""
    from jose import jwt
    from datetime import datetime, timedelta

    secret_key = "test-secret-key"
    algorithm = "HS256"

    to_encode = {
        "sub": str(user.id),
        "email": user.email,
        "exp": datetime.utcnow() + timedelta(hours=24),
    }

    encoded_jwt = jwt.encode(to_encode, secret_key, algorithm=algorithm)

    return {"Authorization": f"Bearer {encoded_jwt}"}


@pytest.fixture
def admin_auth_headers(admin_user):
    """Create admin authentication headers."""
    from jose import jwt
    from datetime import datetime, timedelta

    secret_key = "test-secret-key"
    algorithm = "HS256"

    to_encode = {
        "sub": str(admin_user.id),
        "email": admin_user.email,
        "role": "admin",
        "exp": datetime.utcnow() + timedelta(hours=24),
    }

    encoded_jwt = jwt.encode(to_encode, secret_key, algorithm=algorithm)

    return {"Authorization": f"Bearer {encoded_jwt}"}


@pytest.fixture
def authenticated_client(client, auth_headers):
    """Create an authenticated test client."""
    client.headers.update(auth_headers)
    return client


@pytest.fixture
def admin_authenticated_client(client, admin_auth_headers):
    """Create an admin authenticated test client."""
    client.headers.update(admin_auth_headers)
    return client


@pytest.fixture
def mock_current_user(user):
    """Create a mock current user."""
    with patch("middleware.auth.get_current_user") as mock:
        mock.return_value = user
        yield user


@pytest.fixture
def mock_admin_user(admin_user):
    """Create a mock admin user."""
    with patch("middleware.admin_auth.get_current_admin") as mock:
        mock.return_value = admin_user
        yield admin_user

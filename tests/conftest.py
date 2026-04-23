import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "fixtures"))

import pytest
from unittest.mock import MagicMock, patch

from base import *
from domain import *
from api import *


@pytest.fixture(scope="session", autouse=True)
def mock_supabase():
    """Mock supabase client to avoid initialization errors during test setup."""
    os.environ.setdefault("SUPABASE_URL", "")
    os.environ.setdefault("SUPABASE_SERVICE_KEY", "")
    os.environ.setdefault("SUPABASE_ANON_KEY", "")

    # Mock SupabaseClient entirely
    with patch("src.database.session.SupabaseClient") as MockSupabase:
        mock_client = MagicMock()
        mock_response = MagicMock()
        mock_client.from_.return_value = mock_response
        mock_response.select.return_value = mock_response
        mock_response.execute.return_value = []

        mock_supabase_instance = MagicMock()
        mock_supabase_instance.client = mock_client
        MockSupabase.return_value = mock_supabase_instance

        with patch("src.database.session.supabase", mock_supabase_instance):
            yield mock_client


@pytest.fixture(scope="function")
def supabase_client(mock_supabase):
    """Get the mocked Supabase client."""
    return mock_supabase

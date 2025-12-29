"""
Pytest configuration and fixtures
"""
import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture
def client():
    """Test client fixture"""
    return TestClient(app)


@pytest.fixture
def mock_user():
    """Mock user for testing"""
    return {
        "id": "test_user_id",
        "email": "test@example.com",
        "token": "test_token"
    }


@pytest.fixture
def mock_team():
    """Mock team for testing"""
    return {
        "id": "test_team_id",
        "name": "Test Team",
        "owner_id": "test_user_id",
        "usage_quota": 1000,
        "usage_current": 0
    }


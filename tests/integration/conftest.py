import pytest
from fastapi.testclient import TestClient

from app.api.dependencies import get_current_user
from app.main import app
from app.core.config import settings


@pytest.fixture
def client():
    return TestClient(app)


@pytest.fixture
def admin_client(monkeypatch):
    """Клиент с JWT админа."""
    monkeypatch.setattr(settings, "admin_vk_ids", [733882553])
    app.dependency_overrides[get_current_user] = lambda: 733882553
    yield TestClient(app)
    app.dependency_overrides.clear()


@pytest.fixture
def user_client():
    """Клиент с JWT обычного пользователя."""
    app.dependency_overrides[get_current_user] = lambda: 999999
    yield TestClient(app)
    app.dependency_overrides.clear()
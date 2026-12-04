import pytest
from unittest.mock import AsyncMock, patch
from app.api.dependencies import get_user_service
from app.main import app
from app.schemas.user_schemas import UserResponse
from datetime import datetime

def test_get_own_user_ok(user_client, monkeypatch):
    """Свой профиль — 200."""
    fake = UserResponse(
        id=1, id_vk=999999, first_name="Me", last_name=None,
        telephone=None, avatar=None, created_at=datetime.now(),
        movie_collections=[],
    )
    mock_service = AsyncMock()
    mock_service.get_user_by_id.return_value = fake
    app.dependency_overrides[get_user_service] = lambda: mock_service

    r = user_client.get("/users/1")
    assert r.status_code == 200
    assert r.json()["id_vk"] == 999999
    app.dependency_overrides.pop(get_user_service, None)


def test_get_other_user_forbidden(user_client):
    """Чужой профиль — 403."""
    fake = UserResponse(
        id=2, id_vk=111111, first_name="Other", last_name=None,
        telephone=None, avatar=None, created_at=datetime.now(),
        movie_collections=[],
    )
    mock_service = AsyncMock()
    mock_service.get_user_by_id.return_value = fake
    app.dependency_overrides[get_user_service] = lambda: mock_service

    r = user_client.get("/users/2")
    assert r.status_code == 403
    app.dependency_overrides.pop(get_user_service, None)


def test_update_other_user_forbidden(user_client):
    """Обновление чужого профиля — 403."""
    fake = UserResponse(
        id=2, id_vk=111111, first_name="Other", last_name=None,
        telephone=None, avatar=None, created_at=datetime.now(),
        movie_collections=[],
    )
    mock_service = AsyncMock()
    mock_service.get_user_by_id.return_value = fake
    app.dependency_overrides[get_user_service] = lambda: mock_service

    r = user_client.put("/users/2", json={
        "first_name": "Hacked",
        "last_name": None,
        "telephone": None,
        "avatar": None,
    })
    assert r.status_code == 403
    app.dependency_overrides.pop(get_user_service, None)


def test_delete_other_user_forbidden(user_client):
    """Удаление чужого профиля — 403."""

    fake = UserResponse(
        id=2, id_vk=111111, first_name="Other", last_name=None,
        telephone=None, avatar=None, created_at=datetime.now(),
        movie_collections=[],
    )
    mock_service = AsyncMock()
    mock_service.get_user_by_id.return_value = fake
    app.dependency_overrides[get_user_service] = lambda: mock_service

    r = user_client.delete("/users/2")
    assert r.status_code == 403
    app.dependency_overrides.pop(get_user_service, None)
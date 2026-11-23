from unittest.mock import AsyncMock, patch

import pytest

from app.factories import create_container
from app.services.ai import AiService
from app.services.movie import MovieService
from app.services.notification import NotificationService
from app.services.user import UserService


@pytest.mark.asyncio
async def test_create_container_returns_container():
    """Контейнер возвращает все сервисы с правильными типами."""
    with (
        patch("app.factories.AsyncSessionLocal") as mock_session_factory,
        patch("app.factories.HTTPClient") as mock_http_client_factory,
        patch("app.factories.HawkClient") as mock_hawk_factory,
        patch("app.factories.RedisCacheClient") as mock_redis_factory,
        patch("app.factories.GigaAiClient") as mock_giga_factory,
    ):
        mock_session_factory.return_value = AsyncMock()
        mock_http_client_factory.return_value = AsyncMock()
        mock_hawk_factory.return_value = AsyncMock()
        mock_redis_factory.return_value = AsyncMock()
        mock_giga_factory.return_value = AsyncMock()

        async with create_container() as c:
            assert isinstance(c.movie_service, MovieService)
            assert isinstance(c.user_service, UserService)
            assert isinstance(c.notification_service, NotificationService)
            assert isinstance(c.ai_service, AiService)


@pytest.mark.asyncio
async def test_create_container_closes_session():
    """Сессия БД закрывается после выхода из контекста."""
    with (
        patch("app.factories.AsyncSessionLocal") as mock_session_factory,
        patch("app.factories.HTTPClient") as mock_http_client_factory,
        patch("app.factories.HawkClient") as mock_hawk_factory,
        patch("app.factories.RedisCacheClient") as mock_redis_factory,
        patch("app.factories.GigaAiClient") as mock_giga_factory,
    ):
        mock_session = AsyncMock()
        mock_session_factory.return_value = mock_session
        mock_http_client_factory.return_value = AsyncMock()
        mock_hawk_factory.return_value = AsyncMock()
        mock_redis_factory.return_value = AsyncMock()
        mock_giga_factory.return_value = AsyncMock()

        async with create_container():
            pass

        mock_session.close.assert_awaited_once()

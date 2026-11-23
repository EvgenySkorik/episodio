from unittest.mock import AsyncMock

import pytest


@pytest.fixture
def mock_movie_repo():
    """Фейковый MovieRepository."""
    return AsyncMock()


@pytest.fixture
def mock_user_repo():
    """Фейковый UserRepository."""
    return AsyncMock()


@pytest.fixture
def mock_kino_client():
    """Фейковый KinopoiskClient."""
    return AsyncMock()

@pytest.fixture
def mock_notify_serv():
    """Фейковый NotificationService."""
    return AsyncMock()

@pytest.fixture
def make_async_session_local():
    """Фейковая асинхронная сессия."""
    return AsyncMock()

@pytest.fixture
def make_http_client():
    """Фейковый http client."""
    return AsyncMock()

@pytest.fixture
def mock_ai_service():
    """Фейковый AiService."""
    return AsyncMock()

@pytest.fixture
def mock_hawk():
    """Фейковый HawkClient."""
    return AsyncMock()

@pytest.fixture
def mock_redis():
    """Фейковый RedisCacheClient. По умолчанию кэш пуст (get → None)."""
    mock = AsyncMock()
    mock.get.return_value = None
    return mock
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from dataclasses import dataclass

from app.clients.kp_client import KinopoiskClient
from app.clients.sber_ai_client import GigaAiClient
from app.clients.vk_client import VkClient
from app.core.config import settings
from app.core.logging import get_logger
from app.db.database import AsyncSessionLocal
from app.infrastructure.hawk_client import HawkClient
from app.infrastructure.http_client import HTTPClient
from app.infrastructure.redis_client import RedisCacheClient, RedisChatClient
from app.infrastructure.websocket_manager import ConnectionManager
from app.repositories.movie_rep import MovieRepository
from app.repositories.user_rep import UserRepository
from app.services.ai import AiService
from app.services.chat import ChatService
from app.services.movie import MovieService
from app.services.notification import NotificationService
from app.services.user import UserService

logger = get_logger(__name__)

_http_client: HTTPClient | None = None
_hawk_client: HawkClient | None = None
_redis_client: RedisCacheClient | None = None
_giga_client: GigaAiClient | None = None
_ws_manager: ConnectionManager | None = None
_redis_chat_client: RedisChatClient | None = None
_chat_service: ChatService | None = None  #  отдельно от контейнера т.к. WebSocket - в app.state


def get_http_client() -> HTTPClient:
    global _http_client
    if _http_client is None:
        _http_client = HTTPClient()
    logger.debug("Возвращаем http_client")
    return _http_client


def get_hawk_client() -> HawkClient:
    global _hawk_client
    if _hawk_client is None:
        _hawk_client = HawkClient()
    logger.debug("Возвращаем hawk_client")
    return _hawk_client


def get_redis_client() -> RedisCacheClient:
    global _redis_client
    if _redis_client is None:
        _redis_client = RedisCacheClient()
        logger.info("Возвращаем redis_client")
    return _redis_client


def get_giga_client() -> GigaAiClient:
    global _giga_client
    if _giga_client is None:
        _giga_client = GigaAiClient(settings)
        logger.info("Возвращаем giga_client")
    return _giga_client


def get_redis_chat_client() -> RedisChatClient:
    global _redis_chat_client
    if _redis_chat_client is None:
        _redis_chat_client = RedisChatClient()
        logger.info("Возвращаем redis_chat_client")
    return _redis_chat_client


def get_websocket_manager() -> ConnectionManager:
    global _ws_manager
    if _ws_manager is None:
        _ws_manager = ConnectionManager(get_redis_chat_client())
        logger.info("Возвращаем websocket_manager")
    return _ws_manager


def get_chat_service() -> ChatService:
    global _chat_service
    if _chat_service is None:
        _chat_service = ChatService(
            manager=get_websocket_manager(),
            redis_chat=get_redis_chat_client(),
        )
        logger.info("Возвращаем chat_service")
    return _chat_service


@dataclass(slots=True)
class Container:
    """Контейнер всех сервисов приложения."""

    movie_service: MovieService
    user_service: UserService
    notification_service: NotificationService
    ai_service: AiService


@asynccontextmanager
async def create_container() -> AsyncIterator[Container]:
    """Создаёт контейнер со всеми сервисами.
    Одна сессия и один HTTPClient на все сервисы.
    """
    session = AsyncSessionLocal()
    http_client = get_http_client()
    hawk_client = get_hawk_client()
    redis_client = get_redis_client()
    giga_client = get_giga_client()

    try:
        movie_repository = MovieRepository(session=session)
        user_repository = UserRepository(session=session)

        kino_client = KinopoiskClient(settings=settings, http_client=http_client)
        vk_client = VkClient(http_client=http_client, settings=settings)

        notification_service = NotificationService(
            movie_repository=movie_repository,
            user_repository=user_repository,
            vk_client=vk_client,
            hawk=hawk_client,
        )

        ai_service = AiService(
            client=giga_client,
        )

        movie_service = MovieService(
            repository=movie_repository,
            kinopoisk_client=kino_client,
            notification_service=notification_service,
            ai_service=ai_service,
            hawk=hawk_client,
            cached_client=redis_client,
        )
        user_service = UserService(
            user_repo=user_repository,
            movie_repo=movie_repository,
            hawk=hawk_client,
        )

        logger.info("Создан контейнер для работы с сервисами")
        yield Container(
            movie_service=movie_service,
            user_service=user_service,
            notification_service=notification_service,
            ai_service=ai_service,
        )

    finally:
        await session.close()

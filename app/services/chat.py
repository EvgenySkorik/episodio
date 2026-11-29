import asyncio
import random
from datetime import UTC, datetime
from typing import ClassVar

from app.core.logging import get_logger
from app.infrastructure.redis_client import RedisChatClient
from app.infrastructure.websocket_manager import ConnectionManager
from app.schemas.message_schemas import ChatMessageIn, ChatMessageOut

logger = get_logger(__name__)


class ChatService:
    """Сервис для работы с Чатом"""
    RUSSIAN_NAMES: ClassVar[list[str]] = [
        "Александр", "Александра", "Алексей", "Алина", "Анастасия", "Андрей",
        "Анна", "Артём", "Богдан", "Вадим", "Валентина", "Валерия",
        "Варвара", "Виктория", "Владимир", "Всеволод", "Вячеслав", "Дарья",
        "Дмитрий", "Евгений", "Екатерина", "Елена", "Елизавета", "Иван",
        "Ирина", "Кирилл", "Ксения", "Лада", "Людмила", "Максим",
        "Мария", "Милана", "Михаил", "Наталья", "Никита", "Николай",
        "Ольга", "Павел", "Полина", "Роман", "Ростислав", "Светлана",
        "Святослав", "Сергей", "София", "Станислав", "Татьяна", "Юлия",
        "Ярослав",
    ]

    def __init__(self, manager: ConnectionManager, redis_chat: RedisChatClient):
        self._manager = manager
        self._redis = redis_chat

    def get_random_bot_name(self) -> str:
        return random.choice(self.RUSSIAN_NAMES)

    async def handle_message(self, user_id: int, user_name: str, text: str) -> None:
        """Нормализует сообщение и рассылает всем клиентам."""
        text = text.strip()
        if not text:
            return

        msg = ChatMessageIn(user_id=user_id, user_name=user_name, message=text)
        payload = ChatMessageOut(
            type="message",
            user_id=msg.user_id,
            user_name=msg.user_name,
            message=msg.message,
            timestamp=datetime.now(UTC).isoformat(),
        )
        await self._manager.broadcast(payload.model_dump())

    async def send_bot_message(self, text: str, name: str) -> None:
        """Отправляет сообщение от бота всем клиентам."""
        text = text.strip()
        if not text:
            return

        payload = ChatMessageOut(
            type="AI-bot",
            user_id=0,
            user_name=name,
            message=text,
            timestamp=datetime.now(UTC).isoformat(),
        )
        await self._manager.broadcast(payload.model_dump())

    async def send_system_message(self, text) -> None:
        """Отправляет системное сообщение всем клиентам."""
        text = text.strip()
        if not text:
            return
        payload = ChatMessageOut(
            type="system",
            user_id=0,
            user_name="Система",
            message=text,
            timestamp=datetime.now(UTC).isoformat(),
        )
        await self._manager.broadcast(payload.model_dump())

    async def get_history(self, limit: int = 50) -> list[dict]:
        """Возвращает последние N сообщений."""
        return await self._redis.get_history(limit)

    async def clear_history(self) -> int:
        """Очищает историю чата."""
        return await self._redis.clear_history()

    @staticmethod
    def get_history_text(history: list[dict]) -> str:
        """
        Нормализует историю чата для ИИ
        Args: history: List[dict]
        Returns: str
        """
        return "\n".join(
            f"{m['user_name']}: {m['message']}" for m in history
        )


async def run_ai_bot(chat_service: ChatService) -> None:
    """AI-бот: читает историю, генерит ответ, пушит в чат."""
    from app.factories import create_container

    history_no_format = await chat_service.get_history(limit=20)
    if not history_no_format:
        logger.info("AI-бот: история пуста, пропускаем")
        return

    history = chat_service.get_history_text(history_no_format)

    async with create_container() as c:
        rows = await c.movie_service._repo.get_top_rated(limit=5, offset=0)
        top_info = [
            {
                "name": movie.name,
                "year": movie.year,
                "rating": movie.rating_kp,
                "genres": movie.genres,
                "description": movie.short_description or ai_desc or "",
            }
            for movie, ai_desc in rows
        ]
        logger.debug(f"AI-бот: top_info={top_info}")
        bot_name = chat_service.get_random_bot_name()
        ai_answer = await c.ai_service.generate_message_for_chat(history, top_info, bot_name)
        await chat_service.send_bot_message(ai_answer, name=bot_name)


async def ai_bot_loop(chat_service: ChatService, interval: int = 50) -> None:
    """Фоновый цикл AI-бота."""
    while True:
        await asyncio.sleep(interval)
        try:
            await run_ai_bot(chat_service)
        except Exception as e: # noqa: BLE001
            logger.error(f"AI-бот: ошибка в цикле: {e}")

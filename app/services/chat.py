import random
from datetime import datetime, UTC

from app.infrastructure.redis_client import RedisChatClient
from app.infrastructure.websocket_manager import ConnectionManager
from app.schemas.message_schemas import ChatMessageIn, ChatMessageOut


class ChatService:
    """Сервис для работы с Чатом"""

    def __init__(self, manager: ConnectionManager, redis_chat: RedisChatClient):
        self._manager = manager
        self._redis = redis_chat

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

    async def send_bot_message(self, text: str) -> None:
        """Отправляет сообщение от бота всем клиентам."""
        text = text.strip()
        if not text:
            return

        russian_names = [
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
        payload = ChatMessageOut(
            type="AI-bot",
            user_id=0,
            user_name=random.choice(russian_names),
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

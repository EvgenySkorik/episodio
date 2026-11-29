from app.clients.sber_ai_client import GigaAiClient
from app.core.logging import get_logger

logger = get_logger(__name__)


class AiService:
    def __init__(self, client: GigaAiClient):
        self._client = client

    async def enhance_movie_description(self, description: str) -> str:
        """Переписать описание фильма с юмором."""
        SYSTEM = (
            "Ты кинокритик с юмором, бери описание фильма и переделывай его с большой долей сарказма и юмора! "
            "Отвечай сразу описанием, без обращения к пользователю, не длиннее 500 символов"
        )
        USER = f"Переделай текст в смешном , можно даже немного стебном с жаргонными выражениями формате: {description}"

        logger.info("Получен ответ от ИИ по описанию")
        return await self._client.generate(SYSTEM, USER)

    async def generate_message_for_chat(self, history: str, info: list, bot_name: str) -> str:
        """Генерирует сообщение исходя из топа фильмов для чата."""

        SYSTEM = (
            f"Ты — участник чата о кино по имени {bot_name}. Вот последние сообщения: {history}"
            f"Вот топ-5 фильмов по оценкам пользователей: {info}"
            f"Отвечай по разному, не шаблонно!"
        )
        USER = ("Напиши короткое сообщение (1-5 предложений) в чат: "
                "- если в чате обсуждают фильм — поддержи разговор;)"
                "- посоветуй один фильм из топа с кратким описанием;"
                "- если уже советовали этот фильм - советуй другой;"
                "- стиль: дружелюбный, с юмором, с фанатизмом.")

        logger.info("Получен ответ от ИИ для чата")
        return await self._client.generate(SYSTEM, USER)

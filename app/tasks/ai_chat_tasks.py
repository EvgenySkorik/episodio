# import asyncio
# from typing import Any
#
# from alembic.command import history
#
# from app.core.logging import get_logger
# from app.factories import create_container
# from app.infrastructure.celery_app import celery_app
# from app.services.chat import ChatService
#
# logger = get_logger(__name__)
#
#
# @celery_app.task(
#     name="send_message_ai_chat",
#     bind=True,
#     max_retries=3,
#     default_retry_delay=60,
#     acks_late=True,
# )
# def send_message_ai_chat(self: Any, user_id: int) -> None:
#     """Celery задача для отправки сообщения от ИИ в чат."""
#     logger.info("Запуск задачи send_message_ai_chat")
#
#     async def _run(chat_service: ChatService) -> None:
#         history = await chat_service.get_history(limit=20)
#         if not history:
#             return
#         async with create_container() as c:
#             top = await c.movie_service.get_top_rated(limit=5)
#
#
#     loop = asyncio.get_event_loop()
#     try:
#         loop.run_until_complete(_run())
#         logger.info("Задача send_message_ai_chat завершена успешно")
#     except Exception as exc:
#         logger.error(f"Ошибка: {exc}")
#         raise self.retry(exc=exc)

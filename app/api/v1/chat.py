# BETA
from datetime import UTC, datetime

from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from app.core import logging
from app.infrastructure.redis_client import RedisChatClient
from app.infrastructure.websocket_manager import ConnectionManager
from app.services.chat import ChatService

chat_rout = APIRouter(tags=["chat"])

logger = logging.get_logger(__name__)


@chat_rout.websocket("/ws/chat")
async def chat_websocket(websocket: WebSocket) -> None:
    manager = websocket.app.state.connection_manager
    redis_chat = websocket.app.state.redis_chat_client
    chat_service = ChatService(manager=manager, redis_chat=redis_chat)

    await manager.connect(websocket)
    try:
        while True:
            data = await websocket.receive_json()  # ← транспорт читает
            message_text = str(data.get("message", "")).strip()
            if not message_text:
                continue
            await chat_service.handle_message(  # ← сервис обрабатывает
                user_id=int(data.get("user_id", 0)),
                user_name=str(data.get("user_name") or "Аноним"),
                text=message_text,
            )
    except WebSocketDisconnect:
        manager.disconnect(websocket)
    except Exception as e:
        logger.warning(f"Ошибка в WebSocket соединении: {e}")
        manager.disconnect(websocket)

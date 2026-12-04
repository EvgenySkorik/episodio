import asyncio

from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import JSONResponse

from app.api.dependencies import (
    AdminVkIdDep,
    ServiceAiDep,
    ServiceMovieDep,
    ServiceUserDep,
)
from app.core.config import settings
from app.core.logging import get_logger
from app.infrastructure.redis_client import RedisChatClient
from app.infrastructure.security import (
    read_log_file,
    read_log_lines,
    verify_admin_password,
)
from app.schemas.user_schemas import UserAdminResponse, UserLoginPass
from app.services.chat import run_ai_bot

logger = get_logger(__name__)

admin_rout = APIRouter(prefix="/admin", tags=["admin"])


@admin_rout.get("/check", summary="Проверка, что пользователь — админ")
async def check_admin(
    _vk_id: AdminVkIdDep,
) -> dict[str, bool]:
    """Возвращает is_admin=True, если vk_id в whitelist (иначе 403)."""
    return {"is_admin": True}


@admin_rout.post("/login", summary="Вход в админку")
async def admin_login(
    password: UserLoginPass,
    _vk_id: AdminVkIdDep,
) -> dict[str, bool]:
    """Проверяет пароль. vk_id уже проверен через AdminVkIdDep."""
    if not verify_admin_password(password.password):
        raise HTTPException(403, "Неверный пароль")
    return {"ok": True}


@admin_rout.post("/logs", summary="Получить логи")
async def get_logs(
    _vk_id: AdminVkIdDep,
) -> JSONResponse:
    """
    Получить содержимое файла логов.
    """
    logs = await read_log_file()

    return JSONResponse(
        status_code=200, content={"logs": logs, "size": len(logs.split("\n"))}
    )


@admin_rout.post("/logs/latest", summary="Получить последние N логи")
async def get_latest_logs(
    _vk_id: AdminVkIdDep,
    lines: int = 50,
) -> JSONResponse:
    """Получить последние N строк логов"""
    logs = await read_log_lines(lines)

    return JSONResponse(status_code=200, content={"logs": logs, "lines": lines})


@admin_rout.post("/ai-balance", summary="Баланс GigaChat")
async def ai_balance(
    _vk_id: AdminVkIdDep,
    ai_service: ServiceAiDep,
):
    return await ai_service._client.balance()


@admin_rout.post("/ai-models", summary="Модели для GigaChat")
async def ai_models(
    _vk_id: AdminVkIdDep,
    ai_service: ServiceAiDep,
):
    return await ai_service._client.models()

@admin_rout.post("/chat/clear", summary="Очистить историю чата")
async def clear_chat_history(
    _vk_id: AdminVkIdDep,
    request: Request,
) -> dict[str, int]:
    """Удаляет всю историю чата из Redis."""
    redis_chat: RedisChatClient = request.app.state.redis_chat_client
    count = await redis_chat.clear_history()
    logger.info(f"Админ очистил чат, удалено сообщений: {count}")
    return {"deleted": count}

@admin_rout.post("/chat/trigger-ai", summary="Запустить AI-бота в чат")
async def trigger_ai_bot(
    _vk_id: AdminVkIdDep,
    request: Request,
) -> dict[str, str]:
    """Запуск ИИ для генерации в чат"""
    chat_service = request.app.state.chat_service
    asyncio.create_task(run_ai_bot(chat_service))
    return {"status": "started"}

@admin_rout.get("/users", summary="Список всех пользователей")
async def get_all_users(
    _vk_id: AdminVkIdDep,
    user_service: ServiceUserDep,
) -> list[UserAdminResponse]:
    """Получить всех пользователей"""
    return await user_service.get_all_users()


@admin_rout.post("/movies/{movie_id}/ai-description")
async def regenerate_movie_ai(
    movie_id: int,
    _vk_id: AdminVkIdDep,
    movie_service: ServiceMovieDep,
    model: str | None = settings.giga_ai.admin_model,
) -> dict[str, str]:
    """Регенерация описания фильма с помощью модели"""
    description = await movie_service.regenerate_ai_descriptions_with_new_model(movie_id, model=model)
    return {"ai_description": description}


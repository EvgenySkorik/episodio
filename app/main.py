import asyncio
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from hawk_python_sdk.modules.fastapi import HawkFastapi
from prometheus_fastapi_instrumentator import Instrumentator
from starlette.middleware.cors import CORSMiddleware

from app.api.except_handlers import register_exception_handlers
from app.api.v1.admin import admin_rout
from app.api.v1.auth import auth_rout
from app.api.v1.chat import chat_rout
from app.api.v1.movies import movies_rout
from app.api.v1.users import users_rout
from app.core.config import settings
from app.core.logging import setup_logging
from app.factories import (
    get_chat_service,
    get_giga_client,
    get_hawk_client,
    get_http_client,
    get_redis_chat_client,
    get_redis_client,
    get_websocket_manager,
)
from app.services.chat import ai_bot_loop


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    app.state.http_client = get_http_client()
    app.state.hawk_client = get_hawk_client()
    app.state.redis_client = get_redis_client()
    app.state.redis_chat_client = get_redis_chat_client()
    app.state.giga_client = get_giga_client()
    app.state.connection_manager = get_websocket_manager()
    app.state.chat_service = get_chat_service()  # отдельно, не живет в контейнере
    ai_task = asyncio.create_task(ai_bot_loop(
        app.state.chat_service,
        interval=settings.giga_ai.ai_answer_remain_chat_second)
    )
    # await create_tables()
    yield
    ai_task.cancel()
    try:
        await ai_task
    except asyncio.CancelledError:
        pass
    await app.state.http_client.close()
    await app.state.redis_client.close()
    await app.state.redis_chat_client.close()
    await app.state.connection_manager.close()
    # await delete_tables()


setup_logging()
app = FastAPI(
    title=settings.title,
    description=settings.description,
    version=settings.version,
    lifespan=lifespan,
    docs_url="/docs" if settings.environment == "development" else None,
    redoc_url=None,
    openapi_url="/openapi.json" if settings.environment == "development" else None,
)

instrumentator = Instrumentator()
instrumentator.instrument(app).expose(app, endpoint="/metrics", include_in_schema=False)

hawk = HawkFastapi(
    {
        "app_instance": app,
        "token": settings.hawk_secret_token,
    }
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "https://episodio.cstmarket.ru",
        "http://localhost:3000",
        "http://localhost:5173",
    ],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "PATCH"],
    allow_headers=["Authorization", "Content-Type"],
)

register_exception_handlers(app)

app.include_router(movies_rout)
app.include_router(users_rout)
app.include_router(auth_rout)
app.include_router(admin_rout)
app.include_router(chat_rout)


@app.get("/")
async def root():
    return {"status": "ok"}

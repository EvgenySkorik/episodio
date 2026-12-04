from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class PaginationSettings(BaseSettings):
    default_limit: int = 10
    default_page: int = 1


class DatabaseSettings(BaseSettings):
    """Класс с настройками PostgreSQL"""

    server: str = ""
    user: str = ""
    password: str = ""
    db: str = ""

    @property
    def url(self) -> str:
        return (
            f"postgresql+asyncpg://{self.user}:{self.password}@{self.server}/{self.db}"
        )


class KinopoiskSettings(BaseSettings):
    """Класс с настройками АПИ Кинопоиска"""

    url: str = "https://api.poiskkino.dev/"
    api_key: str = ""

    @property
    def headers(self) -> dict:
        return {
            "accept": "application/json",
            "X-API-KEY": self.api_key,
        }


class VkSettings(BaseSettings):
    token: str = "default"
    secret_key: str = ""
    api_url: str = "https://api.vk.com/method/"
    api_version: str = "5.199"


class CelerySettings(BaseSettings):
    """Класс с настройками Celery, Redis"""

    broker_url: str = ""
    result_backend: str = ""
    task_serializer: str = "json"
    result_serializer: str = "json"
    accept_content: list[str] = ["json"]
    timezone: str = "UTC"
    enable_utc: bool = True
    semaphore_limit: int = 5
    semaphore_timeout_rps: float = 0.2

    check_series_hour: int = 6
    check_series_minute: int = 6
    check_series_day: int = 1

    generate_ai_hour: int = 5
    generate_ai_minute: int = 0


class RedisSettings(BaseSettings):
    host: str = "localhost"
    port: int = 6379
    password: str = ""
    cache_db: int = 1
    chat_db: int = 2


class GigaAiSettings(BaseSettings):
    base_url: str = "https://api.giga.chat/v1"
    credentials: str = ""
    model: str = "GigaChat-2"
    admin_model: str = "GigaChat-2-Max"
    ai_answer_remain_chat_second: int = 42000 # Время через сколько ИИ пишет в чат в сек.


class AppSettings(BaseSettings):
    """Класс с общими настройками"""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        env_nested_delimiter="__",
        extra="ignore",
    )

    postgres: DatabaseSettings = DatabaseSettings()
    kinopoisk: KinopoiskSettings = KinopoiskSettings()
    vk: VkSettings = VkSettings()
    celery: CelerySettings = CelerySettings()
    pagination: PaginationSettings = PaginationSettings()
    redis: RedisSettings = RedisSettings()
    giga_ai: GigaAiSettings = GigaAiSettings()

    secret_jwt_key: str = ""
    hawk_secret_token: str = ""

    title: str = "Episodio"
    description: str = "API для поиска и хранения фильмов и сериалов"
    version: str = "2.0.0"

    environment: str = "production"  # "development" или "production"
    cors_origins: list[str] = ["https://episodio.cstmarket.ru"]

    log_file_name: str = "KinoMovieApi.log"
    logs_password: str = ""
    log_level: str = "DEBUG"
    admin_vk_ids: list[int] = []

    @property
    def log_file_path(self) -> Path:
        """Возвращает путь к файлу логов"""
        return Path(self.log_file_name)


settings: AppSettings = AppSettings()

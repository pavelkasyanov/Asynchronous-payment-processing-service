import os
from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    APP_NAME: str = "Payment Processing Service"
    APP_HOST: str = "0.0.0.0"
    APP_PORT: int = 8001
    DEBUG: bool = True

    DATABASE_URL: str = "postgresql+asyncpg://user:password@localhost:5432/payments"

    RABBITMQ_URL: str = "amqp://guest:guest@localhost:5672/%2F"
    MAIN_EXCHANGE_NAME: str = "payments"
    RETRY_EXCHANGE_NAME: str = "payments.retry"
    MAIN_QUEUE_NAME: str = "payments.new"
    DEAD_LETTER_QUEUE: str = "payments.new.dlq"

    MAX_WEBHOOK_RETRY_COUNT: int = 2

    API_KEY: str = os.getenv("API_KEY", "dev_key")

    LOG_LEVEL: str = "INFO"
    LOG_FORMAT: str = "%(asctime)s | %(levelname)s | %(name)s | %(message)s"
    LOG_DATE_FORMAT: str = "%Y-%m-%d %H:%M:%S"


@lru_cache
def get_settings() -> Settings:
    return Settings()

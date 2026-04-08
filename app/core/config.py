from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = Field(default="bas-retail-automation-service", alias="APP_NAME")
    app_env: str = Field(default="local", alias="APP_ENV")
    app_debug: bool = Field(default=True, alias="APP_DEBUG")
    database_url: str = Field(default="sqlite:///./local.db", alias="DATABASE_URL")
    crm_base_url: str = Field(default="https://crm.example.com/api", alias="CRM_BASE_URL")
    crm_api_key: str = Field(default="change-me", alias="CRM_API_KEY")
    sentry_dsn: str | None = Field(default=None, alias="SENTRY_DSN")
    worker_poll_interval_seconds: int = Field(default=10, alias="WORKER_POLL_INTERVAL_SECONDS")
    max_retry_count: int = Field(default=5, alias="MAX_RETRY_COUNT")

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()

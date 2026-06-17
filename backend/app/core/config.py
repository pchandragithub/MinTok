"""Application configuration."""

from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Runtime configuration loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_prefix="MINTOK_",
        extra="ignore",
    )

    env: str = "local"
    log_level: str = "INFO"
    provider: str = "openai"
    default_model: str = "gpt-4o-mini"
    openai_base_url: str = "https://api.openai.com/v1"
    openai_api_key: str | None = Field(default=None, repr=False)
    request_timeout_seconds: float = 60
    store_prompts: bool = False


@lru_cache
def get_settings() -> Settings:
    """Return cached settings for the running process."""

    return Settings()

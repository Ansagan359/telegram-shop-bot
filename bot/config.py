"""Typed settings loaded from environment variables (and a local .env)."""

from __future__ import annotations

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """All runtime configuration, validated on startup."""

    bot_token: str
    admin_id: int | None = None
    shop_name: str = "Aurora Goods"
    currency: str = "$"
    log_level: str = "INFO"

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")


def load_settings() -> Settings:
    """Build settings, raising a clear error if the token is missing."""
    return Settings()  # type: ignore[call-arg]

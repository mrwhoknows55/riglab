"""Application settings, loaded from the environment."""

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Runtime configuration, overridable via ``RIGLAB_`` env vars."""

    model_config = SettingsConfigDict(env_prefix="RIGLAB_", env_file=".env")

    app_name: str = "riglab-api"
    version: str = "0.1.0"
    environment: str = "dev"

    # Origins allowed to call the API from a browser.
    cors_origins: list[str] = ["*"]


@lru_cache
def get_settings() -> Settings:
    """Return a cached Settings instance."""
    return Settings()

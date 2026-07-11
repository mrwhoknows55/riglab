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

    # Regex match for allowed origins, in addition to cors_origins — covers
    # wildcard subdomains (e.g. https://riglab.avadhut.dev, preview deploys)
    # that an exact-match list can't express.
    cors_origin_regex: str | None = r"^https://([a-zA-Z0-9-]+\.)?avadhut\.dev$"

    # OpenRouter (LLM provider for /generate). No defaults: the model choice
    # is a deployment decision, not something baked into application logic.
    openrouter_api_key: str
    openrouter_model: str

    # API keys accepted in the `x-api-key` header (comma-separated). Keys also
    # listed in master_api_keys bypass rate limits. When BOTH lists are empty,
    # auth AND rate limiting are disabled (open mode) — convenient for local
    # dev and tests. Set real values in .env for production; the .env file is
    # gitignored, so these secrets never land in the repo.
    api_keys: str = ""
    master_api_keys: str = ""

    # Fixed-window rate limit for /generate, keyed by (api key + client IP).
    # Master keys are exempt.
    rate_limit_requests: int = 10
    rate_limit_window_seconds: int = 60

    def key_registry(self) -> dict[str, bool]:
        """Map every valid API key to whether it is a master key.

        Master keys (rate-limit exempt) win over plain keys if a value appears
        in both lists. An empty registry means auth is disabled.
        """
        registry: dict[str, bool] = {}
        for raw in self.api_keys.split(","):
            key = raw.strip()
            if key:
                registry.setdefault(key, False)
        for raw in self.master_api_keys.split(","):
            key = raw.strip()
            if key:
                registry[key] = True
        return registry


@lru_cache
def get_settings() -> Settings:
    """Return a cached Settings instance."""
    return Settings()

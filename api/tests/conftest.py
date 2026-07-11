"""Shared pytest fixtures. Sets required env vars before any app import,
since Settings() now requires OpenRouter config with no defaults."""

import os

os.environ.setdefault("RIGLAB_OPENROUTER_API_KEY", "test-key")
os.environ.setdefault("RIGLAB_OPENROUTER_MODEL", "test-model")

# Neutralize any real API keys in a local .env so the default test app runs in
# open mode (auth + rate limiting off). Tests that exercise auth/rate limiting
# opt in explicitly by overriding get_settings (see test_auth / test_ratelimit).
os.environ.setdefault("RIGLAB_API_KEYS", "")
os.environ.setdefault("RIGLAB_MASTER_API_KEYS", "")

import pytest


@pytest.fixture
def anyio_backend() -> str:
    return "asyncio"


from fastapi.testclient import TestClient

from main import app as fastapi_app


@pytest.fixture
def client() -> TestClient:
    return TestClient(fastapi_app)

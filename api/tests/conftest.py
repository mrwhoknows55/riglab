"""Shared pytest fixtures. Sets required env vars before any app import,
since Settings() now requires OpenRouter config with no defaults."""

import os

os.environ.setdefault("RIGLAB_OPENROUTER_API_KEY", "test-key")
os.environ.setdefault("RIGLAB_OPENROUTER_MODEL", "test-model")

import pytest


@pytest.fixture
def anyio_backend() -> str:
    return "asyncio"


from fastapi.testclient import TestClient

from main import app as fastapi_app


@pytest.fixture
def client() -> TestClient:
    return TestClient(fastapi_app)

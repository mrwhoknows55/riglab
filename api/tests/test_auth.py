"""Auth tests for the x-api-key gate on POST /generate."""

import pytest

from app.api.routes import generate as generate_route
from app.core.config import Settings, get_settings
from main import app

from tests.test_generate_route import _fixture_catalog

FRONTEND_KEY = "frontend-test-key"
ADMIN_KEY = "admin-test-key"


@pytest.fixture(autouse=True)
def _patch_catalog(monkeypatch):
    monkeypatch.setattr(generate_route, "_catalog", _fixture_catalog())


@pytest.fixture(autouse=True)
def _mock_pick_parts(monkeypatch):
    async def fake_pick_parts(prompt, budget, catalog, settings):
        return {
            "summary": "A build.",
            "cpu": "cpu-a", "motherboard": "mobo-am5", "ram": "ram-ddr5",
            "gpu": "gpu-a", "case": "case-big", "psu": "psu-750",
            "storage": "storage-a", "cooler": "cooler-a",
        }

    monkeypatch.setattr(generate_route, "pick_parts", fake_pick_parts)


@pytest.fixture
def with_keys():
    """Enable auth by overriding settings with configured keys."""
    def _settings() -> Settings:
        return Settings(api_keys=FRONTEND_KEY, master_api_keys=ADMIN_KEY)

    app.dependency_overrides[get_settings] = _settings
    yield
    app.dependency_overrides.pop(get_settings, None)


def _generate(client, key: str | None = None):
    headers = {"x-api-key": key} if key is not None else {}
    return client.post("/generate", json={"prompt": "a build"}, headers=headers)


def test_open_mode_allows_request_without_key(client):
    # No keys configured (conftest default) -> auth disabled.
    assert _generate(client).status_code == 200


def test_missing_key_is_rejected(client, with_keys):
    assert _generate(client).status_code == 401


def test_invalid_key_is_rejected(client, with_keys):
    assert _generate(client, "not-a-real-key").status_code == 401


def test_valid_frontend_key_is_accepted(client, with_keys):
    assert _generate(client, FRONTEND_KEY).status_code == 200


def test_valid_master_key_is_accepted(client, with_keys):
    assert _generate(client, ADMIN_KEY).status_code == 200


def test_health_stays_open_when_auth_enabled(client, with_keys):
    assert client.get("/health").status_code == 200

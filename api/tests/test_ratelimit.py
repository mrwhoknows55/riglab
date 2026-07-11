"""Rate-limit tests: the RateLimiter unit and its /generate integration."""

import pytest

from app.api.routes import generate as generate_route
from app.core import ratelimit
from app.core.config import Settings, get_settings
from app.core.ratelimit import RateLimiter
from main import app

from tests.test_auth import ADMIN_KEY, FRONTEND_KEY, _generate


# --- RateLimiter unit -------------------------------------------------------

def test_allows_up_to_limit_then_blocks():
    limiter = RateLimiter(limit=2, window_seconds=60)
    assert limiter.check("k")[0] is True
    assert limiter.check("k")[0] is True
    allowed, retry_after = limiter.check("k")
    assert allowed is False
    assert retry_after > 0


def test_distinct_keys_are_independent():
    limiter = RateLimiter(limit=1, window_seconds=60)
    assert limiter.check("a")[0] is True
    assert limiter.check("b")[0] is True  # different bucket, not blocked
    assert limiter.check("a")[0] is False


def test_reset_clears_hits():
    limiter = RateLimiter(limit=1, window_seconds=60)
    assert limiter.check("k")[0] is True
    assert limiter.check("k")[0] is False
    limiter.reset()
    assert limiter.check("k")[0] is True


def test_expired_hits_fall_out_of_window():
    limiter = RateLimiter(limit=1, window_seconds=0)  # everything is already stale
    assert limiter.check("k")[0] is True
    assert limiter.check("k")[0] is True


# --- /generate integration --------------------------------------------------

@pytest.fixture(autouse=True)
def _catalog_and_llm(monkeypatch):
    from tests.test_generate_route import _fixture_catalog

    monkeypatch.setattr(generate_route, "_catalog", _fixture_catalog())

    async def fake_pick_parts(prompt, budget, catalog, settings):
        return {
            "summary": "A build.",
            "cpu": "cpu-a", "motherboard": "mobo-am5", "ram": "ram-ddr5",
            "gpu": "gpu-a", "case": "case-big", "psu": "psu-750",
            "storage": "storage-a", "cooler": "cooler-a",
        }

    monkeypatch.setattr(generate_route, "pick_parts", fake_pick_parts)


@pytest.fixture
def limited(monkeypatch):
    """Auth on + a tiny limit of 2 requests, reset between tests."""
    def _settings() -> Settings:
        return Settings(api_keys=FRONTEND_KEY, master_api_keys=ADMIN_KEY)

    app.dependency_overrides[get_settings] = _settings
    monkeypatch.setattr(ratelimit.generate_limiter, "limit", 2)
    ratelimit.generate_limiter.reset()
    yield
    ratelimit.generate_limiter.reset()
    app.dependency_overrides.pop(get_settings, None)


def test_frontend_key_is_throttled_after_limit(client, limited):
    assert _generate(client, FRONTEND_KEY).status_code == 200
    assert _generate(client, FRONTEND_KEY).status_code == 200
    blocked = _generate(client, FRONTEND_KEY)
    assert blocked.status_code == 429
    assert "Retry-After" in blocked.headers


def test_master_key_bypasses_limit(client, limited):
    for _ in range(5):
        assert _generate(client, ADMIN_KEY).status_code == 200

"""Tests for app.services.llm."""

import json

import httpx
import pytest

from app.core.config import Settings
from app.services.catalog import Catalog, Part
from app.services.llm import LLMError, pick_parts

pytestmark = pytest.mark.anyio


def _catalog() -> Catalog:
    return Catalog({
        "cpu": [Part(id="cpu-a", category="cpu", name="CPU A", price=200.0, socket="AM5", tdp=105)],
        "motherboard": [Part(id="mobo-a", category="motherboard", name="Mobo A", price=150.0, socket="AM5", ram_type="DDR5")],
        "ram": [Part(id="ram-a", category="ram", name="RAM A", price=100.0, ram_type="DDR5")],
        "gpu": [Part(id="gpu-a", category="gpu", name="GPU A", price=500.0, tdp=250, length_mm=300)],
        "case": [Part(id="case-a", category="case", name="Case A", price=90.0, max_gpu_length_mm=340)],
        "psu": [Part(id="psu-a", category="psu", name="PSU A", price=90.0, wattage=750)],
        "storage": [Part(id="storage-a", category="storage", name="SSD A", price=50.0)],
        "cooler": [Part(id="cooler-a", category="cooler", name="Cooler A", price=30.0)],
    })


def _settings() -> Settings:
    return Settings(openrouter_api_key="test-key", openrouter_model="test-model", _env_file=None)


def _fake_response(payload: dict, url: str) -> httpx.Response:
    body = {"choices": [{"message": {"content": json.dumps(payload)}}]}
    return httpx.Response(200, json=body, request=httpx.Request("POST", url))


async def test_pick_parts_returns_summary_and_all_categories(monkeypatch):
    expected = {
        "summary": "A tidy AM5 build.",
        "cpu": "cpu-a", "motherboard": "mobo-a", "ram": "ram-a",
        "gpu": "gpu-a", "case": "case-a", "psu": "psu-a",
        "storage": "storage-a", "cooler": "cooler-a",
    }

    async def fake_post(self, url, **kwargs):
        return _fake_response(expected, url)

    monkeypatch.setattr(httpx.AsyncClient, "post", fake_post)
    result = await pick_parts("quiet 1440p build", "$1500", _catalog(), _settings())
    assert result == expected


async def test_pick_parts_raises_llm_error_on_http_failure(monkeypatch):
    async def fake_post(self, url, **kwargs):
        raise httpx.ConnectTimeout("timed out")

    monkeypatch.setattr(httpx.AsyncClient, "post", fake_post)
    with pytest.raises(LLMError):
        await pick_parts("quiet 1440p build", "$1500", _catalog(), _settings())


async def test_pick_parts_raises_llm_error_on_unparseable_content(monkeypatch):
    async def fake_post(self, url, **kwargs):
        body = {"choices": [{"message": {"content": "not json"}}]}
        return httpx.Response(200, json=body, request=httpx.Request("POST", url))

    monkeypatch.setattr(httpx.AsyncClient, "post", fake_post)
    with pytest.raises(LLMError):
        await pick_parts("quiet 1440p build", "$1500", _catalog(), _settings())


async def test_pick_parts_raises_llm_error_on_missing_category(monkeypatch):
    incomplete = {"summary": "oops", "cpu": "cpu-a"}

    async def fake_post(self, url, **kwargs):
        return _fake_response(incomplete, url)

    monkeypatch.setattr(httpx.AsyncClient, "post", fake_post)
    with pytest.raises(LLMError):
        await pick_parts("quiet 1440p build", "$1500", _catalog(), _settings())

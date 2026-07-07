"""Route tests for POST /generate, with the LLM call mocked."""

import pytest

from app.api.routes import generate as generate_route
from app.services.catalog import Catalog, Part
from app.services.llm import LLMError


def _fixture_catalog() -> Catalog:
    return Catalog({
        "cpu": [Part(id="cpu-a", category="cpu", name="CPU A", price=200.0, socket="AM5", tdp=105)],
        "motherboard": [
            Part(id="mobo-am5", category="motherboard", name="Mobo AM5", price=150.0, socket="AM5", ram_type="DDR5"),
            Part(id="mobo-lga1700", category="motherboard", name="Mobo LGA1700", price=110.0, socket="LGA1700", ram_type="DDR4"),
        ],
        "ram": [Part(id="ram-ddr5", category="ram", name="RAM DDR5", price=100.0, ram_type="DDR5")],
        "gpu": [Part(id="gpu-a", category="gpu", name="GPU A", price=500.0, tdp=250, length_mm=300)],
        "case": [Part(id="case-big", category="case", name="Big Case", price=90.0, max_gpu_length_mm=340)],
        "psu": [Part(id="psu-750", category="psu", name="PSU 750W", price=90.0, wattage=750)],
        "storage": [Part(id="storage-a", category="storage", name="SSD A", price=50.0, capacity_gb=1000, interface="NVMe")],
        "cooler": [Part(id="cooler-a", category="cooler", name="Cooler A", price=30.0, cooler_type="air", cooler_size_mm=120)],
    })


@pytest.fixture(autouse=True)
def _patch_catalog(monkeypatch):
    monkeypatch.setattr(generate_route, "_catalog", _fixture_catalog())


def test_generate_returns_clean_pick(client, monkeypatch):
    async def fake_pick_parts(prompt, budget, catalog, settings):
        return {
            "summary": "A quiet AM5 build.",
            "cpu": "cpu-a", "motherboard": "mobo-am5", "ram": "ram-ddr5",
            "gpu": "gpu-a", "case": "case-big", "psu": "psu-750",
            "storage": "storage-a", "cooler": "cooler-a",
        }

    monkeypatch.setattr(generate_route, "pick_parts", fake_pick_parts)

    response = client.post("/generate", json={"prompt": "quiet 1440p build", "budget": "$1500"})

    assert response.status_code == 200
    body = response.json()
    assert body["summary"] == "A quiet AM5 build."
    assert body["swaps"] == []
    assert body["total_price"] == pytest.approx(200.0 + 150.0 + 100.0 + 500.0 + 90.0 + 90.0 + 50.0 + 30.0)
    categories = {part["category"] for part in body["parts"]}
    assert categories == {"cpu", "motherboard", "ram", "gpu", "case", "psu", "storage", "cooler"}


def test_generate_applies_swap_and_reports_it(client, monkeypatch):
    async def fake_pick_parts(prompt, budget, catalog, settings):
        return {
            "summary": "A build with a mismatched motherboard.",
            "cpu": "cpu-a", "motherboard": "mobo-lga1700", "ram": "ram-ddr5",
            "gpu": "gpu-a", "case": "case-big", "psu": "psu-750",
            "storage": "storage-a", "cooler": "cooler-a",
        }

    monkeypatch.setattr(generate_route, "pick_parts", fake_pick_parts)

    response = client.post("/generate", json={"prompt": "quiet 1440p build"})

    assert response.status_code == 200
    body = response.json()
    assert len(body["swaps"]) == 1
    assert body["swaps"][0]["category"] == "motherboard"
    picked_mobo = next(p for p in body["parts"] if p["category"] == "motherboard")
    assert picked_mobo["name"] == "Mobo AM5"


def test_generate_returns_502_when_llm_fails(client, monkeypatch):
    async def failing_pick_parts(prompt, budget, catalog, settings):
        raise LLMError("OpenRouter timed out")

    monkeypatch.setattr(generate_route, "pick_parts", failing_pick_parts)

    response = client.post("/generate", json={"prompt": "quiet 1440p build"})

    assert response.status_code == 502

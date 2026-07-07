"""Tests for app.services.compatibility."""

import pytest

from app.services.catalog import Catalog, Part
from app.services.compatibility import validate_and_fix


def _catalog() -> Catalog:
    return Catalog({
        "cpu": [
            Part(id="cpu-a", category="cpu", name="CPU A", price=200.0, socket="AM5", tdp=105),
        ],
        "motherboard": [
            Part(id="mobo-am5", category="motherboard", name="Mobo AM5", price=150.0, socket="AM5", ram_type="DDR5"),
            Part(id="mobo-am5-cheap", category="motherboard", name="Mobo AM5 Cheap", price=90.0, socket="AM5", ram_type="DDR5"),
            Part(id="mobo-lga1700", category="motherboard", name="Mobo LGA1700", price=110.0, socket="LGA1700", ram_type="DDR4"),
        ],
        "ram": [
            Part(id="ram-ddr5", category="ram", name="RAM DDR5", price=100.0, ram_type="DDR5"),
            Part(id="ram-ddr5-cheap", category="ram", name="RAM DDR5 Cheap", price=80.0, ram_type="DDR5"),
            Part(id="ram-ddr4", category="ram", name="RAM DDR4", price=60.0, ram_type="DDR4"),
        ],
        "gpu": [
            Part(id="gpu-a", category="gpu", name="GPU A", price=500.0, tdp=350, length_mm=300),
        ],
        "case": [
            Part(id="case-small", category="case", name="Small Case", price=70.0, max_gpu_length_mm=280),
            Part(id="case-big", category="case", name="Big Case", price=90.0, max_gpu_length_mm=340),
            Part(id="case-big-expensive", category="case", name="Big Expensive Case", price=150.0, max_gpu_length_mm=350),
        ],
        "psu": [
            Part(id="psu-500", category="psu", name="PSU 500W", price=60.0, wattage=500),
            Part(id="psu-750", category="psu", name="PSU 750W", price=90.0, wattage=750),
            Part(id="psu-750-expensive", category="psu", name="PSU 750W Premium", price=130.0, wattage=750),
        ],
        "storage": [Part(id="storage-a", category="storage", name="SSD A", price=50.0)],
        "cooler": [Part(id="cooler-a", category="cooler", name="Cooler A", price=30.0)],
    })


def _base_picks(catalog: Catalog) -> dict:
    return {
        "cpu": catalog.find("cpu", "cpu-a"),
        "motherboard": catalog.find("motherboard", "mobo-am5"),
        "ram": catalog.find("ram", "ram-ddr5"),
        "gpu": catalog.find("gpu", "gpu-a"),
        "case": catalog.find("case", "case-big"),
        "psu": catalog.find("psu", "psu-750"),
        "storage": catalog.find("storage", "storage-a"),
        "cooler": catalog.find("cooler", "cooler-a"),
    }


def test_no_swaps_when_all_compatible():
    catalog = _catalog()
    picks = _base_picks(catalog)
    fixed, swaps = validate_and_fix(picks, catalog)
    assert swaps == []
    assert fixed["motherboard"].id == "mobo-am5"


def test_socket_mismatch_swaps_to_cheapest_matching_motherboard():
    catalog = _catalog()
    picks = _base_picks(catalog)
    picks["motherboard"] = catalog.find("motherboard", "mobo-lga1700")
    fixed, swaps = validate_and_fix(picks, catalog)
    assert fixed["motherboard"].id == "mobo-am5-cheap"
    assert swaps[0].category == "motherboard"


def test_ram_type_mismatch_swaps_to_cheapest_matching_ram():
    catalog = _catalog()
    picks = _base_picks(catalog)
    picks["ram"] = catalog.find("ram", "ram-ddr4")
    fixed, swaps = validate_and_fix(picks, catalog)
    assert fixed["ram"].id == "ram-ddr5-cheap"
    assert any(s.category == "ram" for s in swaps)


def test_psu_underpowered_swaps_to_cheapest_sufficient_psu():
    catalog = _catalog()
    picks = _base_picks(catalog)
    picks["psu"] = catalog.find("psu", "psu-500")
    # required = 1.2 * (105 + 350) = 546W; 500W is insufficient.
    fixed, swaps = validate_and_fix(picks, catalog)
    assert fixed["psu"].id == "psu-750"
    assert any(s.category == "psu" for s in swaps)


def test_gpu_too_long_swaps_to_cheapest_fitting_case():
    catalog = _catalog()
    picks = _base_picks(catalog)
    picks["case"] = catalog.find("case", "case-small")
    fixed, swaps = validate_and_fix(picks, catalog)
    assert fixed["case"].id == "case-big"
    assert any(s.category == "case" for s in swaps)


def test_multiple_failures_produce_ordered_swaps():
    catalog = _catalog()
    picks = _base_picks(catalog)
    picks["motherboard"] = catalog.find("motherboard", "mobo-lga1700")
    picks["ram"] = catalog.find("ram", "ram-ddr4")
    picks["psu"] = catalog.find("psu", "psu-500")
    picks["case"] = catalog.find("case", "case-small")
    fixed, swaps = validate_and_fix(picks, catalog)
    assert [s.category for s in swaps] == ["motherboard", "ram", "psu", "case"]


def test_raises_when_no_compatible_alternative_exists():
    catalog = Catalog({
        "cpu": [Part(id="cpu-a", category="cpu", name="CPU A", price=200.0, socket="AM5", tdp=105)],
        "motherboard": [Part(id="mobo-lga1700", category="motherboard", name="Mobo LGA1700", price=110.0, socket="LGA1700", ram_type="DDR4")],
        "ram": [Part(id="ram-ddr4", category="ram", name="RAM DDR4", price=60.0, ram_type="DDR4")],
        "gpu": [Part(id="gpu-a", category="gpu", name="GPU A", price=500.0, tdp=350, length_mm=300)],
        "case": [Part(id="case-big", category="case", name="Big Case", price=90.0, max_gpu_length_mm=340)],
        "psu": [Part(id="psu-750", category="psu", name="PSU 750W", price=90.0, wattage=750)],
        "storage": [Part(id="storage-a", category="storage", name="SSD A", price=50.0)],
        "cooler": [Part(id="cooler-a", category="cooler", name="Cooler A", price=30.0)],
    })
    picks = {
        "cpu": catalog.find("cpu", "cpu-a"),
        "motherboard": catalog.find("motherboard", "mobo-lga1700"),
        "ram": catalog.find("ram", "ram-ddr4"),
        "gpu": catalog.find("gpu", "gpu-a"),
        "case": catalog.find("case", "case-big"),
        "psu": catalog.find("psu", "psu-750"),
        "storage": catalog.find("storage", "storage-a"),
        "cooler": catalog.find("cooler", "cooler-a"),
    }
    with pytest.raises(ValueError, match="motherboard"):
        validate_and_fix(picks, catalog)

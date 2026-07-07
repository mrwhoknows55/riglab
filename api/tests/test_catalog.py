"""Tests for app.services.catalog."""

from app.services.catalog import CATEGORIES, load_catalog


def test_load_catalog_populates_every_category():
    catalog = load_catalog()
    for category in CATEGORIES:
        parts = catalog.category(category)
        assert len(parts) > 0
        assert all(part.category == category for part in parts)


def test_catalog_find_returns_matching_part():
    catalog = load_catalog()
    first_cpu = catalog.category("cpu")[0]
    found = catalog.find("cpu", first_cpu.id)
    assert found is not None
    assert found.id == first_cpu.id


def test_catalog_find_returns_none_for_unknown_id():
    catalog = load_catalog()
    assert catalog.find("cpu", "does-not-exist") is None


def test_cpu_entries_have_socket_and_tdp():
    catalog = load_catalog()
    for cpu in catalog.category("cpu"):
        assert cpu.socket is not None
        assert cpu.tdp is not None


def test_storage_entries_have_no_compatibility_fields():
    catalog = load_catalog()
    for storage in catalog.category("storage"):
        assert storage.socket is None
        assert storage.wattage is None

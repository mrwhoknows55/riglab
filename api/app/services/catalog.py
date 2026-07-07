"""Loads the hand-curated seed parts catalog from app/data/parts.json."""

from __future__ import annotations

import json
from pathlib import Path

from pydantic import BaseModel

CATALOG_PATH = Path(__file__).resolve().parent.parent / "data" / "parts.json"

CATEGORIES: list[str] = [
    "cpu", "motherboard", "ram", "gpu", "case", "psu", "storage", "cooler",
]


class Part(BaseModel):
    id: str
    category: str
    name: str
    price: float
    socket: str | None = None
    tdp: int | None = None
    ram_type: str | None = None
    length_mm: int | None = None
    max_gpu_length_mm: int | None = None
    wattage: int | None = None
    capacity_gb: int | None = None
    interface: str | None = None
    cooler_type: str | None = None
    cooler_size_mm: int | None = None


class Catalog:
    """In-memory seed catalog, grouped by category."""

    def __init__(self, parts_by_category: dict[str, list[Part]]) -> None:
        self._parts_by_category = parts_by_category

    def category(self, name: str) -> list[Part]:
        return self._parts_by_category.get(name, [])

    def find(self, category: str, part_id: str) -> Part | None:
        for part in self.category(category):
            if part.id == part_id:
                return part
        return None


def load_catalog(path: Path = CATALOG_PATH) -> Catalog:
    """Parse parts.json into a Catalog, injecting each entry's category."""
    raw: dict[str, list[dict]] = json.loads(path.read_text(encoding="utf-8"))
    parts_by_category = {
        category: [Part(category=category, **entry) for entry in entries]
        for category, entries in raw.items()
    }
    return Catalog(parts_by_category)

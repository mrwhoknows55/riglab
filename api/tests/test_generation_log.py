"""Tests for app.services.generation_log."""

import csv
import json
from pathlib import Path

from app.services.catalog import Part
from app.services.compatibility import Swap
from app.services.generation_log import FIELDS, log_generation


def _picks() -> dict[str, Part]:
    return {"cpu": Part(id="cpu-a", category="cpu", name="CPU A", price=200.0, socket="AM5", tdp=105)}


def test_log_generation_writes_header_and_row(tmp_path: Path):
    log_path = tmp_path / "generations.csv"
    log_generation("quiet build", "$1500", _picks(), [], path=log_path)

    with log_path.open(newline="", encoding="utf-8") as f:
        rows = list(csv.reader(f))

    assert rows[0] == FIELDS
    assert rows[1][1] == "quiet build"
    assert rows[1][2] == "$1500"
    assert json.loads(rows[1][3]) == {"cpu": "cpu-a"}


def test_log_generation_appends_without_duplicate_header(tmp_path: Path):
    log_path = tmp_path / "generations.csv"
    log_generation("first", None, _picks(), [], path=log_path)
    log_generation("second", None, _picks(), [Swap("psu", "upgraded")], path=log_path)

    with log_path.open(newline="", encoding="utf-8") as f:
        rows = list(csv.reader(f))

    assert rows[0] == FIELDS
    assert len(rows) == 3
    assert json.loads(rows[2][4]) == [{"category": "psu", "reason": "upgraded"}]

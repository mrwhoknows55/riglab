"""Appends a row per /generate call to a CSV log for later manual review.
Not user-facing; no schema guarantees beyond this MVP — a real DB/interface
replaces this later."""

from __future__ import annotations

import csv
import json
import logging
from datetime import UTC, datetime
from pathlib import Path

from app.services.catalog import Part
from app.services.compatibility import Swap

logger = logging.getLogger(__name__)

LOG_PATH = Path(__file__).resolve().parent.parent.parent / "data" / "generations.csv"

FIELDS = ["timestamp", "prompt", "budget", "picks", "swaps"]


def log_generation(
    prompt: str,
    budget: str | None,
    picks: dict[str, Part],
    swaps: list[Swap],
    path: Path = LOG_PATH,
) -> None:
    """Append one row describing a completed generation.

    Best-effort: this is a non-essential side-effect, so any I/O failure
    (e.g. a read-only or non-writable log dir) is swallowed with a warning
    rather than propagated — a logging problem must never fail a generation
    the caller already paid for.
    """
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        is_new = not path.exists()
        with path.open("a", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            if is_new:
                writer.writerow(FIELDS)
            writer.writerow([
                datetime.now(UTC).isoformat(),
                prompt,
                budget or "",
                json.dumps({category: part.id for category, part in picks.items()}),
                json.dumps([{"category": s.category, "reason": s.reason} for s in swaps]),
            ])
    except OSError as exc:
        logger.warning("Could not write generation log to %s: %s", path, exc)

"""POST /generate: turns a freeform prompt into a compatible parts list."""

from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from app.core.auth import ApiKey
from app.core.config import Settings, get_settings
from app.core.ratelimit import enforce_rate_limit
from app.services.catalog import Part, load_catalog
from app.services.compatibility import validate_and_fix
from app.services.generation_log import log_generation
from app.services.llm import LLMError, pick_parts

router = APIRouter(tags=["generate"])

_catalog = load_catalog()

_SPEC_FIELDS: dict[str, list[str]] = {
    "cpu": ["socket", "tdp"],
    "motherboard": ["socket", "ram_type"],
    "ram": ["ram_type"],
    "gpu": ["tdp", "length_mm"],
    "case": ["max_gpu_length_mm"],
    "psu": ["wattage"],
    "storage": ["capacity_gb", "interface"],
    "cooler": ["cooler_type", "cooler_size_mm"],
}


class GenerateRequest(BaseModel):
    prompt: str
    budget: str | None = None


class PartOut(BaseModel):
    category: str
    name: str
    price: float
    specs: dict[str, Any]


class SwapOut(BaseModel):
    category: str
    reason: str


class GenerateResponse(BaseModel):
    summary: str
    total_price: float
    parts: list[PartOut]
    swaps: list[SwapOut]


def _specs(part: Part) -> dict[str, Any]:
    return {field: getattr(part, field) for field in _SPEC_FIELDS[part.category]}


@router.post("/generate", response_model=GenerateResponse)
async def generate(
    req: GenerateRequest,
    settings: Settings = Depends(get_settings),
    _api_key: ApiKey | None = Depends(enforce_rate_limit),
) -> GenerateResponse:
    try:
        picked = await pick_parts(req.prompt, req.budget, _catalog, settings)
        summary = picked["summary"]
        picks: dict[str, Part] = {}
        for category, part_id in picked.items():
            if category == "summary":
                continue
            part = _catalog.find(category, part_id)
            if part is None:
                raise LLMError(f"Unknown part id {part_id!r} for category {category}")
            picks[category] = part
        final_picks, swaps = validate_and_fix(picks, _catalog)
    except LLMError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc

    total_price = round(sum(part.price for part in final_picks.values()), 2)
    log_generation(req.prompt, req.budget, final_picks, swaps)

    return GenerateResponse(
        summary=summary,
        total_price=total_price,
        parts=[
            PartOut(category=category, name=part.name, price=part.price, specs=_specs(part))
            for category, part in final_picks.items()
        ],
        swaps=[SwapOut(category=s.category, reason=s.reason) for s in swaps],
    )

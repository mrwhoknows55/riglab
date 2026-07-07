"""OpenRouter integration: turns a user prompt into one catalog part id per
category plus a short natural-language summary, via forced JSON-schema
output. Raises LLMError on any failure — the route turns that into a 502."""

from __future__ import annotations

import json
from typing import Any

import httpx

from app.core.config import Settings
from app.services.catalog import CATEGORIES, Catalog

OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"
REQUEST_TIMEOUT = 30.0


class LLMError(Exception):
    """Raised when OpenRouter errors, times out, or returns unusable output."""


def _catalog_context(catalog: Catalog) -> str:
    lines: list[str] = []
    for category in CATEGORIES:
        lines.append(f"## {category}")
        for part in catalog.category(category):
            specs = {
                key: value
                for key, value in part.model_dump().items()
                if key not in ("id", "category", "name", "price") and value is not None
            }
            lines.append(f"- id={part.id} name={part.name!r} price={part.price} specs={specs}")
    return "\n".join(lines)


def _response_schema(catalog: Catalog) -> dict[str, Any]:
    properties: dict[str, Any] = {
        "summary": {
            "type": "string",
            "description": "One or two sentence summary of the build for the user.",
        }
    }
    for category in CATEGORIES:
        properties[category] = {
            "type": "string",
            "enum": [part.id for part in catalog.category(category)],
        }
    return {
        "type": "object",
        "properties": properties,
        "required": ["summary", *CATEGORIES],
        "additionalProperties": False,
    }


async def pick_parts(prompt: str, budget: str | None, catalog: Catalog, settings: Settings) -> dict[str, str]:
    """Return {"summary": str, **{category: part_id}} chosen for the request."""
    payload = {
        "model": settings.openrouter_model,
        "messages": [
            {
                "role": "system",
                "content": (
                    "You build compatible PC parts lists from a hand-curated catalog. "
                    "Pick exactly one part id per category from the catalog below, "
                    "favoring picks that fit the user's budget and goals.\n\n"
                    + _catalog_context(catalog)
                ),
            },
            {
                "role": "user",
                "content": f"Request: {prompt}\nBudget: {budget or 'not specified'}",
            },
        ],
        "response_format": {
            "type": "json_schema",
            "json_schema": {
                "name": "parts_pick",
                "strict": True,
                "schema": _response_schema(catalog),
            },
        },
    }

    try:
        async with httpx.AsyncClient(timeout=REQUEST_TIMEOUT) as client:
            response = await client.post(
                OPENROUTER_URL,
                headers={"Authorization": f"Bearer {settings.openrouter_api_key}"},
                json=payload,
            )
            response.raise_for_status()
    except httpx.HTTPError as exc:
        raise LLMError(f"OpenRouter request failed: {exc}") from exc

    body = response.json()
    try:
        content = body["choices"][0]["message"]["content"]
        picks: dict[str, Any] = json.loads(content)
    except (KeyError, IndexError, TypeError, json.JSONDecodeError) as exc:
        raise LLMError(f"Unparseable OpenRouter response: {exc}") from exc

    missing = [key for key in ("summary", *CATEGORIES) if key not in picks]
    if missing:
        raise LLMError(f"OpenRouter response missing keys: {missing}")

    return picks

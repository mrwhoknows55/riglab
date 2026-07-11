"""API-key authentication for protected routes.

Clients authenticate by sending a valid key in the ``x-api-key`` header. Keys
and their master flag come from ``Settings`` (see ``core/config.py``). When no
keys are configured the dependency lets every request through, which keeps
local dev and the test suite zero-config.

Note the honest limits of this scheme: the frontend is a static SPA, so the
key it ships with is visible to anyone who inspects the bundle. The key raises
the bar against casual/bot traffic and lets us rate-limit and cost-control —
it is not a secret capable of truly stopping a determined `curl` user.
"""

from __future__ import annotations

from dataclasses import dataclass

from fastapi import Depends, Header, HTTPException, status

from app.core.config import Settings, get_settings


@dataclass(frozen=True)
class ApiKey:
    """A validated API key and whether it bypasses rate limits."""

    value: str
    is_master: bool


async def require_api_key(
    x_api_key: str | None = Header(default=None),
    settings: Settings = Depends(get_settings),
) -> ApiKey | None:
    """Validate the ``x-api-key`` header.

    Returns the matched :class:`ApiKey`, or ``None`` when auth is disabled
    (no keys configured). Raises ``401`` when a key is required but missing or
    unrecognized.
    """
    registry = settings.key_registry()
    if not registry:
        return None

    if x_api_key is None or x_api_key not in registry:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing or invalid API key.",
            headers={"WWW-Authenticate": "x-api-key"},
        )

    return ApiKey(value=x_api_key, is_master=registry[x_api_key])

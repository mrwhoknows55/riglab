"""In-memory rate limiting for expensive routes.

A small sliding-window log limiter — no external dependency, no Redis. It is
per-process, so with multiple workers each worker enforces its own window;
that is fine for this single-container deployment. Swap in a shared store here
if the API ever scales horizontally.
"""

from __future__ import annotations

import math
import time
from collections import defaultdict
from threading import Lock

from fastapi import Depends, HTTPException, Request, status

from app.core.auth import ApiKey, require_api_key
from app.core.config import get_settings


class RateLimiter:
    """Sliding-window limiter: at most ``limit`` hits per ``window`` seconds."""

    def __init__(self, limit: int, window_seconds: float) -> None:
        self.limit = limit
        self.window = window_seconds
        self._hits: dict[str, list[float]] = defaultdict(list)
        self._lock = Lock()

    def check(self, key: str) -> tuple[bool, float]:
        """Record a hit for ``key``. Return ``(allowed, retry_after_seconds)``.

        When blocked, no hit is recorded and ``retry_after`` is how long until
        the oldest hit in the window expires.
        """
        now = time.monotonic()
        cutoff = now - self.window
        with self._lock:
            recent = [t for t in self._hits[key] if t > cutoff]
            if len(recent) >= self.limit:
                self._hits[key] = recent
                return False, max(self.window - (now - recent[0]), 0.0)
            recent.append(now)
            self._hits[key] = recent
            return True, 0.0

    def reset(self) -> None:
        """Clear all recorded hits (used by tests)."""
        with self._lock:
            self._hits.clear()


_settings = get_settings()

# Limiter guarding POST /generate.
generate_limiter = RateLimiter(
    _settings.rate_limit_requests, _settings.rate_limit_window_seconds
)


async def enforce_rate_limit(
    request: Request,
    api_key: ApiKey | None = Depends(require_api_key),
) -> ApiKey | None:
    """Rate-limit by (api key + client IP). Master keys and open mode bypass.

    ``api_key`` is ``None`` only when auth is disabled (no keys configured),
    in which case there is nothing to key a limit on, so requests pass through.
    """
    if api_key is None or api_key.is_master:
        return api_key

    client_ip = request.client.host if request.client else "unknown"
    allowed, retry_after = generate_limiter.check(f"{api_key.value}:{client_ip}")
    if not allowed:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Rate limit exceeded. Try again shortly.",
            headers={"Retry-After": str(math.ceil(retry_after))},
        )

    return api_key

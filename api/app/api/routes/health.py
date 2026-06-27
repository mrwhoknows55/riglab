"""Health endpoints: liveness and readiness."""

from collections.abc import Awaitable, Callable

from fastapi import APIRouter, Response, status

from app.core.config import Settings, get_settings

router = APIRouter(tags=["health"])

# Readiness checks: name -> async callable returning True when healthy.
# Register dependency probes (db, cache, ...) here as the app grows.
ReadinessCheck = Callable[[], Awaitable[bool]]
_READINESS_CHECKS: dict[str, ReadinessCheck] = {}


def register_readiness_check(name: str, check: ReadinessCheck) -> None:
    """Add a named readiness probe."""
    _READINESS_CHECKS[name] = check


@router.get("/health")
async def health() -> dict:
    """Liveness: the process is up. Includes build metadata."""
    settings = get_settings()
    return {
        "status": "ok",
        "name": settings.app_name,
        "version": settings.version,
        "environment": settings.environment,
    }


@router.get("/health/ready")
async def ready(response: Response) -> dict:
    """Readiness: 200 only when every registered dependency check passes."""
    checks: dict[str, bool] = {}
    for name, check in _READINESS_CHECKS.items():
        try:
            checks[name] = await check()
        except Exception:
            checks[name] = False

    all_ok = all(checks.values())
    if not all_ok:
        response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE

    return {"status": "ready" if all_ok else "not_ready", "checks": checks}

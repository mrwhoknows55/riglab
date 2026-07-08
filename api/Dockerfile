# syntax=docker/dockerfile:1

# ---- builder: resolve and install dependencies into a venv ----
FROM python:3.14-alpine AS builder

# Install uv (the package manager).
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

ENV UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    UV_PYTHON_DOWNLOADS=0

WORKDIR /app

# Install dependencies first, in their own layer — cached unless the
# lockfiles change, so source edits don't trigger a full reinstall.
RUN --mount=type=cache,target=/root/.cache/uv \
    --mount=type=bind,source=uv.lock,target=uv.lock \
    --mount=type=bind,source=pyproject.toml,target=pyproject.toml \
    uv sync --frozen --no-install-project --no-dev

# Install the project itself.
COPY . /app
RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --frozen --no-dev

# ---- runtime: minimal image with just the app and its venv ----
FROM python:3.14-alpine AS runtime

# Run as an unprivileged user.
RUN addgroup -S app && adduser -S app -G app

WORKDIR /app
COPY --from=builder --chown=app:app /app /app

# The app appends generation logs to /app/data at runtime. Create it now,
# owned by the unprivileged user — mkdir at runtime would fail since `app`
# can't write to /app itself. Declared as a VOLUME so the CSV survives
# container recreation when a named volume is mounted (see README); without
# a mount it's ephemeral, which is fine — logging is best-effort.
RUN mkdir -p /app/data && chown app:app /app/data
VOLUME ["/app/data"]

# Put the venv on PATH so `fastapi` resolves without the .venv prefix.
# PYTHONUNBUFFERED so log lines stream immediately instead of being
# buffered until the process exits — buffered logs vanish on a crash.
ENV PATH="/app/.venv/bin:$PATH" \
    PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    WEB_CONCURRENCY=2

USER app
EXPOSE 8080

HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 \
    CMD python -c "import urllib.request,sys; sys.exit(0 if urllib.request.urlopen('http://127.0.0.1:8080/health').status == 200 else 1)"

# `fastapi run` is FastAPI's own production entrypoint (no reload, no
# dev-only tooling) — it just wraps uvicorn. --workers scales across
# cores; shell form so $WEB_CONCURRENCY is overridable at `docker run`.
CMD fastapi run main.py --port 8080 --host 0.0.0.0 --workers "$WEB_CONCURRENCY"

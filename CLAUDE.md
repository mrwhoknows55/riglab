# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Overview

riglab is a two-service monorepo: an AI-built PC parts-list generator.

- `api/` — FastAPI backend (Python ≥ 3.14, managed with [uv](https://docs.astral.sh/uv/))
- `app/` — Preact + TypeScript frontend, bundled and served by Bun's native fullstack dev server (no Vite/Webpack/CRA)

The two are decoupled and communicate over HTTP. The frontend hits the backend at `http://localhost:8000`.

## Commands

### Backend (`api/`)

```bash
uv sync                       # install dependencies
uv run fastapi dev main.py    # dev server with autoreload on http://127.0.0.1:8000
uv run fastapi run main.py    # production-style run
```

Interactive docs at `/docs` (Swagger) and `/redoc`. Docker build serves on port 8080 (`docker build -t riglab-api . && docker run -p 8080:8080 riglab-api`).

### Frontend (`app/`)

```bash
bun install
bun dev                       # dev server with HMR on http://localhost:3000
bun run build                 # minified static bundle → dist/
```

No test runner or linter is configured in either service yet.

## Architecture

### Backend

App-factory pattern. `api/main.py` exposes a module-level `app = create_app()`; `create_app()` wires CORS and includes the aggregated router. Routes are organized as:

- `app/core/config.py` — `Settings` via pydantic-settings, overridable with `RIGLAB_`-prefixed env vars (or a `.env`); access through the cached `get_settings()`.
- `app/api/router.py` — single `api_router` that includes each route module's `router`.
- `app/api/routes/` — one module per concern, each exposing an `APIRouter` named `router`.

To **add a route**: create a module under `app/api/routes/` exposing `router`, then include it in `app/api/router.py`.

Readiness probes use a registry: `register_readiness_check(name, async_fn)` in `app/api/routes/health.py` adds a dependency check that `/health/ready` runs, returning `503` if any fail.

### Frontend

`index.html` is the bundler entry — Bun reads its `<script>`/`<link>` tags, transpiles the TS/JSX, downlevels CSS, and serves the result with no separate dev build step. `src/main.tsx` mounts `<App/>` into `#app`. Components live in `src/components/`. TS is configured for Preact JSX (`jsx: react-jsx`, `jsxImportSource: preact`).

`src/api.ts` owns all backend communication. Note the deliberate MVP behavior: `generateBuild()` always resolves to a client-side "coming soon" `BuildResult` — if the `/generate` endpoint is missing, errors, or the backend is offline, it falls back to a local result rather than throwing. Keep that graceful-degradation contract when extending it.

`API_BASE` in `src/api.ts` reads `process.env.PUBLIC_API_BASE_URL`, falling back to `http://localhost:8000`. It's only ever inlined by `bun run build`, which runs `bun --env-file=.env.production build ... --env 'PUBLIC_*'` — the `bun dev` HTML-entry server can't inline env vars at all, so dev always uses the localhost fallback. `.env.local` and `.env.production` are committed (public URLs only, no secrets). See `app/README.md` for the full local/prod env setup and how to publish `dist/`.

## Gotchas

- The frontend dev server is fixed at port **3000** and ignores `--port` when given an HTML entry directly. To pin a port or proxy `/api`, replace the `dev` script with a `Bun.serve({ routes, port })` script.
- Bun's HTML-entry dev server (`bun ./index.html`) cannot inline env vars into the client bundle — only `bun build` (used by `bun run build`) supports `--env`. Don't expect `PUBLIC_API_BASE_URL` (or any other env var) to reach `src/` code under `bun dev`.
- Cross-origin frontend→backend calls rely on CORS being enabled on the FastAPI side (`RIGLAB_CORS_ORIGINS`, default `["*"]`).
- Backend requires Python ≥ **3.14**.

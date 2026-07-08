# riglab

Describe your dream rig — riglab's AI builds a compatible, bottleneck-free PC
parts list.

A two-service monorepo:

| Service  | Stack                                                                                                    | Dir             |
| -------- | -------------------------------------------------------------------------------------------------------- | --------------- |
| Backend  | [FastAPI](https://fastapi.tiangolo.com/) on Python ≥ 3.14, managed with [uv](https://docs.astral.sh/uv/) | [`api/`](./api) |
| Frontend | [Preact](https://preactjs.com/) + TypeScript, bundled & served by [Bun](https://bun.com)                 | [`app/`](./app) |

## Quick start

Run each service in its own terminal.

**Backend** — http://127.0.0.1:8000 ([docs](http://127.0.0.1:8000/docs))

```bash
cd api
uv sync
uv run fastapi dev main.py
```

**Frontend** — http://localhost:3000

```bash
cd app
bun install
bun dev
```

The frontend calls the backend at `http://localhost:8000`. See
[`api/README.md`](./api/README.md) and [`app/README.md`](./app/README.md) for
per-service details.

## Deploying to production

- **Backend** — build and run the Docker image (see
  [`api/README.md`](./api/README.md#docker)):
  ```bash
  cd api
  docker build -t riglab-api .
  docker run -p 8080:8080 -v riglab-data:/app/data riglab-api
  ```
  Set `RIGLAB_CORS_ORIGINS` to the frontend's production origin.
- **Frontend** — point it at the deployed backend by editing
  `app/.env.production`'s `PUBLIC_API_BASE_URL`, then build a static bundle
  (see [`app/README.md`](./app/README.md#production-build)):
  ```bash
  cd app
  bun run build
  ```
  Publish the resulting `dist/` to any static host (Nginx, Caddy, S3+CDN,
  Vercel/Netlify static hosting, etc.) — it's a plain static site, no
  server-side rendering involved.

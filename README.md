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

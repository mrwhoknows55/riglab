# riglab-api

The API server for riglab. A minimal [FastAPI](https://fastapi.tiangolo.com/) app
managed with [uv](https://docs.astral.sh/uv/).

## Requirements

- Python >= 3.14
- [uv](https://docs.astral.sh/uv/)

## Getting started

```bash
uv sync          # install dependencies
uv run fastapi dev main.py   # run with autoreload on http://127.0.0.1:8000
```

Interactive API docs are served at `/docs` (Swagger) and `/redoc`.

## Endpoints

| Method | Path             | Description                                                       |
| ------ | ---------------- | ---------------------------------------------------------------- |
| GET    | `/health`        | Liveness + build metadata (`status`, `name`, `version`, `env`).  |
| GET    | `/health/ready`  | Readiness — `200` when all dependency checks pass, else `503`.   |

```bash
curl http://127.0.0.1:8000/health
# {"status":"ok","name":"riglab-api","version":"0.1.0","environment":"dev"}
```

## Configuration

Settings are loaded from the environment (or a `.env` file) with the `RIGLAB_`
prefix — see `app/core/config.py`.

| Env var               | Default       | Description                          |
| --------------------- | ------------- | ------------------------------------ |
| `RIGLAB_APP_NAME`     | `riglab-api`  | Service name shown in metadata.      |
| `RIGLAB_VERSION`      | `0.1.0`       | Reported version.                    |
| `RIGLAB_ENVIRONMENT`  | `dev`         | Deployment environment.              |
| `RIGLAB_CORS_ORIGINS` | `["*"]`       | Allowed CORS origins (JSON list).    |

## Project structure

```
api/
  main.py                  # create_app() factory; exposes `app`
  app/
    core/config.py         # Settings (pydantic-settings)
    api/
      router.py            # aggregates routers
      routes/health.py     # /health, /health/ready
```

### Adding a route

Create a module under `app/api/routes/`, expose an `APIRouter` named `router`,
then include it in `app/api/router.py`.

### Adding a readiness check

Register an async probe so `/health/ready` reports it:

```python
from app.api.routes.health import register_readiness_check

register_readiness_check("db", check_database)
```

## Docker

```bash
docker build -t riglab-api .
docker run -p 8080:8080 riglab-api   # serves on http://127.0.0.1:8080

# Persist generation logs across container recreation with a named volume:
docker run -p 8080:8080 -v riglab-data:/app/data riglab-api
```

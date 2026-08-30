# FastAPI SQL Boilerplate

Production-oriented FastAPI skeleton with async MySQL, Alembic, dependency-injector, JWT auth, and a consistent JSON envelope.

## Stack

- Python 3.12+, Poetry, FastAPI, Pydantic v2
- SQLAlchemy 2.0 (async + `asyncmy`)
- Alembic (sync `pymysql` migrations)
- dependency-injector (containers / providers)
- JWT access + refresh tokens, bcrypt via `pwdlib`
- Ruff, pre-commit, pytest, coverage
- Docker, docker-compose, GitHub Actions CI

## Response envelope

Every success and error response uses the same shape:

```json
{
  "status": true,
  "message": "User created",
  "data": {}
}
```

## Project layout

```
src/app/
  main.py                 # app factory, lifespan, middleware
  containers.py           # DI container
  api/v1/                 # versioned routers
  core/                   # config, security, exceptions, logging
  db/                     # engine, session, Base, mixins
  middlewares/            # request ID, access log
  models/
  repositories/
  services/
  schemas/
alembic/                  # migrations
scripts/                  # dev, migrate, test, lint
tests/                    # pytest + coverage
```

## Prerequisites

- Python 3.12+
- [Poetry](https://python-poetry.org/docs/#installation)
- MySQL 8 (local or Docker)
- Docker (optional, for compose)

## Quick start

```bash
cp .env.example .env
poetry install
pre-commit install
```

Start MySQL and the API with Compose:

```bash
docker compose up --build
```

Or run MySQL yourself and start the app locally:

```bash
./scripts/migrate.sh
./scripts/dev.sh
```

OpenAPI docs: [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)

## Environment

Copy [`.env.example`](.env.example) to `.env`. Important variables:

| Variable | Purpose |
| --- | --- |
| `DATABASE_URL` | Async SQLAlchemy URL (`mysql+asyncmy://...`) |
| `JWT_SECRET_KEY` | HMAC secret for access and refresh tokens |
| `CORS_ORIGINS` | Comma-separated origins |
| `LOG_JSON` | `true` for structured JSON logs |

Alembic reads the same settings and converts `mysql+asyncmy://` to `mysql+pymysql://`.

## API

Unversioned probes:

- `GET /health` — process liveness
- `GET /ready` — `SELECT 1` against MySQL

Versioned API (`/api/v1`):

| Method | Path | Auth |
| --- | --- | --- |
| POST | `/auth/register` | no |
| POST | `/auth/login` | no |
| POST | `/auth/refresh` | no |
| GET | `/users/me` | yes |
| GET | `/users` | yes |
| GET | `/users/{id}` | yes |
| PATCH | `/users/{id}` | self or superuser |
| DELETE | `/users/{id}` | self or superuser |

The first registered user is a superuser.

## Scripts

```bash
./scripts/dev.sh              # uvicorn --reload
./scripts/migrate.sh          # alembic upgrade head
./scripts/makemigration.sh "add column"
./scripts/lint.sh             # ruff check + format
./scripts/test.sh             # pytest + coverage (fail under 80%)
```

## Tests

Tests expect a reachable MySQL. CI starts a MySQL service. Locally you can point at Compose:

```bash
export DATABASE_URL=mysql+asyncmy://app:app@127.0.0.1:3306/app
./scripts/test.sh
```

## Add a new resource

1. Model in `src/app/models/` and export it from `models/__init__.py`
2. `./scripts/makemigration.sh "add widgets"` then `./scripts/migrate.sh`
3. Repository, service, schemas
4. Register providers in `containers.py`
5. Router under `src/app/api/v1/endpoints/` and include it in `api/v1/router.py`

## Docker

```bash
cp .env.example .env
docker compose up --build
```

The app image is multi-stage, runs as a non-root user, applies migrations on startup, then serves uvicorn.

## License

Use and adapt as a starting point for your own services.

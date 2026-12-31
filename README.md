# SaaS Backend Platform

Multi-tenant SaaS project-management backend built with FastAPI, PostgreSQL, Redis, and Celery.

## Problem Statement

Small teams need a backend that isolates data per organization (tenant) while sharing a single deployment. This project provides that foundation: organization and membership management, project CRUD scoped to an organization, JWT authentication, and background task processing.

## Motivation

The goal is a clean, extensible FastAPI scaffold for a multi-tenant SaaS: clear module boundaries (core, db, models, services, api, tasks), environment-driven configuration, and a Docker-based deployment path, without coupling to a frontend.

## Features

- FastAPI application with auto-generated OpenAPI docs at `/docs`
- Health check endpoint (`GET /health`)
- JWT-based authentication helpers (access + refresh tokens, password hashing via bcrypt)
- Organization and membership service with role-based permission checks
- Project CRUD endpoints (create, list, get, update, delete), scoped by `organization_id`
- Task model with status and priority enums
- Redis client with JSON caching helpers
- Celery app with mock email, reminder, and data-export tasks
- CORS/rate-limiting middleware scaffold (slowapi)
- Docker image based on `python:3.11-slim`

## Technology Stack

- Python 3.11
- FastAPI, Uvicorn
- SQLAlchemy 2.x, PostgreSQL (psycopg2)
- Pydantic / pydantic-settings
- python-jose (JWT), passlib (bcrypt)
- Redis, Celery
- pytest, httpx
- Docker

## Architecture Overview

The app is a single FastAPI process. Configuration is loaded from environment variables via pydantic-settings. SQLAlchemy sessions are provided per request through `get_db`. Redis and Celery are configured from the same settings. Business logic lives in `app/services`; route handlers live in `app/api/v1`.

```mermaid
flowchart LR
    Client --> API[FastAPI app]
    API --> DB[(PostgreSQL)]
    API --> Redis[(Redis)]
    API --> Celery[Celery worker]
    Celery --> Redis
```

## Project Folder Structure

```
saas-backend-platform/
├── app/
│   ├── api/v1/          # API route handlers (projects)
│   ├── core/            # Configuration, security, redis, middleware
│   ├── db/              # Database session, declarative base
│   ├── models/          # SQLAlchemy ORM models (Project, Task)
│   ├── schemas/         # Pydantic request/response schemas (currently empty)
│   ├── services/        # Business logic (auth, org)
│   └── tasks/           # Celery app and tasks
├── tests/
├── .env.example
├── Dockerfile
├── requirements.txt
└── README.md
```

## Prerequisites

- Python 3.11+
- PostgreSQL 15 (for full DB-backed features)
- Redis 7 (for caching and Celery)
- Docker (optional)

## Installation

```bash
git clone <repo-url>
cd saas-backend-platform
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

## Environment Configuration

Copy `.env.example` to `.env` and adjust. Variables read by `app/core/config.py`:

| Variable | Default | Description |
|---|---|---|
| `APP_NAME` | `SaaS Backend Platform` | Application name |
| `APP_VERSION` | `0.1.0` | Version string |
| `DEBUG` | `false` | Debug flag |
| `DATABASE_URL` | `postgresql+psycopg2://saas:saaspassword@localhost:5432/saas_db` | SQLAlchemy DB URL |
| `REDIS_URL` | `redis://localhost:6379/0` | Redis URL |
| `SECRET_KEY` | `change-me-in-production` | JWT signing key |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | `30` | Access token lifetime |
| `REFRESH_TOKEN_EXPIRE_DAYS` | `7` | Refresh token lifetime |
| `ALGORITHM` | `HS256` | JWT algorithm |
| `ALLOWED_ORIGINS` | `["http://localhost:3000","http://localhost:8000"]` | CORS origins |
| `CELERY_BROKER_URL` | `redis://localhost:6379/1` | Celery broker |
| `CELERY_RESULT_BACKEND` | `redis://localhost:6379/2` | Celery result backend |

## Database Setup

Create the database and user:

```sql
CREATE USER saas WITH PASSWORD 'saaspassword';
CREATE DATABASE saas_db OWNER saas;
```

Tables are created via SQLAlchemy models; no Alembic migrations are wired up yet (see Known Limitations).

## Running the Application

```bash
uvicorn app.main:app --reload
```

Open http://127.0.0.1:8000/docs. Health check: `GET /health` → `{"status": "healthy", "version": "0.1.0"}`.

## API Documentation

Currently the only mounted route is the health check. The project CRUD router (`app/api/v1/projects.py`) is implemented but not yet registered in `app.main`. It exposes:

- `POST /projects/` — create a project (body: `organization_id`, `name`, `description`, `status`, `visibility`, `created_by`)
- `GET /projects/?org_id=` — list projects, optionally filtered by org
- `GET /projects/{project_id}` — get one project (404 if missing)
- `PATCH /projects/{project_id}` — partial update
- `DELETE /projects/{project_id}` — delete (204)

To enable, register the router in `app/main.py`:

```python
from app.api.v1 import projects

app.include_router(projects.router)
```

## Example Requests and Responses

Health check:

```bash
curl http://127.0.0.1:8000/health
```

```json
{"status": "healthy", "version": "0.1.0"}
```

## Testing Instructions

```bash
pytest -q
```

The health-check test does not require live Postgres/Redis. Full DB-backed tests are not yet present.

## Docker Instructions

Build and run:

```bash
docker build -t saas-backend-platform .
docker run -p 8000:8000 --env-file .env saas-backend-platform
```

## Deployment Guide

Use the provided Dockerfile. Set all environment variables in your platform (Render, Fly, etc.). Ensure Postgres and Redis are provisioned and reachable. Run a single worker process for in-memory state consistency.

## Screenshots

No screenshots are included in this repository.

## Known Limitations

- The projects router is not registered in `app.main`, so project endpoints are not reachable yet.
- `app/schemas/` is empty, but `app/api/v1/projects.py` imports `app.schemas.project` (will fail if the router is mounted).
- No Alembic migrations; tables must be created manually.
- `app/models/organization.py` and `app/models/user.py` are referenced by services but not present in the repo.
- Redis client is instantiated at import time (requires Redis reachable).
- No authentication endpoints are wired up despite auth service helpers.
- No measured performance benchmarks.

## Future Roadmap

- Wire up routers and schemas
- Add organization/user models and auth endpoints
- Alembic migrations
- Integration tests against Postgres/Redis
- Background task scheduling

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md).

## License

See [LICENSE](LICENSE) (MIT).
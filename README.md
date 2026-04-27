# Nebula-X

> AI-powered infrastructure sandbox platform for lab provisioning, session lifecycles, and AI tutor integrations.

[![Python 3.12+](https://img.shields.io/badge/python-3.12+-blue.svg)](https://www.python.org/downloads/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115+-green.svg)](https://fastapi.tiangolo.com)
[![SQLAlchemy](https://img.shields.io/badge/SQLAlchemy-2.0+-orange.svg)](https://www.sqlalchemy.org)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

---

## Architecture

```mermaid
graph TB
    subgraph Client
        UI[Web UI / CLI]
    end

    subgraph API Layer
        FW[FastAPI + Uvicorn]
        MW[Middleware<br/>CORS · Logging · Error Handling]
    end

    subgraph Business Logic
        OS[OrganizationService]
        US[UserService]
        LS[LabSessionService]
    end

    subgraph Data Layer
        DB[(PostgreSQL 16)]
        RD[(Redis 7)]
        AL[Alembic Migrations]
    end

    UI --> FW
    FW --> MW --> OS & US & LS
    OS & US & LS --> DB
    LS --> RD
    AL --> DB
```

### Tech Stack

| Component | Technology |
|-----------|------------|
| Web Framework | FastAPI 0.115+ |
| ORM | SQLAlchemy 2.0 (async) |
| Database | PostgreSQL 16 |
| Cache / Broker | Redis 7 |
| Migrations | Alembic |
| Validation | Pydantic v2 |
| Logging | structlog (JSON / Console) |
| Task Queue | Celery (Phase 2) |
| Auth | JWT + OIDC (Phase 4) |

---

## Quick Start

### Prerequisites

- Python 3.12+
- Docker & Docker Compose (for infrastructure)
- GNU Make (optional, for convenience commands)

### Option A — Local Development

```bash
# 1. Clone the repository
git clone https://github.com/nebula-x/nebula-x.git
cd nebula-x

# 2. Create virtual environment
python -m venv .venv
.venv\Scripts\activate        # Windows
# source .venv/bin/activate   # macOS / Linux

# 3. Install dependencies
make install
# or: pip install -e ".[dev]"

# 4. Copy environment file
make env
# or: copy .env.example .env

# 5. Start infrastructure (PostgreSQL + Redis)
docker compose -f docker-compose.dev.yml up -d postgres redis

# 6. Run database migrations
make db-upgrade

# 7. Start the dev server
make dev
# → http://localhost:8000/docs  (Swagger UI)
# → http://localhost:8000/health
```

### Option B — Full Docker

```bash
# Start everything (API + PostgreSQL + Redis)
make docker-up
# or: docker compose -f docker-compose.dev.yml up -d --build

# Check service health
make docker-ps

# View logs
make docker-logs

# Stop everything
make docker-down
```

---

## Makefile Commands

| Category | Command | Description |
|----------|---------|-------------|
| **Setup** | `make install` | Install project with dev dependencies |
| | `make install-prod` | Install production dependencies only |
| | `make env` | Copy `.env.example` to `.env` |
| **Dev** | `make dev` | Run dev server with auto-reload |
| | `make shell` | Open IPython shell |
| **Test** | `make test` | Run the test suite |
| | `make test-cov` | Run tests with coverage report |
| | `make test-verbose` | Run tests with verbose output |
| **Quality** | `make lint` | Run ruff linter |
| | `make format` | Auto-format code |
| | `make type-check` | Run mypy type checker |
| | `make check` | Run all quality checks |
| **Database** | `make db-migrate MSG="..."` | Generate a new Alembic migration |
| | `make db-upgrade` | Apply pending migrations |
| | `make db-downgrade` | Rollback the last migration |
| | `make db-reset` | Drop all tables, re-apply migrations |
| **Docker** | `make docker-up` | Start all services |
| | `make docker-down` | Stop all services |
| | `make docker-build` | Rebuild API container |
| | `make docker-logs` | Tail logs |
| | `make docker-shell` | Shell into API container |
| | `make docker-ps` | Show service status |
| **Cleanup** | `make clean` | Remove caches and build artifacts |

---

## API Endpoints

All endpoints are prefixed with `/api/v1`.

### Organizations

| Method | Path | Description | Status |
|--------|------|-------------|--------|
| `POST` | `/organizations/` | Create organization | 201 |
| `GET` | `/organizations/` | List organizations (paginated) | 200 |
| `GET` | `/organizations/{id}` | Get organization by ID | 200 |
| `PATCH` | `/organizations/{id}` | Update organization | 200 |
| `DELETE` | `/organizations/{id}` | Soft delete organization | 204 |

### Users

| Method | Path | Description | Status |
|--------|------|-------------|--------|
| `POST` | `/users/` | Create user | 201 |
| `GET` | `/users/` | List users (paginated, filterable) | 200 |
| `GET` | `/users/{id}` | Get user by ID | 200 |
| `PATCH` | `/users/{id}` | Update user | 200 |
| `DELETE` | `/users/{id}` | Soft delete user | 204 |

### Lab Sessions

| Method | Path | Description | Status |
|--------|------|-------------|--------|
| `POST` | `/lab-sessions/` | Create lab session | 201 |
| `GET` | `/lab-sessions/` | List sessions (paginated, filterable) | 200 |
| `GET` | `/lab-sessions/{id}` | Get session by ID | 200 |
| `PATCH` | `/lab-sessions/{id}` | Update session details | 200 |
| `PATCH` | `/lab-sessions/{id}/status` | Update session status | 200 |
| `DELETE` | `/lab-sessions/{id}` | Soft delete session | 204 |

### Health

| Method | Path | Description | Status |
|--------|------|-------------|--------|
| `GET` | `/health` | Health check | 200 |

---

## Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `APP_NAME` | `nebula-x` | Application display name |
| `APP_VERSION` | `0.1.0` | Semantic version |
| `DEBUG` | `true` | Enable debug mode |
| `LOG_LEVEL` | `DEBUG` | Logging level |
| `DATABASE_URL` | `postgresql+asyncpg://nebula:nebula_secret@localhost:5432/nebula_x` | Async PostgreSQL URL |
| `REDIS_URL` | `redis://localhost:6379/0` | Redis connection URL |
| `CORS_ORIGINS` | `http://localhost:3000,http://localhost:8000` | Allowed CORS origins |
| `CELERY_BROKER_URL` | `redis://localhost:6379/1` | Celery broker URL |
| `CELERY_RESULT_BACKEND` | `redis://localhost:6379/2` | Celery result backend |

---

## Project Structure

```
nebula-x/
├── src/nebula_x/
│   ├── api/
│   │   ├── v1/
│   │   │   ├── organizations.py    # Org CRUD endpoints
│   │   │   ├── users.py            # User CRUD endpoints
│   │   │   └── lab_sessions.py     # Lab session endpoints
│   │   └── router.py               # API router aggregation
│   ├── db/
│   │   └── session.py              # Async engine & session factory
│   ├── models/
│   │   ├── base.py                 # DeclarativeBase + Mixins
│   │   ├── organization.py         # Organization model
│   │   ├── user.py                 # User model + UserRole enum
│   │   └── lab_session.py          # LabSession model + status enum
│   ├── schemas/
│   │   ├── common.py               # Shared schemas (Health, Paginated, Error)
│   │   ├── organization.py         # Org request/response schemas
│   │   ├── user.py                 # User request/response schemas
│   │   └── lab_session.py          # LabSession schemas + status update
│   ├── services/
│   │   ├── organization.py         # Org business logic
│   │   ├── user.py                 # User business logic
│   │   └── lab_session.py          # LabSession logic + state machine
│   ├── config.py                   # Pydantic Settings
│   ├── dependencies.py             # FastAPI dependency injection
│   ├── exceptions.py               # Exception hierarchy + handlers
│   ├── logging.py                  # structlog configuration
│   └── main.py                     # App factory + lifespan
├── tests/
│   ├── api/v1/
│   │   ├── test_organizations.py   # Org API tests
│   │   ├── test_users.py           # User API tests
│   │   └── test_lab_sessions.py    # Lab session API tests
│   └── conftest.py                 # Test fixtures (aiosqlite)
├── alembic/                        # Database migrations
├── Dockerfile                      # Multi-stage build
├── docker-compose.dev.yml          # Dev services (API + PG + Redis)
├── Makefile                        # Project management commands
├── pyproject.toml                  # Project metadata & tool config
└── .env.example                    # Environment variable template
```

---

## Phase Roadmap

| Phase | Focus | Status |
|-------|-------|--------|
| **Phase 1** | Foundation & Core API (CRUD, models, tests, Docker) | ✅ Complete |
| **Phase 2** | Celery Workers & Lab Provisioning | 🔲 Planned |
| **Phase 3** | AI Tutor Integration & LLM Services | 🔲 Planned |
| **Phase 4** | Authentication (JWT + OIDC) & RBAC | 🔲 Planned |
| **Phase 5** | Observability, CI/CD & Production Hardening | 🔲 Planned |

---

## License

This project is licensed under the MIT License.

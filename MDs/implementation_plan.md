# Phase 1: Foundation & Core API (The "Skeleton")

Build the foundational architecture for Nebula-X — an AI-powered infrastructure sandbox platform.

## Tech Stack (Phase 1)

| Component | Technology | Version |
|-----------|-----------|---------|
| Language | Python | 3.12 |
| Framework | FastAPI | latest |
| Validation | Pydantic | v2 |
| ORM | SQLAlchemy | 2.0 (async) |
| Migrations | Alembic | latest |
| Logging | structlog | latest |
| Database | PostgreSQL | 16 |
| Async Driver | asyncpg | latest |
| Testing | pytest-asyncio | latest |

---

## Proposed Project Structure

```
Nebula-X/
├── README.md
├── pyproject.toml                    # PEP 621 project config
├── Makefile                          # Project management commands
├── Dockerfile                        # Multi-stage production build
├── docker-compose.dev.yml            # Local dev stack (API + Postgres + Redis)
├── .dockerignore                     # Docker build exclusions
├── .env.example                      # Environment variable template
├── alembic.ini                       # Alembic config
├── alembic/
│   ├── env.py                        # Async Alembic env
│   ├── script.py.mako                # Migration template
│   └── versions/                     # Auto-generated migrations
├── src/
│   └── nebula_x/
│       ├── __init__.py
│       ├── main.py                   # App factory + lifespan
│       ├── config.py                 # Pydantic Settings (env-based)
│       ├── dependencies.py           # FastAPI dependency injection
│       ├── exceptions.py             # Custom exceptions + global handlers
│       ├── logging.py                # structlog configuration
│       ├── api/
│       │   ├── __init__.py
│       │   ├── router.py             # Root API router aggregator
│       │   └── v1/
│       │       ├── __init__.py
│       │       ├── organizations.py  # Organization CRUD endpoints
│       │       ├── users.py          # User CRUD endpoints
│       │       └── lab_sessions.py   # LabSession CRUD endpoints
│       ├── models/
│       │   ├── __init__.py
│       │   ├── base.py               # Declarative base + mixins (TimestampMixin, UUIDMixin)
│       │   ├── organization.py       # Organization SQLAlchemy model
│       │   ├── user.py               # User SQLAlchemy model
│       │   └── lab_session.py        # LabSession SQLAlchemy model
│       ├── schemas/
│       │   ├── __init__.py
│       │   ├── common.py             # Shared schemas (pagination, health)
│       │   ├── organization.py       # Organization Pydantic v2 schemas
│       │   ├── user.py               # User Pydantic v2 schemas
│       │   └── lab_session.py        # LabSession Pydantic v2 schemas
│       ├── services/
│       │   ├── __init__.py
│       │   ├── organization.py       # Organization business logic
│       │   ├── user.py               # User business logic
│       │   └── lab_session.py        # LabSession business logic
│       └── db/
│           ├── __init__.py
│           └── session.py            # Async engine + session factory
└── tests/
    ├── __init__.py
    ├── conftest.py                   # Shared fixtures (async DB, client)
    └── api/
        ├── __init__.py
        └── v1/
            ├── __init__.py
            ├── test_organizations.py
            ├── test_users.py
            └── test_lab_sessions.py
```

---

## Proposed Changes

### 1. Project Configuration

#### [NEW] [pyproject.toml](file:///Users/ajmalriyazrafeek/Documents/PythonWorkspace/Nebula-X/pyproject.toml)
- PEP 621 metadata with all dependencies
- Dev dependency group: `pytest`, `pytest-asyncio`, `httpx`, `factory-boy`, `aiosqlite`
- Scripts entry: `nebula-x = "nebula_x.main:create_app"`
- Ruff for linting/formatting config

#### [NEW] [.env.example](file:///Users/ajmalriyazrafeek/Documents/PythonWorkspace/Nebula-X/.env.example)
- Template for all required/optional environment variables
- Sensible defaults for local Docker development
- Documented inline with comments

---

### 2. Configuration & Logging

#### [NEW] [config.py](file:///Users/ajmalriyazrafeek/Documents/PythonWorkspace/Nebula-X/src/nebula_x/config.py)
- `pydantic-settings` based `Settings` class
- Env vars: `DATABASE_URL`, `REDIS_URL`, `LOG_LEVEL`, `DEBUG`, `APP_NAME`, `APP_VERSION`
- Validation with sensible defaults for local dev (SQLite fallback for tests)
- `@lru_cache` singleton accessor `get_settings()`

#### [NEW] [logging.py](file:///Users/ajmalriyazrafeek/Documents/PythonWorkspace/Nebula-X/src/nebula_x/logging.py)
- `structlog` configuration with JSON output in production, colored console in dev
- Bound logger factory with request-id correlation
- `setup_logging()` called during app lifespan

---

### 3. Database Layer

#### [NEW] [db/session.py](file:///Users/ajmalriyazrafeek/Documents/PythonWorkspace/Nebula-X/src/nebula_x/db/session.py)
- `create_async_engine()` with connection pool tuning (`pool_size=20`, `max_overflow=10`)
- `async_sessionmaker` with `expire_on_commit=False`
- `get_db_session()` async generator for FastAPI DI

#### [NEW] [models/base.py](file:///Users/ajmalriyazrafeek/Documents/PythonWorkspace/Nebula-X/src/nebula_x/models/base.py)
- `Base = DeclarativeBase` (SQLAlchemy 2.0 style)
- `UUIDMixin`: `id = mapped_column(UUID, primary_key=True, default=uuid4)`
- `TimestampMixin`: `created_at`, `updated_at` with server defaults
- `SoftDeleteMixin`: `deleted_at` nullable timestamp

#### [NEW] [models/organization.py](file:///Users/ajmalriyazrafeek/Documents/PythonWorkspace/Nebula-X/src/nebula_x/models/organization.py)

```python
class Organization(UUIDMixin, TimestampMixin, SoftDeleteMixin, Base):
    __tablename__ = "organizations"

    name: Mapped[str]             # Company/org name
    slug: Mapped[str]             # URL-safe unique slug
    is_active: Mapped[bool]       # Soft enable/disable
    # relationship → users, lab_sessions
```

#### [NEW] [models/user.py](file:///Users/ajmalriyazrafeek/Documents/PythonWorkspace/Nebula-X/src/nebula_x/models/user.py)

```python
class User(UUIDMixin, TimestampMixin, SoftDeleteMixin, Base):
    __tablename__ = "users"

    email: Mapped[str]            # Unique, indexed
    full_name: Mapped[str]
    role: Mapped[UserRole]        # Enum: ADMIN, INSTRUCTOR, LEARNER
    organization_id: Mapped[UUID] # FK → organizations.id
    is_active: Mapped[bool]
    # relationship → organization, lab_sessions
```

#### [NEW] [models/lab_session.py](file:///Users/ajmalriyazrafeek/Documents/PythonWorkspace/Nebula-X/src/nebula_x/models/lab_session.py)

```python
class LabSessionStatus(str, Enum):
    PENDING = "pending"
    PROVISIONING = "provisioning"
    ACTIVE = "active"
    EXPIRED = "expired"
    FAILED = "failed"
    TERMINATED = "terminated"

class LabSession(UUIDMixin, TimestampMixin, SoftDeleteMixin, Base):
    __tablename__ = "lab_sessions"

    title: Mapped[str]
    description: Mapped[str | None]
    status: Mapped[LabSessionStatus]   # Enum column
    lab_type: Mapped[str]              # e.g., "kubernetes", "terraform", "vsphere"
    organization_id: Mapped[UUID]      # FK → organizations.id
    user_id: Mapped[UUID]             # FK → users.id
    started_at: Mapped[datetime | None]
    expires_at: Mapped[datetime | None]
    metadata_: Mapped[dict | None]     # JSONB for flexible config
    idempotency_key: Mapped[str | None] # Unique key for Phase 2
```

---

### 4. Pydantic v2 Schemas

#### [NEW] [schemas/common.py](file:///Users/ajmalriyazrafeek/Documents/PythonWorkspace/Nebula-X/src/nebula_x/schemas/common.py)
- `HealthResponse`: status, version, timestamp
- `PaginatedResponse[T]`: generic paginated wrapper with items, total, page, size
- `ErrorResponse`: detail, error_code, timestamp

#### [NEW] [schemas/organization.py](file:///Users/ajmalriyazrafeek/Documents/PythonWorkspace/Nebula-X/src/nebula_x/schemas/organization.py)
- `OrganizationCreate`, `OrganizationUpdate`, `OrganizationResponse`
- `model_config = ConfigDict(from_attributes=True)` for ORM mode

#### [NEW] [schemas/user.py](file:///Users/ajmalriyazrafeek/Documents/PythonWorkspace/Nebula-X/src/nebula_x/schemas/user.py)
- `UserCreate`, `UserUpdate`, `UserResponse`
- Email validation via `EmailStr`

#### [NEW] [schemas/lab_session.py](file:///Users/ajmalriyazrafeek/Documents/PythonWorkspace/Nebula-X/src/nebula_x/schemas/lab_session.py)
- `LabSessionCreate`, `LabSessionUpdate`, `LabSessionResponse`
- Status transition validation

---

### 5. Service Layer

> [!IMPORTANT]
> The service layer abstracts all DB operations away from the API routes. Routes never directly touch SQLAlchemy sessions — this is critical for testability and clean separation of concerns.

#### [NEW] [services/organization.py](file:///Users/ajmalriyazrafeek/Documents/PythonWorkspace/Nebula-X/src/nebula_x/services/organization.py)
- `OrganizationService` class with async CRUD methods
- Accepts `AsyncSession` via DI
- Structured logging on every operation

#### [NEW] [services/user.py](file:///Users/ajmalriyazrafeek/Documents/PythonWorkspace/Nebula-X/src/nebula_x/services/user.py)
- `UserService` class — same pattern
- Validates organization existence on user creation

#### [NEW] [services/lab_session.py](file:///Users/ajmalriyazrafeek/Documents/PythonWorkspace/Nebula-X/src/nebula_x/services/lab_session.py)
- `LabSessionService` class — same pattern
- Validates user + org existence
- Status transition guard (e.g., can't go from `TERMINATED` → `ACTIVE`)

---

### 6. API Layer

#### [NEW] [main.py](file:///Users/ajmalriyazrafeek/Documents/PythonWorkspace/Nebula-X/src/nebula_x/main.py)
- `create_app()` factory function
- `@asynccontextmanager` lifespan: init DB engine, setup logging, log startup/shutdown
- Global exception handlers: `HTTPException`, `RequestValidationError`, custom `NebulaXError`
- CORS middleware
- Health check endpoint at `/health`

#### [NEW] [exceptions.py](file:///Users/ajmalriyazrafeek/Documents/PythonWorkspace/Nebula-X/src/nebula_x/exceptions.py)
- `NebulaXError(Exception)` — base
- `NotFoundError`, `ConflictError`, `ValidationError`, `ServiceUnavailableError`
- Each mapped to appropriate HTTP status codes in global handlers

#### [NEW] [dependencies.py](file:///Users/ajmalriyazrafeek/Documents/PythonWorkspace/Nebula-X/src/nebula_x/dependencies.py)
- `get_db()` → yields `AsyncSession`
- `get_organization_service()`, `get_user_service()`, `get_lab_session_service()`

#### [NEW] [api/v1/organizations.py](file:///Users/ajmalriyazrafeek/Documents/PythonWorkspace/Nebula-X/src/nebula_x/api/v1/organizations.py)
- `POST /api/v1/organizations` — Create
- `GET /api/v1/organizations` — List (paginated)
- `GET /api/v1/organizations/{id}` — Get by ID
- `PATCH /api/v1/organizations/{id}` — Update
- `DELETE /api/v1/organizations/{id}` — Soft delete

#### [NEW] [api/v1/users.py](file:///Users/ajmalriyazrafeek/Documents/PythonWorkspace/Nebula-X/src/nebula_x/api/v1/users.py)
- Same CRUD pattern as organizations
- Filter by `organization_id`

#### [NEW] [api/v1/lab_sessions.py](file:///Users/ajmalriyazrafeek/Documents/PythonWorkspace/Nebula-X/src/nebula_x/api/v1/lab_sessions.py)
- Full CRUD + status transition endpoint
- `PATCH /api/v1/lab-sessions/{id}/status` — dedicated status change

#### [NEW] [api/router.py](file:///Users/ajmalriyazrafeek/Documents/PythonWorkspace/Nebula-X/src/nebula_x/api/router.py)
- Aggregates all v1 routers under `/api/v1` prefix

---

### 7. Alembic Migrations

#### [NEW] [alembic.ini](file:///Users/ajmalriyazrafeek/Documents/PythonWorkspace/Nebula-X/alembic.ini)
- Points to async `env.py`
- `sqlalchemy.url` pulled from env var

#### [NEW] [alembic/env.py](file:///Users/ajmalriyazrafeek/Documents/PythonWorkspace/Nebula-X/alembic/env.py)
- Async migration runner using `run_async_upgrade()`
- Imports all models from `nebula_x.models` for autogeneration
- Uses `target_metadata = Base.metadata`

---

### 8. Testing Foundation

#### [NEW] [tests/conftest.py](file:///Users/ajmalriyazrafeek/Documents/PythonWorkspace/Nebula-X/tests/conftest.py)
- In-memory SQLite (aiosqlite) for fast test execution
- `async_client` fixture using `httpx.AsyncClient` + `ASGITransport`
- Auto-create/drop tables per test session
- `db_session` fixture for service-level tests

#### [NEW] [tests/api/v1/test_lab_sessions.py](file:///Users/ajmalriyazrafeek/Documents/PythonWorkspace/Nebula-X/tests/api/v1/test_lab_sessions.py)
- CRUD tests for lab sessions
- Status transition tests
- Validation error tests

---

### 9. Docker Containerization

#### [NEW] [Dockerfile](file:///Users/ajmalriyazrafeek/Documents/PythonWorkspace/Nebula-X/Dockerfile)
- **Multi-stage build** for minimal production image
- **Stage 1 (`builder`)**: Python 3.12-slim base, installs build deps, compiles wheels
- **Stage 2 (`runtime`)**: Clean Python 3.12-slim, copies only wheels + source
- Non-root `nebula` user for security
- Health check: `CMD ["curl", "-f", "http://localhost:8000/health"]`
- Exposes port `8000`

```dockerfile
# Key design choices:
# - Multi-stage to keep image < 200MB
# - No dev dependencies in production image
# - Non-root user (UID 1000)
# - .dockerignore excludes tests, .git, __pycache__, etc.
```

#### [NEW] [docker-compose.dev.yml](file:///Users/ajmalriyazrafeek/Documents/PythonWorkspace/Nebula-X/docker-compose.dev.yml)
- **`api`** service: Builds from Dockerfile, hot-reload via volume mount, port 8000
- **`postgres`** service: PostgreSQL 16 Alpine, persistent volume, health check
- **`redis`** service: Redis 7 Alpine, health check (ready for Phase 2 Celery)
- Shared network: `nebula-network`
- `depends_on` with health check conditions for startup ordering
- `.env` file loading with override support

```yaml
# Services overview:
services:
  api:        # FastAPI app, port 8000, depends on postgres + redis
  postgres:   # PostgreSQL 16, port 5432, volume: nebula_postgres_data
  redis:      # Redis 7, port 6379, volume: nebula_redis_data
```

#### [NEW] [.dockerignore](file:///Users/ajmalriyazrafeek/Documents/PythonWorkspace/Nebula-X/.dockerignore)
- Excludes: `.git`, `__pycache__`, `.venv`, `tests/`, `.env`, `*.pyc`, `.mypy_cache`, `.ruff_cache`
- Keeps build context lean and secure (no secrets in image)

---

### 10. Makefile

#### [NEW] [Makefile](file:///Users/ajmalriyazrafeek/Documents/PythonWorkspace/Nebula-X/Makefile)

Comprehensive project management with categorized targets:

| Category | Target | Description |
|----------|--------|-------------|
| **Setup** | `make install` | Create venv + install all deps (dev included) |
| | `make install-prod` | Install production deps only |
| | `make env` | Copy `.env.example` → `.env` if not exists |
| **Development** | `make dev` | Start FastAPI dev server with hot-reload |
| | `make shell` | Open Python REPL with app context |
| **Testing** | `make test` | Run full test suite |
| | `make test-cov` | Run tests with coverage report |
| | `make test-verbose` | Run tests with verbose output |
| | `make test-watch` | Re-run tests on file changes (pytest-watch) |
| **Code Quality** | `make lint` | Run ruff linter |
| | `make format` | Auto-format code with ruff |
| | `make type-check` | Run mypy type checking |
| | `make check` | Run lint + type-check + test (CI gate) |
| **Database** | `make db-migrate` | Auto-generate new Alembic migration |
| | `make db-upgrade` | Apply all pending migrations |
| | `make db-downgrade` | Rollback last migration |
| | `make db-reset` | Drop all tables + re-migrate (dev only) |
| **Docker** | `make docker-up` | Build and start all containers |
| | `make docker-down` | Stop and remove containers |
| | `make docker-build` | Rebuild images (no cache) |
| | `make docker-logs` | Tail container logs |
| | `make docker-shell` | Open shell in API container |
| | `make docker-ps` | Show running containers |
| **Cleanup** | `make clean` | Remove `.pyc`, `__pycache__`, `.ruff_cache`, etc. |
| **Help** | `make help` | Print all available targets with descriptions |

> [!TIP]
> `make help` is the default target — running just `make` shows all available commands with descriptions.

---

### 11. Documentation

#### [NEW] [README.md](file:///Users/ajmalriyazrafeek/Documents/PythonWorkspace/Nebula-X/README.md)
- Project overview and architecture diagram (Mermaid)
- **Two setup paths**: Local (venv) and Docker
- Makefile command reference table
- API endpoint reference table
- Environment variable reference
- Phase roadmap

---

## Key Design Decisions

| Decision | Rationale |
|----------|-----------|
| `src/` layout | Prevents import ambiguity; PEP 517 compliant |
| App factory pattern | Enables test isolation — each test gets a fresh app instance |
| Service layer between routes and DB | Clean separation; routes handle HTTP, services handle business logic |
| UUID primary keys | Global uniqueness across microservices; no sequential ID enumeration |
| Soft deletes via `deleted_at` | Audit trail; data recovery; referential integrity preservation |
| `from_attributes=True` on schemas | Direct ORM → Pydantic serialization without manual mapping |
| aiosqlite for tests | No external DB dependency for CI; instant test execution |
| Multi-stage Dockerfile | Production image < 200MB; no dev tooling leaked |
| `docker-compose.dev.yml` (not `docker-compose.yml`) | Explicitly signals this is the dev stack; avoids confusion with a future production compose |
| Non-root container user | Security best practice; prevents container escape escalation |
| Makefile as task runner | Universal (no extra tooling needed); self-documenting with `make help` |

---

## Verification Plan

### Automated Tests
```bash
# Via Makefile (preferred)
make test              # Run full suite
make test-cov          # With coverage report
make check             # Full CI gate: lint + type-check + tests

# Direct (if not using Make)
python -m pytest tests/ -v --tb=short
python -m pytest tests/ --cov=nebula_x --cov-report=term-missing
```

### Docker Verification
```bash
# Start the full stack
make docker-up

# Verify all containers are healthy
make docker-ps

# Health check
curl http://localhost:8000/health

# Check logs for clean startup
make docker-logs

# Tear down
make docker-down
```

### Manual API Verification
```bash
# Start dev server (local or Docker)
make dev               # Local
make docker-up         # Docker

# Health check
curl http://localhost:8000/health

# Swagger UI
open http://localhost:8000/docs

# Create an organization
curl -X POST http://localhost:8000/api/v1/organizations \
  -H "Content-Type: application/json" \
  -d '{"name": "Acme Corp", "slug": "acme-corp"}'

# Create a lab session
curl -X POST http://localhost:8000/api/v1/lab-sessions \
  -H "Content-Type: application/json" \
  -d '{"title": "K8s Basics", "lab_type": "kubernetes", "organization_id": "...", "user_id": "..."}'
```

### Expected Outcomes
- ✅ All CRUD endpoints return proper responses with correct status codes
- ✅ Validation errors return structured `ErrorResponse` with 422
- ✅ Not found returns 404 with structured error
- ✅ Health check returns `{"status": "healthy", "version": "0.1.0"}`
- ✅ Swagger UI renders all endpoints with proper schemas
- ✅ All tests pass with aiosqlite backend
- ✅ `make docker-up` starts API + Postgres + Redis with healthy status
- ✅ `make docker-ps` shows all 3 containers running
- ✅ `make help` prints all available targets
- ✅ Docker image builds successfully with multi-stage (< 200MB)

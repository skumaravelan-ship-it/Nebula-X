# Phase 1: Foundation & Core API — Step-by-Step Checklist

> [!IMPORTANT]
> Each step has a **✅ Checkpoint** — a concrete verification command you can run to confirm the step succeeded before moving on. If a step fails, fix it before proceeding. Steps are ordered by dependency — **do not skip ahead**.

---

## Step 1: Project Scaffolding & Configuration
> Create the directory structure, `pyproject.toml`, and environment config.

- [x] **1.1** Create full directory tree (`src/nebula_x/`, `tests/`, `alembic/`)
- [x] **1.2** Create all `__init__.py` files (packages must be importable)
- [x] **1.3** Create `pyproject.toml` with all dependencies + dev extras + ruff config
- [x] **1.4** Create `.env.example` with all environment variables documented
- [x] **1.5** Create `.gitignore` for Python projects

> **✅ Checkpoint 1:** Run `ls src/nebula_x/api/v1/` — should list `__init__.py`, confirm dirs exist.

---

## Step 2: Install Dependencies
> Set up the virtual environment and install the project.

- [x] **2.1** Create Python 3.12 virtual environment
- [x] **2.2** Install project in editable mode with dev extras: `pip install -e ".[dev]"`
- [x] **2.3** Verify import works: `python -c "import nebula_x"`

> **✅ Checkpoint 2:** `python -c "import fastapi; import sqlalchemy; import structlog; print('OK')"` → prints `OK`

---

## Step 3: Structured Logging
> Configure structlog before anything else — every subsequent module will use it.

- [x] **3.1** Create `src/nebula_x/logging.py` — `setup_logging()` function
  - JSON renderer in production, colored console in dev
  - Request-ID correlation processor
  - Stdlib integration for third-party libs

> **✅ Checkpoint 3:** `python -c "from nebula_x.logging import setup_logging; setup_logging(); print('OK')"` → prints `OK`

---

## Step 4: Configuration (Pydantic Settings)
> Single source of truth for all app configuration.

- [x] **4.1** Create `src/nebula_x/config.py`
  - `Settings` class extending `pydantic_settings.BaseSettings`
  - Fields: `DATABASE_URL`, `REDIS_URL`, `LOG_LEVEL`, `DEBUG`, `APP_NAME`, `APP_VERSION`
  - `@lru_cache` `get_settings()` singleton
  - Sensible defaults for local dev

> **✅ Checkpoint 4:** `python -c "from nebula_x.config import get_settings; s = get_settings(); print(s.APP_NAME)"` → prints `nebula-x`

---

## Step 5: Custom Exceptions & Error Handlers
> Define the error taxonomy before building any business logic.

- [x] **5.1** Create `src/nebula_x/exceptions.py`
  - `NebulaXError` — base exception with `error_code`, `detail`, `status_code`
  - `NotFoundError(NebulaXError)` — 404
  - `ConflictError(NebulaXError)` — 409
  - `ValidationError(NebulaXError)` — 422
  - `ServiceUnavailableError(NebulaXError)` — 503
  - Global exception handler functions for FastAPI registration

> **✅ Checkpoint 5:** `python -c "from nebula_x.exceptions import NotFoundError; raise NotFoundError('test')"` → raises with proper message

---

## Step 6: Database Engine & Session
> Set up SQLAlchemy 2.0 async engine and session factory.

- [x] **6.1** Create `src/nebula_x/db/__init__.py`
- [x] **6.2** Create `src/nebula_x/db/session.py`
  - `create_async_engine()` with pool config
  - `async_sessionmaker` with `expire_on_commit=False`
  - `async_engine` and `async_session_factory` module-level vars
  - `init_db(settings)` — creates engine from settings
  - `get_db_session()` — async generator yielding `AsyncSession`

> **✅ Checkpoint 6:** `python -c "from nebula_x.db.session import get_db_session; print('OK')"` → prints `OK`

---

## Step 7: SQLAlchemy Models
> Define the three core domain models with mixins.

- [x] **7.1** Create `src/nebula_x/models/base.py`
  - `Base` (DeclarativeBase)
  - `UUIDMixin` — `id: Mapped[uuid.UUID]` as PK
  - `TimestampMixin` — `created_at`, `updated_at`
  - `SoftDeleteMixin` — `deleted_at`

- [x] **7.2** Create `src/nebula_x/models/organization.py`
  - `Organization` model: `name`, `slug` (unique), `is_active`
  - Relationships: `users`, `lab_sessions`

- [x] **7.3** Create `src/nebula_x/models/user.py`
  - `UserRole` enum: `ADMIN`, `INSTRUCTOR`, `LEARNER`
  - `User` model: `email` (unique), `full_name`, `role`, `organization_id` FK, `is_active`
  - Relationships: `organization`, `lab_sessions`

- [x] **7.4** Create `src/nebula_x/models/lab_session.py`
  - `LabSessionStatus` enum: `PENDING`, `PROVISIONING`, `ACTIVE`, `EXPIRED`, `FAILED`, `TERMINATED`
  - `LabSession` model: `title`, `description`, `status`, `lab_type`, `organization_id` FK, `user_id` FK, `started_at`, `expires_at`, `metadata_` (JSON), `idempotency_key` (unique nullable)
  - Relationships: `organization`, `user`

- [x] **7.5** Create `src/nebula_x/models/__init__.py` — re-export all models + `Base`

> **✅ Checkpoint 7:** `python -c "from nebula_x.models import Base, Organization, User, LabSession; print(Base.metadata.tables.keys())"` → prints all 3 table names

---

## Step 8: Pydantic v2 Schemas
> Request/response schemas with validation.

- [x] **8.1** Create `src/nebula_x/schemas/common.py`
  - `HealthResponse` — status, version, timestamp
  - `PaginatedResponse[T]` — Generic: items, total, page, size
  - `ErrorResponse` — detail, error_code, timestamp

- [x] **8.2** Create `src/nebula_x/schemas/organization.py`
  - `OrganizationCreate` — name, slug (auto-slugify validator)
  - `OrganizationUpdate` — all optional
  - `OrganizationResponse` — full model with `from_attributes=True`

- [x] **8.3** Create `src/nebula_x/schemas/user.py`
  - `UserCreate` — email (EmailStr), full_name, role, organization_id
  - `UserUpdate` — all optional
  - `UserResponse` — full model

- [x] **8.4** Create `src/nebula_x/schemas/lab_session.py`
  - `LabSessionCreate` — title, lab_type, organization_id, user_id
  - `LabSessionUpdate` — all optional
  - `LabSessionStatusUpdate` — status (with transition validation)
  - `LabSessionResponse` — full model

- [x] **8.5** Create `src/nebula_x/schemas/__init__.py` — re-export all schemas

> **✅ Checkpoint 8:** `python -c "from nebula_x.schemas import OrganizationCreate; o = OrganizationCreate(name='Test', slug='test'); print(o.model_dump())"` → prints dict

---

## Step 9: Service Layer (Business Logic)
> Async services encapsulating all DB operations.

- [x] **9.1** Create `src/nebula_x/services/organization.py`
  - `OrganizationService` class
  - Methods: `create()`, `get_by_id()`, `list()`, `update()`, `soft_delete()`
  - structlog logging on each operation
  - Raises `NotFoundError`, `ConflictError` as needed

- [x] **9.2** Create `src/nebula_x/services/user.py`
  - `UserService` class — same pattern
  - Validates org exists on create
  - Checks email uniqueness

- [x] **9.3** Create `src/nebula_x/services/lab_session.py`
  - `LabSessionService` class — same pattern
  - Status transition guard: defines valid transitions map
  - Validates user + org exist on create

- [x] **9.4** Create `src/nebula_x/services/__init__.py`

> **✅ Checkpoint 9:** `python -c "from nebula_x.services.lab_session import LabSessionService; print('OK')"` → prints `OK`

---

## Step 10: FastAPI Dependencies
> Dependency injection wiring.

- [x] **10.1** Create `src/nebula_x/dependencies.py`
  - `get_db()` — yields `AsyncSession` from session factory
  - `get_organization_service(db)` — returns `OrganizationService`
  - `get_user_service(db)` — returns `UserService`
  - `get_lab_session_service(db)` — returns `LabSessionService`

> **✅ Checkpoint 10:** `python -c "from nebula_x.dependencies import get_db; print('OK')"` → prints `OK`

---

## Step 11: API Endpoints
> Build the CRUD routes for all three entities.

- [x] **11.1** Create `src/nebula_x/api/__init__.py`
- [x] **11.2** Create `src/nebula_x/api/v1/__init__.py`

- [x] **11.3** Create `src/nebula_x/api/v1/organizations.py`
  - `POST /` — Create org
  - `GET /` — List (paginated: `page`, `size` query params)
  - `GET /{organization_id}` — Get by ID
  - `PATCH /{organization_id}` — Partial update
  - `DELETE /{organization_id}` — Soft delete (204)

- [x] **11.4** Create `src/nebula_x/api/v1/users.py`
  - Same CRUD pattern
  - `GET /` supports `organization_id` query filter

- [x] **11.5** Create `src/nebula_x/api/v1/lab_sessions.py`
  - Same CRUD pattern
  - `PATCH /{session_id}/status` — dedicated status transition endpoint
  - `GET /` supports `organization_id`, `user_id`, `status` filters

- [x] **11.6** Create `src/nebula_x/api/router.py`
  - Aggregates all v1 routers under `/api/v1` prefix
  - Tags for Swagger grouping: `organizations`, `users`, `lab-sessions`

> **✅ Checkpoint 11:** `python -c "from nebula_x.api.router import api_router; print(api_router.routes)"` → prints route list

---

## Step 12: App Factory (main.py)
> Wire everything together.

- [x] **12.1** Create `src/nebula_x/main.py`
  - `create_app()` factory function
  - `@asynccontextmanager` lifespan:
    - Call `setup_logging()`
    - Call `init_db(settings)`
    - Log startup event
    - Yield
    - Dispose engine on shutdown
  - Register global exception handlers
  - Add CORS middleware (permissive for dev, configurable for prod)
  - Mount `api_router`
  - Add `/health` endpoint returning `HealthResponse`

> **✅ Checkpoint 12:** `python -c "from nebula_x.main import create_app; app = create_app(); print(app.title)"` → prints app title

---

## Step 13: Alembic Migration Setup
> Configure async Alembic for PostgreSQL migrations.

- [x] **13.1** Create `alembic.ini` — config pointing to async env.py
- [x] **13.2** Create `alembic/env.py` — async migration runner importing all models
- [x] **13.3** Create `alembic/script.py.mako` — migration template
- [x] **13.4** Create `alembic/versions/` directory (empty)
- [ ] **13.5** Generate initial migration: `alembic revision --autogenerate -m "initial_schema"`

> **✅ Checkpoint 13:** `ls alembic/versions/` → shows at least one migration file

---

## Step 14: Testing Foundation
> Set up test infrastructure and write initial tests.

- [x] **14.1** Create `tests/conftest.py`
  - aiosqlite in-memory engine for tests
  - `db_session` fixture — auto-create/drop tables per test
  - `async_client` fixture — `httpx.AsyncClient` with `ASGITransport`
  - Override `get_db` dependency to use test session

- [x] **14.2** Create `tests/api/__init__.py` and `tests/api/v1/__init__.py`

- [x] **14.3** Create `tests/api/v1/test_organizations.py`
  - Test create organization (201)
  - Test list organizations (200, paginated)
  - Test get organization by ID (200)
  - Test get non-existent organization (404)
  - Test update organization (200)
  - Test delete organization (204)
  - Test create duplicate slug (409)

- [x] **14.4** Create `tests/api/v1/test_users.py`
  - Test create user (201)
  - Test list users + filter by org (200)
  - Test create user with invalid org (404/422)
  - Test duplicate email (409)

- [x] **14.5** Create `tests/api/v1/test_lab_sessions.py`
  - Test create lab session (201)
  - Test list lab sessions + filters (200)
  - Test status transition valid (200)
  - Test status transition invalid (422)
  - Test get/update/delete

- [x] **14.6** Run tests: `python -m pytest tests/ -v`

> **✅ Checkpoint 14:** `python -m pytest tests/ -v --tb=short` → **ALL PASSED** (green)

---

## Step 15: Docker Containerization
> Containerize the application for reproducible deployments.

- [x] **15.1** Create `.dockerignore`
- [x] **15.2** Create `Dockerfile` (multi-stage: builder → runtime)
  - Stage 1: Install build deps, compile wheels
  - Stage 2: Copy wheels + source, create non-root user
  - `EXPOSE 8000`
  - `CMD ["uvicorn", "nebula_x.main:create_app", "--factory", "--host", "0.0.0.0", "--port", "8000"]`

- [x] **15.3** Create `docker-compose.dev.yml`
  - `api` service: build from `.`, port 8000, volume mount for hot-reload, depends_on postgres + redis
  - `postgres` service: postgres:16-alpine, health check, persistent volume
  - `redis` service: redis:7-alpine, health check, persistent volume
  - Shared network `nebula-network`

- [ ] **15.4** Build and test: `docker compose -f docker-compose.dev.yml up --build`

> **✅ Checkpoint 15:** `docker compose -f docker-compose.dev.yml ps` → shows 3 services **running** (healthy)
> **✅ Checkpoint 15b:** `curl http://localhost:8000/health` → `{"status": "healthy"}`

---

## Step 16: Makefile
> One-command project management.

- [x] **16.1** Create `Makefile` with all targets:
  - Setup: `install`, `install-prod`, `env`
  - Dev: `dev`, `shell`
  - Test: `test`, `test-cov`, `test-verbose`
  - Quality: `lint`, `format`, `type-check`, `check`
  - DB: `db-migrate`, `db-upgrade`, `db-downgrade`, `db-reset`
  - Docker: `docker-up`, `docker-down`, `docker-build`, `docker-logs`, `docker-shell`, `docker-ps`
  - Cleanup: `clean`
  - Help: `help` (default target)

> **✅ Checkpoint 16:** `make help` → prints all available targets with descriptions

---

## Step 17: README & Documentation
> Professional documentation for onboarding.

- [x] **17.1** Create `README.md`
  - Project overview + architecture diagram (Mermaid)
  - Quick start: Local and Docker paths
  - Makefile command reference table
  - API endpoint reference table
  - Environment variable reference
  - Phase roadmap (Phases 1–5)

> **✅ Checkpoint 17:** `cat README.md | head -5` → shows project title and description

---

## Step 18: Final Verification (Phase 1 Complete)
> End-to-end validation before declaring Phase 1 done.

- [x] **18.1** Run full test suite: `make test`
- [ ] **18.2** Run linter: `make lint`
- [ ] **18.3** Run with Docker: `make docker-up` → verify health
- [ ] **18.4** Test CRUD flow manually via Swagger UI (`http://localhost:8000/docs`)
  1. Create an Organization
  2. Create a User in that Organization
  3. Create a LabSession for that User
  4. List LabSessions with filters
  5. Update LabSession status (PENDING → PROVISIONING → ACTIVE)
  6. Delete the LabSession (soft delete)
- [ ] **18.5** Clean up: `make docker-down`

> **✅ Final Checkpoint:** All 18 checkpoints green. Phase 1 is **COMPLETE**.

---

## Recovery Guide

> [!TIP]
> If something goes wrong at any step, use this guide:

| Problem | Fix |
|---------|-----|
| Import errors after Step 2 | Check `pip install -e ".[dev]"` ran in the correct venv |
| Model import errors (Step 7) | Ensure all `__init__.py` files exist and re-export correctly |
| Schema validation errors (Step 8) | Run `python -c "from nebula_x.schemas import ..."` to isolate the failing schema |
| Tests fail with DB errors (Step 14) | Check `conftest.py` creates tables before tests; ensure aiosqlite is installed |
| Docker build fails (Step 15) | Check `.dockerignore` isn't excluding `src/`; run `docker build .` standalone |
| Docker health check fails (Step 15) | Check `DATABASE_URL` in `docker-compose.dev.yml` matches postgres service name |
| Alembic errors (Step 13) | Ensure `alembic.ini` `sqlalchemy.url` matches your DB; check `env.py` imports all models |
| `make` command not found | Install Xcode CLI tools: `xcode-select --install` |

### Reset & Retry a Step
```bash
# If you need to restart from a specific step:
# 1. Check which step failed (look at the checkpoint)
# 2. Fix the issue in that step
# 3. Re-run the checkpoint command
# 4. Continue from the next step

# Nuclear option — start fresh:
rm -rf .venv
make install
make test
```

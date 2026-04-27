@echo off
if "%1"=="" goto help
if /i "%1"=="help" goto help
if /i "%1"=="install" goto install
if /i "%1"=="install-prod" goto install-prod
if /i "%1"=="env" goto env
if /i "%1"=="dev" goto dev
if /i "%1"=="shell" goto shell
if /i "%1"=="test" goto test
if /i "%1"=="test-cov" goto test-cov
if /i "%1"=="test-verbose" goto test-verbose
if /i "%1"=="lint" goto lint
if /i "%1"=="format" goto format
if /i "%1"=="type-check" goto type-check
if /i "%1"=="check" goto check
if /i "%1"=="db-migrate" goto db-migrate
if /i "%1"=="db-upgrade" goto db-upgrade
if /i "%1"=="db-downgrade" goto db-downgrade
if /i "%1"=="db-reset" goto db-reset
if /i "%1"=="docker-up" goto docker-up
if /i "%1"=="docker-down" goto docker-down
if /i "%1"=="docker-build" goto docker-build
if /i "%1"=="docker-logs" goto docker-logs
if /i "%1"=="docker-shell" goto docker-shell
if /i "%1"=="docker-ps" goto docker-ps
if /i "%1"=="clean" goto clean
goto unknown

:install
pip install -e ".[dev]"
goto :eof

:install-prod
pip install -e .
goto :eof

:env
if not exist .env (
    copy .env.example .env
    echo .env created from .env.example
) else (
    echo .env already exists
)
goto :eof

:dev
uvicorn nebula_x.main:create_app --factory --reload --host 0.0.0.0 --port 8000
goto :eof

:shell
ipython
goto :eof

:test
python -m pytest tests/
goto :eof

:test-cov
python -m pytest tests/ --cov=nebula_x --cov-report=term-missing --cov-report=html
goto :eof

:test-verbose
python -m pytest tests/ -v --tb=long
goto :eof

:lint
ruff check src/ tests/
goto :eof

:format
ruff format src/ tests/
ruff check --fix src/ tests/
goto :eof

:type-check
mypy src/
goto :eof

:check
call :lint
call :type-check
goto :eof

:db-migrate
if "%~2"=="" (
    echo Usage: make db-migrate "migration description"
    goto :eof
)
alembic revision --autogenerate -m "%~2"
goto :eof

:db-upgrade
alembic upgrade head
goto :eof

:db-downgrade
alembic downgrade -1
goto :eof

:db-reset
alembic downgrade base
alembic upgrade head
goto :eof

:docker-up
docker compose -f docker-compose.dev.yml up -d --build
goto :eof

:docker-down
docker compose -f docker-compose.dev.yml down
goto :eof

:docker-build
docker compose -f docker-compose.dev.yml build
goto :eof

:docker-logs
docker compose -f docker-compose.dev.yml logs -f
goto :eof

:docker-shell
docker compose -f docker-compose.dev.yml exec api bash
goto :eof

:docker-ps
docker compose -f docker-compose.dev.yml ps
goto :eof

:clean
echo Cleaning up...
for /d /r . %%d in (__pycache__) do @if exist "%%d" rd /s /q "%%d"
for /d /r . %%d in (.pytest_cache) do @if exist "%%d" rd /s /q "%%d"
for /d /r . %%d in (.mypy_cache) do @if exist "%%d" rd /s /q "%%d"
for /d /r . %%d in (.ruff_cache) do @if exist "%%d" rd /s /q "%%d"
if exist htmlcov rd /s /q htmlcov
if exist dist rd /s /q dist
if exist build rd /s /q build
del /q /s *.pyc 2>nul
echo Done.
goto :eof

:help
echo.
echo   Nebula-X Make Targets
echo   =====================
echo.
echo   SETUP
echo     install        Install project with dev dependencies
echo     install-prod   Install production dependencies only
echo     env            Copy .env.example to .env
echo.
echo   DEVELOPMENT
echo     dev            Run the development server with auto-reload
echo     shell          Open an IPython shell
echo.
echo   TESTING
echo     test           Run the test suite
echo     test-cov       Run tests with coverage report
echo     test-verbose   Run tests with verbose output
echo.
echo   CODE QUALITY
echo     lint           Run ruff linter
echo     format         Auto-format code with ruff
echo     type-check     Run mypy type checker
echo     check          Run all quality checks (lint + type-check)
echo.
echo   DATABASE
echo     db-migrate     Generate a new Alembic migration
echo     db-upgrade     Apply all pending migrations
echo     db-downgrade   Rollback the last migration
echo     db-reset       Drop all tables and re-apply all migrations
echo.
echo   DOCKER
echo     docker-up      Start all services (build if needed)
echo     docker-down    Stop and remove all services
echo     docker-build   Rebuild the API container image
echo     docker-logs    Tail logs from all services
echo     docker-shell   Open a shell inside the running API container
echo     docker-ps      Show status of all services
echo.
echo   CLEANUP
echo     clean          Remove caches and build artifacts
echo.
goto :eof

:unknown
echo.
echo   Error: Unknown target "%1"
echo   Run "make help" to see available targets.
echo.
goto :eof

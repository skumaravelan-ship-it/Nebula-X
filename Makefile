# =============================================================================
# Nebula-X — Project Management Makefile
# =============================================================================
# Usage:  make <target>
# Run `make help` to see all available targets.
# =============================================================================

.DEFAULT_GOAL := help
.PHONY: help install install-prod env dev shell \
        test test-cov test-verbose \
        lint format type-check check \
        db-migrate db-upgrade db-downgrade db-reset \
        docker-up docker-down docker-build docker-logs docker-shell docker-ps \
        clean

# =============================================================================
# Setup
# =============================================================================

install: ## Install project with dev dependencies
	pip install -e ".[dev]"

install-prod: ## Install project with production dependencies only
	pip install -e .

env: ## Copy .env.example to .env (will not overwrite)
	@if not exist .env copy .env.example .env && echo ".env created from .env.example" || echo ".env already exists"

# =============================================================================
# Development
# =============================================================================

dev: ## Run the development server with auto-reload
	uvicorn nebula_x.main:create_app --factory --reload --host 0.0.0.0 --port 8000

shell: ## Open an IPython shell with the app context
	ipython

# =============================================================================
# Testing
# =============================================================================

test: ## Run the test suite
	python -m pytest tests/

test-cov: ## Run tests with coverage report
	python -m pytest tests/ --cov=nebula_x --cov-report=term-missing --cov-report=html

test-verbose: ## Run tests with verbose output
	python -m pytest tests/ -v --tb=long

# =============================================================================
# Code Quality
# =============================================================================

lint: ## Run ruff linter
	ruff check src/ tests/

format: ## Auto-format code with ruff
	ruff format src/ tests/
	ruff check --fix src/ tests/

type-check: ## Run mypy type checker
	mypy src/

check: lint type-check ## Run all quality checks (lint + type-check)

# =============================================================================
# Database (Alembic)
# =============================================================================

db-migrate: ## Generate a new migration (usage: make db-migrate MSG="description")
	alembic revision --autogenerate -m "$(MSG)"

db-upgrade: ## Apply all pending migrations
	alembic upgrade head

db-downgrade: ## Rollback the last migration
	alembic downgrade -1

db-reset: ## Drop all tables and re-apply all migrations
	alembic downgrade base
	alembic upgrade head

# =============================================================================
# Docker
# =============================================================================

docker-up: ## Start all services (build if needed)
	docker compose -f docker-compose.dev.yml up -d --build

docker-down: ## Stop and remove all services
	docker compose -f docker-compose.dev.yml down

docker-build: ## Rebuild the API container image
	docker compose -f docker-compose.dev.yml build

docker-logs: ## Tail logs from all services
	docker compose -f docker-compose.dev.yml logs -f

docker-shell: ## Open a shell inside the running API container
	docker compose -f docker-compose.dev.yml exec api bash

docker-ps: ## Show status of all services
	docker compose -f docker-compose.dev.yml ps

# =============================================================================
# Cleanup
# =============================================================================

clean: ## Remove caches and build artifacts
	@echo Cleaning up...
	-for /r . %%d in (__pycache__) do @if exist "%%d" rd /s /q "%%d"
	-for /r . %%d in (.pytest_cache) do @if exist "%%d" rd /s /q "%%d"
	-for /r . %%d in (.mypy_cache) do @if exist "%%d" rd /s /q "%%d"
	-for /r . %%d in (.ruff_cache) do @if exist "%%d" rd /s /q "%%d"
	-if exist htmlcov rd /s /q htmlcov
	-if exist dist rd /s /q dist
	-if exist build rd /s /q build
	-del /q /s *.pyc 2>nul
	@echo Done.

# =============================================================================
# Help
# =============================================================================

help: ## Show this help message
	@echo.
	@echo   Nebula-X Makefile Targets
	@echo   ========================
	@echo.
	@echo   SETUP
	@echo     install        Install project with dev dependencies
	@echo     install-prod   Install project with production dependencies only
	@echo     env            Copy .env.example to .env
	@echo.
	@echo   DEVELOPMENT
	@echo     dev            Run the development server with auto-reload
	@echo     shell          Open an IPython shell
	@echo.
	@echo   TESTING
	@echo     test           Run the test suite
	@echo     test-cov       Run tests with coverage report
	@echo     test-verbose   Run tests with verbose output
	@echo.
	@echo   CODE QUALITY
	@echo     lint           Run ruff linter
	@echo     format         Auto-format code with ruff
	@echo     type-check     Run mypy type checker
	@echo     check          Run all quality checks (lint + type-check)
	@echo.
	@echo   DATABASE
	@echo     db-migrate     Generate a new Alembic migration
	@echo     db-upgrade     Apply all pending migrations
	@echo     db-downgrade   Rollback the last migration
	@echo     db-reset       Drop all tables and re-apply all migrations
	@echo.
	@echo   DOCKER
	@echo     docker-up      Start all services (build if needed)
	@echo     docker-down    Stop and remove all services
	@echo     docker-build   Rebuild the API container image
	@echo     docker-logs    Tail logs from all services
	@echo     docker-shell   Open a shell inside the running API container
	@echo     docker-ps      Show status of all services
	@echo.
	@echo   CLEANUP
	@echo     clean          Remove caches and build artifacts
	@echo.

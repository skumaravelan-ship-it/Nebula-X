.PHONY: help install dev dev-infra db-upgrade db-downgrade test lint format clean

help:
	@echo "Available commands:"
	@echo "  install      - Install dependencies in virtual environment"
	@echo "  dev          - Run the development server"
	@echo "  dev-infra    - Start local infrastructure (postgres, redis) via Docker Compose"
	@echo "  db-upgrade   - Run Alembic migrations to upgrade the database"
	@echo "  db-downgrade - Run Alembic migrations to downgrade the database"
	@echo "  test         - Run pytest"
	@echo "  lint         - Run ruff linter and mypy"
	@echo "  format       - Run ruff formatter"
	@echo "  clean        - Remove python cache files"

install:
	pip install -e ".[dev]"

dev:
	uvicorn nebula_x.main:create_app --reload --host 0.0.0.0 --port 8000

dev-infra:
	docker-compose -f docker-compose.dev.yml up -d

db-upgrade:
	alembic upgrade head

db-downgrade:
	alembic downgrade -1

test:
	pytest

lint:
	ruff check .
	mypy src tests

format:
	ruff format .
	ruff check --fix .

clean:
	find . -type d -name "__pycache__" -exec rm -rf {} +
	find . -type d -name ".pytest_cache" -exec rm -rf {} +
	find . -type d -name ".mypy_cache" -exec rm -rf {} +
	find . -type d -name ".ruff_cache" -exec rm -rf {} +

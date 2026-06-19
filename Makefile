.PHONY: help install dev up down logs test lint format migrate init-db crawl-test

help: ## Show this help
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-20s\033[0m %s\n", $$1, $$2}'

install: ## Install dependencies with Poetry
	poetry install

dev: ## Start development services (DB + Redis)
	docker-compose up -d db redis

up: ## Start all services with Docker Compose
	docker-compose up -d

down: ## Stop all services
	docker-compose down

logs: ## Show logs from all services
	docker-compose logs -f

migrate: ## Run database migrations
	poetry run alembic upgrade head

init-db: ## Initialize database with seed data
	poetry run python scripts/init_db.py

test: ## Run tests
	poetry run pytest

test-cov: ## Run tests with coverage
	poetry run pytest --cov=backend --cov-report=html

lint: ## Run linter (ruff)
	poetry run ruff check backend/

format: ## Format code (black + ruff)
	poetry run black backend/
	poetry run ruff check --fix backend/

type-check: ## Run type checker (mypy)
	poetry run mypy backend/

api: ## Start API server (uvicorn)
	poetry run uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000

worker: ## Start Celery worker
	poetry run celery -A backend.tasks worker --loglevel=info

beat: ## Start Celery beat scheduler
	poetry run celery -A backend.tasks beat --loglevel=info

flower: ## Start Flower (Celery monitoring)
	poetry run celery -A backend.tasks flower --port=5555

crawl-test: ## Test crawlers
	poetry run python scripts/test_crawl.py

crawl: ## Trigger crawl for all sources
	poetry run python -c "from backend.tasks.crawl import crawl_all_sources; crawl_all_sources()"

digest: ## Generate daily digest
	poetry run python -c "from backend.tasks.digest import generate_daily_digest_task; generate_daily_digest_task()"

shell: ## Open Python shell with app context
	poetry run python -c "import asyncio; from backend.db import AsyncSessionLocal; print('DB session available as AsyncSessionLocal')"

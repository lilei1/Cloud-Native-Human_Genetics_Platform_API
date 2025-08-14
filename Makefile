# Makefile for Cloud-Native Human Genetics Platform API

.PHONY: help install test lint format clean docker-build docker-run docker-stop setup-db migrate

help: ## Show this help message
	@echo "Cloud-Native Human Genetics Platform API"
	@echo "======================================"
	@echo ""
	@echo "Available commands:"
	@echo ""
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-20s\033[0m %s\n", $$1, $$2}'

install: ## Install Python dependencies
	pip install -r requirements.txt

install-dev: ## Install development dependencies
	pip install -r requirements.txt
	pip install -e .

test: ## Run tests
	pytest tests/ -v --cov=app --cov-report=html

test-unit: ## Run unit tests only
	pytest tests/unit/ -v

test-integration: ## Run integration tests only
	pytest tests/integration/ -v

lint: ## Run linting
	flake8 app/ tests/
	black --check app/ tests/
	isort --check-only app/ tests/
	mypy app/

format: ## Format code
	black app/ tests/
	isort app/ tests/

clean: ## Clean up generated files
	find . -type f -name "*.pyc" -delete
	find . -type d -name "__pycache__" -delete
	find . -type d -name "*.egg-info" -exec rm -rf {} +
	rm -rf .pytest_cache/
	rm -rf htmlcov/
	rm -rf .coverage

docker-build: ## Build Docker image
	docker build -t genetics-platform-api .

docker-run: ## Run with Docker Compose
	docker-compose up -d

docker-stop: ## Stop Docker Compose services
	docker-compose down

docker-logs: ## View Docker logs
	docker-compose logs -f

setup-db: ## Setup database (requires Docker Compose)
	docker-compose exec api python -c "from app.core.database import init_db; import asyncio; asyncio.run(init_db())"

migrate: ## Run database migrations
	alembic upgrade head

migrate-create: ## Create new migration
	@read -p "Enter migration message: " message; \
	alembic revision --autogenerate -m "$$message"

run: ## Run the application locally
	uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

run-prod: ## Run the application in production mode
	uvicorn app.main:app --host 0.0.0.0 --port 8000

shell: ## Open Python shell with app context
	python -c "from app.core.database import get_db_sync; from app.models import *; db = get_db_sync(); print('Database session ready: db')"

check-health: ## Check application health
	curl -f http://localhost:8000/health || echo "Application is not healthy"

setup-local: ## Setup local development environment
	cp env.example .env
	@echo "Please edit .env file with your configuration"
	@echo "Then run: make docker-run"
	@echo "And: make setup-db"

full-setup: ## Complete setup including database
	make setup-local
	make docker-run
	sleep 10
	make setup-db
	@echo "Setup complete! API available at http://localhost:8000"
	@echo "Documentation at http://localhost:8000/docs"


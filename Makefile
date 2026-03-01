# CRM Platform — Developer Makefile
# Usage: make <target>

.PHONY: help setup dev stop build migrate seed test lint clean logs shell

# Default target
help: ## Show this help message
	@echo "Usage: make <target>"
	@echo ""
	@echo "Targets:"
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | \
		awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-20s\033[0m %s\n", $$1, $$2}'

# ─── Docker Commands ──────────────────────────────────────────────

setup: ## Full setup — build and start all services
	cp -n .env.example .env 2>/dev/null || true
	docker compose up --build -d
	@echo "\n✅ CRM Platform is running!"
	@echo "   Frontend: http://localhost:3000"
	@echo "   Backend:  http://localhost:8000"
	@echo "   Admin:    http://localhost:8000/admin"

dev: ## Start all services in development mode
	docker compose up -d
	@echo "\n✅ Services started. Logs: make logs"

stop: ## Stop all services
	docker compose down
	@echo "✅ All services stopped."

build: ## Rebuild all Docker images
	docker compose build --no-cache

logs: ## Follow logs from all services
	docker compose logs -f

logs-backend: ## Follow backend logs only
	docker compose logs -f backend

logs-celery: ## Follow celery worker logs
	docker compose logs -f celery_worker

# ─── Database ─────────────────────────────────────────────────────

migrate: ## Run Django migrations
	docker compose exec backend python manage.py migrate

makemigrations: ## Create new migrations
	docker compose exec backend python manage.py makemigrations

seed: ## Seed demo data
	docker compose exec backend python manage.py seed_data

shell: ## Open Django shell
	docker compose exec backend python manage.py shell

dbshell: ## Open PostgreSQL shell
	docker compose exec db psql -U crm_user -d crm_db

# ─── Testing ──────────────────────────────────────────────────────

test: test-backend test-frontend ## Run all tests

test-backend: ## Run backend tests
	docker compose exec backend python manage.py test --verbosity=2

test-frontend: ## Run frontend tests
	docker compose exec frontend npm test

# ─── Linting ──────────────────────────────────────────────────────

lint: lint-backend lint-frontend ## Lint all code

lint-backend: ## Lint backend (flake8)
	docker compose exec backend flake8 --max-line-length=120 --exclude=migrations,venv

lint-frontend: ## Lint frontend (eslint)
	docker compose exec frontend npm run lint

# ─── Local Development (without Docker) ──────────────────────────

local-backend: ## Start backend locally
	cd backend && source venv/bin/activate && python manage.py runserver

local-frontend: ## Start frontend locally
	cd frontend && npm run dev

local-install-backend: ## Install backend dependencies locally
	cd backend && pip install -r requirements.txt

local-install-frontend: ## Install frontend dependencies locally
	cd frontend && npm install

local-migrate: ## Run migrations locally
	cd backend && python manage.py migrate

local-seed: ## Seed data locally
	cd backend && python manage.py seed_data

# ─── Utilities ────────────────────────────────────────────────────

clean: ## Remove all Docker volumes and containers
	docker compose down -v --remove-orphans
	@echo "✅ Cleaned up all containers and volumes."

superuser: ## Create Django superuser
	docker compose exec backend python manage.py createsuperuser

collectstatic: ## Collect static files
	docker compose exec backend python manage.py collectstatic --noinput

redis-cli: ## Open Redis CLI
	docker compose exec redis redis-cli

status: ## Show service status
	docker compose ps

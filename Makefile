.PHONY: help up down build logs shell-backend shell-frontend seed migrate test lint fmt

help: ## Show this help
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-20s\033[0m %s\n", $$1, $$2}'

# ─── Docker ──────────────────────────────────────
up: ## Start all services
	docker compose up -d

down: ## Stop all services
	docker compose down

build: ## Build all images
	docker compose build

logs: ## Tail all logs
	docker compose logs -f

logs-backend: ## Tail backend logs
	docker compose logs -f backend

logs-frontend: ## Tail frontend logs
	docker compose logs -f frontend

# ─── Development ─────────────────────────────────
shell-backend: ## Shell into backend container
	docker compose exec backend bash

shell-frontend: ## Shell into frontend container
	docker compose exec frontend sh

dev-backend: ## Run backend locally (outside Docker)
	cd backend && uvicorn app.main:app --reload --port 8000

dev-frontend: ## Run frontend locally (outside Docker)
	cd frontend && npm run dev

# ─── Database ────────────────────────────────────
migrate: ## Initialize database (all tables)
	docker compose exec backend bash scripts/init-db.sh

seed: ## Seed development data
	docker compose exec backend python -m seed

db-shell: ## PostgreSQL shell
	docker compose exec postgres psql -U pravya -d pravya_db

redis-shell: ## Redis CLI
	docker compose exec redis redis-cli

# ─── Testing ─────────────────────────────────────
test: ## Run all tests
	cd backend && pytest tests/ -v
	cd frontend && npm test -- --passWithNoTests

test-backend: ## Run backend tests
	cd backend && pytest tests/ -v --cov=app --cov-report=term-missing

test-frontend: ## Run frontend tests
	cd frontend && npm test

# ─── Linting & Formatting ────────────────────────
lint: ## Lint everything
	cd backend && ruff check .
	cd frontend && npm run lint

fmt: ## Format everything
	cd backend && black . && ruff check --fix .
	cd frontend && npx prettier --write .

type-check: ## Type check frontend
	cd frontend && npm run type-check

# ─── Infrastructure ──────────────────────────────
tf-init: ## Initialize Terraform
	cd infrastructure/terraform && terraform init

tf-plan: ## Plan infrastructure changes
	cd infrastructure/terraform && terraform plan -var="environment=production"

tf-apply: ## Apply infrastructure changes
	cd infrastructure/terraform && terraform apply -var="environment=production"

# ─── Cleanup ─────────────────────────────────────
clean: ## Clean build artifacts
	find . -type d -name __pycache__ -exec rm -rf {} +
	find . -type d -name .pytest_cache -exec rm -rf {} +
	rm -rf frontend/.next frontend/out
	rm -rf backend/.coverage backend/htmlcov

nuke: ## Remove everything (containers, volumes)
	docker compose down -v --remove-orphans
	docker system prune -f

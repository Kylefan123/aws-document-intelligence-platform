.PHONY: help dev up down build logs test lint format seed clean \
        backend-shell db-shell terraform-init terraform-plan terraform-apply \
        lambda-package

# ─── Variables ────────────────────────────────────────────────────────────────
PYTHON      := python3
PIP         := pip3
COMPOSE     := docker compose
BACKEND_DIR := ./backend
FRONTEND_DIR := ./frontend
TF_DIR      := ./terraform

# ─── Default Target ───────────────────────────────────────────────────────────
help: ## Show this help message
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) \
		| awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-22s\033[0m %s\n", $$1, $$2}'
	@echo ""
	@echo "  Quick start: make setup && make dev"

# ─── Setup ────────────────────────────────────────────────────────────────────
setup: ## First-time setup: copy .env, install backend deps
	@[ -f .env ] || cp .env.example .env && echo ".env created from example"
	cd $(BACKEND_DIR) && $(PIP) install -r requirements-dev.txt
	@echo "Setup complete. Edit .env with your values, then run: make dev"

setup-frontend: ## Install frontend npm dependencies
	cd $(FRONTEND_DIR) && npm install

# ─── Development ──────────────────────────────────────────────────────────────
dev: ## Start full stack with Docker Compose
	$(COMPOSE) up --build

up: ## Start stack detached
	$(COMPOSE) up -d

down: ## Stop stack
	$(COMPOSE) down

restart: ## Restart a service: make restart svc=backend
	$(COMPOSE) restart $(svc)

logs: ## Tail logs: make logs svc=backend
	$(COMPOSE) logs -f $(svc)

# ─── Backend (local, no Docker) ───────────────────────────────────────────────
backend-dev: ## Run backend locally without Docker
	cd $(BACKEND_DIR) && uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

backend-shell: ## Open shell in running backend container
	$(COMPOSE) exec backend bash

db-shell: ## Open psql shell
	$(COMPOSE) exec db psql -U docuser -d docdb

migrate: ## Run Alembic migrations
	$(COMPOSE) exec backend alembic upgrade head

migrate-local: ## Run migrations locally
	cd $(BACKEND_DIR) && alembic upgrade head

make-migration: ## Create migration: make make-migration msg="add users table"
	$(COMPOSE) exec backend alembic revision --autogenerate -m "$(msg)"

# ─── Frontend (local, no Docker) ──────────────────────────────────────────────
frontend-dev: ## Run frontend dev server locally
	cd $(FRONTEND_DIR) && npm run dev

frontend-build: ## Build frontend for production
	cd $(FRONTEND_DIR) && npm run build

# ─── Testing ──────────────────────────────────────────────────────────────────
test: ## Run all backend tests
	cd $(BACKEND_DIR) && $(PYTHON) -m pytest tests/ -v --tb=short

test-cov: ## Run tests with coverage report
	cd $(BACKEND_DIR) && $(PYTHON) -m pytest tests/ -v --cov=app --cov-report=term-missing

test-watch: ## Run tests in watch mode
	cd $(BACKEND_DIR) && $(PYTHON) -m pytest tests/ -v -f

# ─── Linting & Formatting ─────────────────────────────────────────────────────
lint: ## Lint backend (ruff) and frontend (eslint)
	cd $(BACKEND_DIR) && ruff check app/ tests/
	cd $(BACKEND_DIR) && mypy app/ --ignore-missing-imports
	@echo "Lint passed."

format: ## Format backend code
	cd $(BACKEND_DIR) && ruff format app/ tests/
	cd $(BACKEND_DIR) && ruff check --fix app/ tests/

# ─── Seed Data ────────────────────────────────────────────────────────────────
seed: ## Load sample documents into local DB
	cd $(BACKEND_DIR) && $(PYTHON) ../scripts/seed_data.py

seed-docker: ## Load seed data via Docker
	$(COMPOSE) exec backend python /app/../scripts/seed_data.py

# ─── Lambda Packaging ─────────────────────────────────────────────────────────
lambda-package: ## Package Lambda worker for deployment
	@echo "Packaging Lambda worker..."
	cd worker && pip install -r requirements.txt -t ./package/
	cd worker/package && zip -r ../../lambda.zip .
	zip -j lambda.zip worker/lambda_function.py worker/processor.py
	@echo "Lambda package created: lambda.zip"

# ─── Terraform ────────────────────────────────────────────────────────────────
terraform-init: ## Initialize Terraform
	cd $(TF_DIR) && terraform init

terraform-plan: ## Preview infrastructure changes
	cd $(TF_DIR) && terraform plan

terraform-apply: ## DEPLOY infrastructure to AWS (will cost money!)
	@echo "WARNING: This will create AWS resources and may incur costs."
	@read -p "Type 'yes' to continue: " confirm && [ "$$confirm" = "yes" ]
	cd $(TF_DIR) && terraform apply

terraform-destroy: ## DESTROY all AWS infrastructure
	@echo "WARNING: This will destroy all AWS resources!"
	@read -p "Type 'yes' to continue: " confirm && [ "$$confirm" = "yes" ]
	cd $(TF_DIR) && terraform destroy

# ─── Cleanup ──────────────────────────────────────────────────────────────────
clean: ## Remove build artifacts and caches
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name .pytest_cache -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name .mypy_cache -exec rm -rf {} + 2>/dev/null || true
	find . -name "*.pyc" -delete 2>/dev/null || true
	rm -f lambda.zip
	@echo "Cleaned."

clean-docker: ## Remove Docker volumes and containers
	$(COMPOSE) down -v --remove-orphans

# ─── Build ────────────────────────────────────────────────────────────────────
build: ## Build all Docker images
	$(COMPOSE) build

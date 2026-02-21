.PHONY: help build up down restart logs shell db-init index query api clean test install

# Default target
.DEFAULT_GOAL := help

# Variables
# Try docker-compose first, fall back to docker compose
COMPOSE := $(shell command -v docker-compose >/dev/null 2>&1 && echo docker-compose || echo docker compose)
COMPOSE_FILE := docker-compose.yml
PYTHON := python
VENV := .venv

# Colors for output
BLUE := \033[0;34m
GREEN := \033[0;32m
YELLOW := \033[0;33m
NC := \033[0m # No Color

##@ General

help: ## Display this help message
	@echo "$(BLUE)Available commands:$(NC)"
	@awk 'BEGIN {FS = ":.*##"; printf "\n"} /^[a-zA-Z_-]+:.*?##/ { printf "  $(GREEN)%-20s$(NC) %s\n", $$1, $$2 } /^##@/ { printf "\n$(BLUE)%s$(NC)\n", substr($$0, 5) } ' $(MAKEFILE_LIST)

##@ Docker Commands

build: ## Build Docker images
	@echo "$(BLUE)Building Docker images...$(NC)"
	$(COMPOSE) build

up: ## Start all services in detached mode
	@echo "$(BLUE)Starting services...$(NC)"
	$(COMPOSE) up -d
	@echo "$(GREEN)Services started!$(NC)"

down: ## Stop and remove containers
	@echo "$(YELLOW)Stopping services...$(NC)"
	$(COMPOSE) down

down-volumes: ## Stop and remove containers with volumes (⚠️ deletes data)
	@echo "$(YELLOW)Stopping services and removing volumes...$(NC)"
	$(COMPOSE) down -v

restart: ## Restart all services
	@echo "$(BLUE)Restarting services...$(NC)"
	$(COMPOSE) restart

logs: ## View logs from all services
	$(COMPOSE) logs -f

logs-app: ## View logs from RAGSQL app only
	$(COMPOSE) logs -f ragsql

logs-db: ## View logs from PostgreSQL only
	$(COMPOSE) logs -f postgres

ps: ## Show running containers
	$(COMPOSE) ps

rebuild: ## Rebuild and restart services
	@echo "$(BLUE)Rebuilding and restarting services...$(NC)"
	$(COMPOSE) up -d --build

##@ Database Operations

db-init: ## Initialize database (create DB and enable pgvector)
	@echo "$(BLUE)Initializing database...$(NC)"
	$(COMPOSE) exec ragsql $(PYTHON) setup_db.py
	@echo "$(GREEN)Database initialized!$(NC)"

db-shell: ## Access PostgreSQL shell
	$(COMPOSE) exec postgres psql -U postgres -d ragsql

db-backup: ## Backup database to backup.sql
	@echo "$(BLUE)Backing up database...$(NC)"
	$(COMPOSE) exec postgres pg_dump -U postgres ragsql > backup_$$(date +%Y%m%d_%H%M%S).sql
	@echo "$(GREEN)Backup created!$(NC)"

db-restore: ## Restore database from backup.sql (usage: make db-restore FILE=backup.sql)
	@if [ -z "$(FILE)" ]; then \
		echo "$(YELLOW)Usage: make db-restore FILE=backup.sql$(NC)"; \
		exit 1; \
	fi
	@echo "$(BLUE)Restoring database from $(FILE)...$(NC)"
	$(COMPOSE) exec -T postgres psql -U postgres ragsql < $(FILE)
	@echo "$(GREEN)Database restored!$(NC)"

##@ Schema Operations

index: ## Index the latest schema version
	@echo "$(BLUE)Indexing schema...$(NC)"
	$(COMPOSE) exec ragsql $(PYTHON) main.py --index
	@echo "$(GREEN)Schema indexed!$(NC)"

index-version: ## Index specific schema version (usage: make index-version VERSION=1.0.0)
	@if [ -z "$(VERSION)" ]; then \
		echo "$(YELLOW)Usage: make index-version VERSION=1.0.0$(NC)"; \
		exit 1; \
	fi
	@echo "$(BLUE)Indexing schema version $(VERSION)...$(NC)"
	$(COMPOSE) exec ragsql $(PYTHON) main.py --index --version $(VERSION)
	@echo "$(GREEN)Schema version $(VERSION) indexed!$(NC)"

list-versions: ## List all available schema versions
	$(COMPOSE) exec ragsql $(PYTHON) -c "from schema.manager import SchemaManager; sm = SchemaManager(); print('\n'.join(sm.list_versions()))"

##@ Query Operations

query: ## Generate SQL from query (usage: make query Q="your query here")
	@if [ -z "$(Q)" ]; then \
		echo "$(YELLOW)Usage: make query Q=\"your query here\"$(NC)"; \
		exit 1; \
	fi
	@echo "$(BLUE)Generating SQL for: $(Q)$(NC)"
	@echo ""
	$(COMPOSE) exec ragsql $(PYTHON) main.py "$(Q)"

query-version: ## Generate SQL with specific version (usage: make query-version VERSION=1.0.0 Q="your query")
	@if [ -z "$(Q)" ] || [ -z "$(VERSION)" ]; then \
		echo "$(YELLOW)Usage: make query-version VERSION=1.0.0 Q=\"your query\"$(NC)"; \
		exit 1; \
	fi
	@echo "$(BLUE)Generating SQL for: $(Q)$(NC)"
	@echo ""
	$(COMPOSE) exec ragsql $(PYTHON) main.py --version $(VERSION) "$(Q)"

example: ## Run example queries
	@echo "$(BLUE)Running example queries...$(NC)"
	$(COMPOSE) exec ragsql $(PYTHON) example.py

##@ API Server

api: ## Start API server (runs in foreground)
	@echo "$(BLUE)Starting API server...$(NC)"
	$(COMPOSE) exec ragsql $(PYTHON) api_server.py

api-detached: ## Start API server in detached mode
	@echo "$(BLUE)Starting API server in background...$(NC)"
	$(COMPOSE) exec -d ragsql $(PYTHON) api_server.py
	@echo "$(GREEN)API server started at http://localhost:8000$(NC)"

api-up: ## Start services with API mode
	@echo "$(BLUE)Starting services in API mode...$(NC)"
	$(COMPOSE) -f $(COMPOSE_FILE) -f docker-compose.api.yml up -d
	@echo "$(GREEN)API server available at http://localhost:8000$(NC)"

api-docs: ## Open API documentation in browser
	@echo "$(BLUE)Opening API documentation...$(NC)"
	@open http://localhost:8000/docs || xdg-open http://localhost:8000/docs || echo "Visit http://localhost:8000/docs"

##@ Development

shell: ## Access RAGSQL container shell
	$(COMPOSE) exec ragsql bash

shell-db: ## Access PostgreSQL container shell
	$(COMPOSE) exec postgres bash

install: ## Install dependencies locally (without Docker)
	@echo "$(BLUE)Installing dependencies...$(NC)"
	@if [ ! -d "$(VENV)" ]; then \
		echo "Creating virtual environment..."; \
		$(PYTHON) -m venv $(VENV); \
	fi
	@. $(VENV)/bin/activate && pip install --upgrade pip && pip install -r requirements.txt
	@echo "$(GREEN)Dependencies installed!$(NC)"

test: ## Run tests (if test files exist)
	@echo "$(BLUE)Running tests...$(NC)"
	@if [ -d "tests" ]; then \
		$(COMPOSE) exec ragsql $(PYTHON) -m pytest tests/ -v; \
	else \
		echo "$(YELLOW)No tests directory found$(NC)"; \
	fi

lint: ## Run linter (if configured)
	@echo "$(BLUE)Running linter...$(NC)"
	@if command -v pylint > /dev/null; then \
		$(COMPOSE) exec ragsql pylint rag/ schema/ *.py; \
	else \
		echo "$(YELLOW)pylint not installed$(NC)"; \
	fi

format: ## Format code with black (if installed)
	@echo "$(BLUE)Formatting code...$(NC)"
	@if command -v black > /dev/null; then \
		$(COMPOSE) exec ragsql black rag/ schema/ *.py; \
	else \
		echo "$(YELLOW)black not installed$(NC)"; \
	fi

##@ Setup & Cleanup

setup: build up db-init index ## Complete setup: build, start, init DB, and index schemas
	@echo "$(GREEN)Setup complete! RAGSQL is ready to use.$(NC)"
	@echo "$(BLUE)Try: make query Q=\"How many customers do we have?\"$(NC)"

setup-auto: ## Setup with auto-indexing enabled
	@echo "$(BLUE)Setting up with auto-indexing...$(NC)"
	@echo "AUTO_INDEX=true" >> .env
	$(MAKE) build
	$(MAKE) up
	@echo "$(GREEN)Setup complete! Schemas will be auto-indexed on startup.$(NC)"

clean: ## Remove containers, networks, and volumes
	@echo "$(YELLOW)Cleaning up...$(NC)"
	$(COMPOSE) down -v --remove-orphans
	@echo "$(GREEN)Cleanup complete!$(NC)"

clean-all: clean ## Remove containers, volumes, and built images
	@echo "$(YELLOW)Removing images...$(NC)"
	$(COMPOSE) down -v --rmi all --remove-orphans
	@echo "$(GREEN)All cleaned!$(NC)"

##@ Status & Info

status: ## Show status of all services
	@echo "$(BLUE)Service Status:$(NC)"
	@$(COMPOSE) ps
	@echo ""
	@echo "$(BLUE)Database Connection:$(NC)"
	@$(COMPOSE) exec -T ragsql $(PYTHON) -c "from config import settings; print(f'Host: {settings.postgres_host}'); print(f'Database: {settings.postgres_db}'); print(f'User: {settings.postgres_user}')" 2>/dev/null || echo "Cannot connect to database"
	@echo ""
	@echo "$(BLUE)Schema Versions:$(NC)"
	@$(MAKE) list-versions 2>/dev/null || echo "No schemas indexed"

health: ## Check health of services
	@echo "$(BLUE)Checking service health...$(NC)"
	@$(COMPOSE) exec -T ragsql curl -s http://localhost:8000/health 2>/dev/null || echo "API server not running"
	@$(COMPOSE) exec -T postgres pg_isready -U postgres 2>/dev/null && echo "$(GREEN)PostgreSQL: Healthy$(NC)" || echo "$(YELLOW)PostgreSQL: Unhealthy$(NC)"

info: ## Show system information
	@echo "$(BLUE)RAGSQL System Information$(NC)"
	@echo "================================"
	@echo "Docker Compose: $$($(COMPOSE) version --short 2>/dev/null || echo 'Not found')"
	@echo "Python: $$($(COMPOSE) exec -T ragsql $(PYTHON) --version 2>/dev/null || echo 'Not available')"
	@echo "PostgreSQL: $$($(COMPOSE) exec -T postgres psql --version 2>/dev/null || echo 'Not available')"
	@echo ""
	@$(MAKE) status


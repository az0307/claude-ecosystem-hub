# AutoBoros.ai Production Makefile
# Modern, comprehensive, and easy-to-use management commands

.PHONY: help build test deploy clean security scan monitor logs status

# =============================================================================
# Configuration
# =============================================================================
DOCKER_REGISTRY ?= ghcr.io/your-org
IMAGE_NAME ?= autoboros
TAG ?= latest
NAMESPACE ?= autoboros
ENVIRONMENT ?= production

# Colors for output
BLUE := \033[0;34m
GREEN := \033[0;32m
YELLOW := \033[1;33m
RED := \033[0;31m
NC := \033[0m

# =============================================================================
# Help
# =============================================================================
help: ## Show this help message
	@echo "$(BLUE)AutoBoros.ai Management Commands$(NC)"
	@echo ""
	@echo "$(GREEN)Available commands:$(NC)"
	@awk 'BEGIN {FS = ":.*?## "} /^[a-zA-Z_-]+:.*?## / {printf "  $(YELLOW)%-20s$(NC) %s\n", $$1, $$2}' $(MAKEFILE_LIST)
	@echo ""
	@echo "$(GREEN)Environment variables:$(NC)"
	@echo "  $(YELLOW)DOCKER_REGISTRY$(NC)  Docker registry URL (default: ghcr.io/your-org)"
	@echo "  $(YELLOW)IMAGE_NAME$(NC)       Image name (default: autoboros)"
	@echo "  $(YELLOW)TAG$(NC)              Image tag (default: latest)"
	@echo "  $(YELLOW)NAMESPACE$(NC)        Kubernetes namespace (default: autoboros)"
	@echo "  $(YELLOW)ENVIRONMENT$(NC)      Environment (default: production)"

# =============================================================================
# Development
# =============================================================================
install: ## Install dependencies
	@echo "$(BLUE)Installing dependencies...$(NC)"
	pip install -r requirements.txt
	pip install -r requirements-dev.txt

dev: ## Start development environment
	@echo "$(BLUE)Starting development environment...$(NC)"
	docker-compose -f docker-compose.modern.yml up -d postgres redis
	sleep 10
	python -m uvicorn web.app:app --reload --host 0.0.0.0 --port 8000

test: ## Run tests
	@echo "$(BLUE)Running tests...$(NC)"
	pytest tests/ -v --cov=. --cov-report=html --cov-report=term

test-unit: ## Run unit tests only
	@echo "$(BLUE)Running unit tests...$(NC)"
	pytest tests/unit/ -v

test-integration: ## Run integration tests only
	@echo "$(BLUE)Running integration tests...$(NC)"
	pytest tests/integration/ -v

lint: ## Run linting
	@echo "$(BLUE)Running linting...$(NC)"
	black --check .
	flake8 .
	mypy .

format: ## Format code
	@echo "$(BLUE)Formatting code...$(NC)"
	black .
	isort .

# =============================================================================
# Docker
# =============================================================================
build: ## Build Docker image
	@echo "$(BLUE)Building Docker image...$(NC)"
	docker build -t $(IMAGE_NAME):$(TAG) -f deployment/Dockerfile.modern .

build-multi: ## Build multi-platform Docker image
	@echo "$(BLUE)Building multi-platform Docker image...$(NC)"
	docker buildx build --platform linux/amd64,linux/arm64 -t $(IMAGE_NAME):$(TAG) -f deployment/Dockerfile.modern .

push: ## Push Docker image to registry
	@echo "$(BLUE)Pushing Docker image...$(NC)"
	docker tag $(IMAGE_NAME):$(TAG) $(DOCKER_REGISTRY)/$(IMAGE_NAME):$(TAG)
	docker push $(DOCKER_REGISTRY)/$(IMAGE_NAME):$(TAG)

pull: ## Pull Docker image from registry
	@echo "$(BLUE)Pulling Docker image...$(NC)"
	docker pull $(DOCKER_REGISTRY)/$(IMAGE_NAME):$(TAG)

# =============================================================================
# Docker Compose
# =============================================================================
up: ## Start all services with Docker Compose
	@echo "$(BLUE)Starting all services...$(NC)"
	docker-compose -f docker-compose.modern.yml up -d

down: ## Stop all services
	@echo "$(BLUE)Stopping all services...$(NC)"
	docker-compose -f docker-compose.modern.yml down

restart: ## Restart all services
	@echo "$(BLUE)Restarting all services...$(NC)"
	docker-compose -f docker-compose.modern.yml restart

logs: ## Show logs for all services
	@echo "$(BLUE)Showing logs...$(NC)"
	docker-compose -f docker-compose.modern.yml logs -f

logs-api: ## Show logs for API service
	@echo "$(BLUE)Showing API logs...$(NC)"
	docker-compose -f docker-compose.modern.yml logs -f autoboros-api

logs-worker: ## Show logs for worker services
	@echo "$(BLUE)Showing worker logs...$(NC)"
	docker-compose -f docker-compose.modern.yml logs -f autoboros-worker content-worker revenue-worker

# =============================================================================
# Kubernetes
# =============================================================================
k8s-deploy: ## Deploy to Kubernetes
	@echo "$(BLUE)Deploying to Kubernetes...$(NC)"
	./scripts/deploy.sh $(ENVIRONMENT)

k8s-status: ## Check Kubernetes deployment status
	@echo "$(BLUE)Checking Kubernetes status...$(NC)"
	kubectl get pods -n $(NAMESPACE)
	kubectl get services -n $(NAMESPACE)
	kubectl get ingress -n $(NAMESPACE)

k8s-logs: ## Show Kubernetes logs
	@echo "$(BLUE)Showing Kubernetes logs...$(NC)"
	kubectl logs -f deployment/autoboros-api -n $(NAMESPACE)

k8s-port-forward: ## Port forward to API service
	@echo "$(BLUE)Port forwarding to API service...$(NC)"
	kubectl port-forward service/autoboros-api-service 8000:80 -n $(NAMESPACE)

k8s-cleanup: ## Clean up Kubernetes resources
	@echo "$(BLUE)Cleaning up Kubernetes resources...$(NC)"
	kubectl delete namespace $(NAMESPACE) --ignore-not-found=true

# =============================================================================
# Security
# =============================================================================
security-scan: ## Run comprehensive security scan
	@echo "$(BLUE)Running security scan...$(NC)"
	./scripts/security-scan.sh

security-audit: ## Run security audit
	@echo "$(BLUE)Running security audit...$(NC)"
	bandit -r . -f json -o security-audit.json
	safety check --json --output safety-audit.json

security-fix: ## Fix security issues
	@echo "$(BLUE)Fixing security issues...$(NC)"
	pip install --upgrade pip
	pip install --upgrade -r requirements.txt
	black .
	flake8 . --max-line-length=88

# =============================================================================
# Monitoring
# =============================================================================
monitor: ## Start monitoring stack
	@echo "$(BLUE)Starting monitoring stack...$(NC)"
	docker-compose -f docker-compose.modern.yml up -d prometheus grafana elasticsearch kibana

monitor-stop: ## Stop monitoring stack
	@echo "$(BLUE)Stopping monitoring stack...$(NC)"
	docker-compose -f docker-compose.modern.yml stop prometheus grafana elasticsearch kibana

monitor-logs: ## Show monitoring logs
	@echo "$(BLUE)Showing monitoring logs...$(NC)"
	docker-compose -f docker-compose.modern.yml logs -f prometheus grafana

# =============================================================================
# Database
# =============================================================================
db-migrate: ## Run database migrations
	@echo "$(BLUE)Running database migrations...$(NC)"
	python -m alembic upgrade head

db-rollback: ## Rollback database migrations
	@echo "$(BLUE)Rolling back database migrations...$(NC)"
	python -m alembic downgrade -1

db-reset: ## Reset database
	@echo "$(BLUE)Resetting database...$(NC)"
	docker-compose -f docker-compose.modern.yml down -v
	docker-compose -f docker-compose.modern.yml up -d postgres
	sleep 10
	python -m alembic upgrade head

db-backup: ## Backup database
	@echo "$(BLUE)Backing up database...$(NC)"
	docker-compose -f docker-compose.modern.yml exec postgres pg_dump -U autoboros autoboros > backup_$(shell date +%Y%m%d_%H%M%S).sql

db-restore: ## Restore database from backup
	@echo "$(BLUE)Restoring database...$(NC)"
	@read -p "Enter backup file name: " backup_file; \
	docker-compose -f docker-compose.modern.yml exec -T postgres psql -U autoboros autoboros < $$backup_file

# =============================================================================
# Maintenance
# =============================================================================
clean: ## Clean up Docker resources
	@echo "$(BLUE)Cleaning up Docker resources...$(NC)"
	docker system prune -f
	docker volume prune -f
	docker image prune -f

clean-all: ## Clean up all Docker resources
	@echo "$(BLUE)Cleaning up all Docker resources...$(NC)"
	docker system prune -a -f
	docker volume prune -f

status: ## Show system status
	@echo "$(BLUE)System Status:$(NC)"
	@echo ""
	@echo "$(GREEN)Docker Compose Services:$(NC)"
	@docker-compose -f docker-compose.modern.yml ps
	@echo ""
	@echo "$(GREEN)Docker Images:$(NC)"
	@docker images | grep autoboros
	@echo ""
	@echo "$(GREEN)Docker Volumes:$(NC)"
	@docker volume ls | grep autoboros

health: ## Check application health
	@echo "$(BLUE)Checking application health...$(NC)"
	@curl -f http://localhost:8000/api/health || echo "$(RED)API is not healthy$(NC)"

# =============================================================================
# CI/CD
# =============================================================================
ci-test: ## Run CI tests
	@echo "$(BLUE)Running CI tests...$(NC)"
	make lint
	make test
	make security-scan

ci-build: ## Run CI build
	@echo "$(BLUE)Running CI build...$(NC)"
	make build-multi
	make push

ci-deploy: ## Run CI deployment
	@echo "$(BLUE)Running CI deployment...$(NC)"
	make k8s-deploy

# =============================================================================
# Documentation
# =============================================================================
docs: ## Generate documentation
	@echo "$(BLUE)Generating documentation...$(NC)"
	pdoc --html --output-dir docs/ .

docs-serve: ## Serve documentation locally
	@echo "$(BLUE)Serving documentation...$(NC)"
	pdoc --http localhost:8080 .

# =============================================================================
# Utilities
# =============================================================================
shell: ## Open shell in running container
	@echo "$(BLUE)Opening shell in running container...$(NC)"
	docker-compose -f docker-compose.modern.yml exec autoboros-api /bin/bash

shell-db: ## Open database shell
	@echo "$(BLUE)Opening database shell...$(NC)"
	docker-compose -f docker-compose.modern.yml exec postgres psql -U autoboros autoboros

shell-redis: ## Open Redis shell
	@echo "$(BLUE)Opening Redis shell...$(NC)"
	docker-compose -f docker-compose.modern.yml exec redis redis-cli

version: ## Show version information
	@echo "$(BLUE)Version Information:$(NC)"
	@echo "Image: $(IMAGE_NAME):$(TAG)"
	@echo "Registry: $(DOCKER_REGISTRY)"
	@echo "Namespace: $(NAMESPACE)"
	@echo "Environment: $(ENVIRONMENT)"
	@echo "Git Commit: $(shell git rev-parse --short HEAD)"
	@echo "Git Branch: $(shell git branch --show-current)"

# =============================================================================
# Default target
# =============================================================================
.DEFAULT_GOAL := help
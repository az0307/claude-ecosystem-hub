# AutoBoros.ai Makefile
# Comprehensive development and deployment commands

.PHONY: help build run test clean dev prod deploy k8s lint format security

# =============================================================================
# Default target
# =============================================================================
help: ## Show this help message
	@echo "AutoBoros.ai - Available Commands:"
	@echo ""
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-20s\033[0m %s\n", $$1, $$2}'

# =============================================================================
# Development Commands
# =============================================================================
dev: ## Start development environment
	@echo "🚀 Starting development environment..."
	docker-compose -f docker-compose.dev.yml up --build -d
	@echo "✅ Development environment started!"
	@echo "📊 Services available at:"
	@echo "  - API: http://localhost:8000"
	@echo "  - Database Admin: http://localhost:8080"
	@echo "  - Redis Admin: http://localhost:8081"
	@echo "  - MailHog: http://localhost:8025"
	@echo "  - Prometheus: http://localhost:9090"
	@echo "  - Grafana: http://localhost:3000 (admin/admin123)"

dev-logs: ## Show development logs
	docker-compose -f docker-compose.dev.yml logs -f

dev-stop: ## Stop development environment
	@echo "🛑 Stopping development environment..."
	docker-compose -f docker-compose.dev.yml down
	@echo "✅ Development environment stopped!"

dev-clean: ## Clean development environment
	@echo "🧹 Cleaning development environment..."
	docker-compose -f docker-compose.dev.yml down -v --remove-orphans
	docker system prune -f
	@echo "✅ Development environment cleaned!"

# =============================================================================
# Production Commands
# =============================================================================
prod: ## Start production environment
	@echo "🚀 Starting production environment..."
	docker-compose up --build -d
	@echo "✅ Production environment started!"
	@echo "📊 Services available at:"
	@echo "  - API: http://localhost:8000"
	@echo "  - Prometheus: http://localhost:9090"
	@echo "  - Grafana: http://localhost:3000"

prod-logs: ## Show production logs
	docker-compose logs -f

prod-stop: ## Stop production environment
	@echo "🛑 Stopping production environment..."
	docker-compose down
	@echo "✅ Production environment stopped!"

prod-clean: ## Clean production environment
	@echo "🧹 Cleaning production environment..."
	docker-compose down -v --remove-orphans
	docker system prune -f
	@echo "✅ Production environment cleaned!"

# =============================================================================
# Build Commands
# =============================================================================
build: ## Build all Docker images
	@echo "🔨 Building Docker images..."
	docker build -t autoboros/autoboros:latest .
	docker build -t autoboros/autoboros-worker:latest -f Dockerfile.worker .
	@echo "✅ Docker images built!"

build-dev: ## Build development Docker images
	@echo "🔨 Building development Docker images..."
	docker build -t autoboros/autoboros:dev -f Dockerfile.dev .
	docker build -t autoboros/autoboros-worker:dev -f Dockerfile.worker.dev .
	@echo "✅ Development Docker images built!"

# =============================================================================
# Testing Commands
# =============================================================================
test: ## Run tests
	@echo "🧪 Running tests..."
	python -m pytest tests/ -v --cov=. --cov-report=html --cov-report=term
	@echo "✅ Tests completed!"

test-unit: ## Run unit tests only
	@echo "🧪 Running unit tests..."
	python -m pytest tests/unit/ -v
	@echo "✅ Unit tests completed!"

test-integration: ## Run integration tests
	@echo "🧪 Running integration tests..."
	python -m pytest tests/integration/ -v
	@echo "✅ Integration tests completed!"

test-e2e: ## Run end-to-end tests
	@echo "🧪 Running end-to-end tests..."
	python -m pytest tests/e2e/ -v
	@echo "✅ End-to-end tests completed!"

# =============================================================================
# Code Quality Commands
# =============================================================================
lint: ## Run linting
	@echo "🔍 Running linting..."
	flake8 .
	black --check .
	mypy .
	@echo "✅ Linting completed!"

format: ## Format code
	@echo "🎨 Formatting code..."
	black .
	isort .
	@echo "✅ Code formatted!"

security: ## Run security checks
	@echo "🔒 Running security checks..."
	bandit -r . -f json -o security-report.json
	safety check --json --output safety-report.json
	@echo "✅ Security checks completed!"

# =============================================================================
# Docker Commands
# =============================================================================
docker-clean: ## Clean Docker system
	@echo "🧹 Cleaning Docker system..."
	docker system prune -af
	docker volume prune -f
	@echo "✅ Docker system cleaned!"

docker-logs: ## Show Docker logs
	docker-compose logs -f

docker-shell: ## Open shell in running container
	docker-compose exec autoboros-api /bin/bash

# =============================================================================
# Kubernetes Commands
# =============================================================================
k8s-deploy: ## Deploy to Kubernetes
	@echo "🚀 Deploying to Kubernetes..."
	kubectl apply -f k8s/namespace.yml
	kubectl apply -f k8s/configmap.yml
	kubectl apply -f k8s/secrets.yml
	kubectl apply -f k8s/deployment.yml
	kubectl apply -f k8s/services.yml
	kubectl apply -f k8s/ingress.yml
	kubectl apply -f k8s/hpa.yml
	@echo "✅ Kubernetes deployment completed!"

k8s-delete: ## Delete Kubernetes deployment
	@echo "🛑 Deleting Kubernetes deployment..."
	kubectl delete -f k8s/
	@echo "✅ Kubernetes deployment deleted!"

k8s-logs: ## Show Kubernetes logs
	kubectl logs -f deployment/autoboros-api -n autoboros

k8s-shell: ## Open shell in Kubernetes pod
	kubectl exec -it deployment/autoboros-api -n autoboros -- /bin/bash

k8s-status: ## Show Kubernetes status
	@echo "📊 Kubernetes Status:"
	kubectl get pods -n autoboros
	kubectl get services -n autoboros
	kubectl get ingress -n autoboros

# =============================================================================
# Database Commands
# =============================================================================
db-migrate: ## Run database migrations
	@echo "🗄️ Running database migrations..."
	docker-compose exec autoboros-api python -m alembic upgrade head
	@echo "✅ Database migrations completed!"

db-reset: ## Reset database
	@echo "🗄️ Resetting database..."
	docker-compose down -v
	docker-compose up -d postgres
	sleep 10
	docker-compose exec postgres psql -U autoboros -d autoboros -c "DROP SCHEMA public CASCADE; CREATE SCHEMA public;"
	docker-compose up -d
	@echo "✅ Database reset completed!"

db-backup: ## Backup database
	@echo "💾 Backing up database..."
	docker-compose exec postgres pg_dump -U autoboros autoboros > backup_$(shell date +%Y%m%d_%H%M%S).sql
	@echo "✅ Database backup completed!"

# =============================================================================
# Monitoring Commands
# =============================================================================
monitor: ## Start monitoring stack
	@echo "📊 Starting monitoring stack..."
	docker-compose up -d prometheus grafana
	@echo "✅ Monitoring stack started!"
	@echo "📊 Prometheus: http://localhost:9090"
	@echo "📊 Grafana: http://localhost:3000 (admin/autoboros123)"

monitor-logs: ## Show monitoring logs
	docker-compose logs -f prometheus grafana

# =============================================================================
# Utility Commands
# =============================================================================
clean: ## Clean everything
	@echo "🧹 Cleaning everything..."
	docker-compose down -v --remove-orphans
	docker system prune -af
	docker volume prune -f
	rm -rf logs/* data/* __pycache__ .pytest_cache .coverage htmlcov/
	@echo "✅ Everything cleaned!"

status: ## Show system status
	@echo "📊 System Status:"
	@echo "Docker containers:"
	docker-compose ps
	@echo ""
	@echo "Docker images:"
	docker images | grep autoboros
	@echo ""
	@echo "Disk usage:"
	df -h

logs: ## Show all logs
	docker-compose logs -f

shell: ## Open shell in main container
	docker-compose exec autoboros-api /bin/bash

# =============================================================================
# CI/CD Commands
# =============================================================================
ci-test: ## Run CI tests
	@echo "🧪 Running CI tests..."
	python -m pytest tests/ -v --cov=. --cov-report=xml --cov-report=html
	flake8 .
	black --check .
	mypy .
	bandit -r . -f json
	@echo "✅ CI tests completed!"

ci-build: ## Build for CI
	@echo "🔨 Building for CI..."
	docker build -t autoboros/autoboros:ci .
	docker build -t autoboros/autoboros-worker:ci -f Dockerfile.worker .
	@echo "✅ CI build completed!"

# =============================================================================
# Documentation Commands
# =============================================================================
docs: ## Generate documentation
	@echo "📚 Generating documentation..."
	python -m pydoc -w .
	@echo "✅ Documentation generated!"

docs-serve: ## Serve documentation
	@echo "📚 Serving documentation..."
	python -m http.server 8080 --directory docs/
	@echo "✅ Documentation served at http://localhost:8080"

# =============================================================================
# Environment Setup
# =============================================================================
setup: ## Initial setup
	@echo "⚙️ Setting up AutoBoros.ai..."
	@if [ ! -f .env ]; then \
		cp .env.example .env; \
		echo "📝 Created .env file from .env.example"; \
	fi
	@echo "📦 Installing dependencies..."
	pip install -r requirements.txt
	@echo "✅ Setup completed!"
	@echo "📝 Please edit .env file with your configuration"

# =============================================================================
# Health Checks
# =============================================================================
health: ## Check system health
	@echo "🏥 Checking system health..."
	@curl -f http://localhost:8000/api/health || echo "❌ API not healthy"
	@curl -f http://localhost:9090/-/healthy || echo "❌ Prometheus not healthy"
	@curl -f http://localhost:3000/api/health || echo "❌ Grafana not healthy"
	@echo "✅ Health check completed!"
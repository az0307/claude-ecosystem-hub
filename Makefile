# AutoBoros.ai Makefile
# Simplified commands for development and deployment

.PHONY: help install dev prod test clean docker build deploy

# Default target
help:
	@echo "🤖 AutoBoros.ai - Available Commands"
	@echo "=================================="
	@echo "Development:"
	@echo "  make install     - Install dependencies"
	@echo "  make dev         - Start development server"
	@echo "  make quick       - Quick start (interactive)"
	@echo "  make web         - Start web server only"
	@echo "  make system      - Start full system"
	@echo ""
	@echo "Production:"
	@echo "  make prod        - Start production server"
	@echo "  make docker      - Build and run with Docker"
	@echo "  make deploy      - Deploy with docker-compose"
	@echo ""
	@echo "Maintenance:"
	@echo "  make test        - Run tests"
	@echo "  make lint        - Run code linting" 
	@echo "  make clean       - Clean temporary files"
	@echo "  make logs        - Show system logs"
	@echo "  make health      - Check system health"
	@echo ""
	@echo "Database:"
	@echo "  make db-init     - Initialize database"
	@echo "  make db-migrate  - Run database migrations"
	@echo "  make db-reset    - Reset database"

# Development commands
install:
	@echo "📦 Installing dependencies..."
	pip install --upgrade pip
	pip install -r requirements.txt
	@echo "✅ Dependencies installed"

dev:
	@echo "🔧 Starting development mode..."
	python scripts/start_system.py

quick:
	@echo "🚀 Starting quick setup..."
	python scripts/quick_start.py

web:
	@echo "🌐 Starting web server only..."
	python scripts/start_web.py

system:
	@echo "⚡ Starting full system..."
	python scripts/start_system.py

# Production commands
prod:
	@echo "🚀 Starting production mode..."
	ENVIRONMENT=production python scripts/start_system.py

docker:
	@echo "🐳 Building and running with Docker..."
	docker build -f deployment/Dockerfile -t autoboros-ai .
	docker run -p 8000:8000 --env-file .env autoboros-ai

deploy:
	@echo "🚢 Deploying with docker-compose..."
	docker-compose up -d
	@echo "✅ Deployment complete"
	@echo "🔗 Access: http://localhost"

# Testing commands
test:
	@echo "🧪 Running tests..."
	python -m pytest tests/ -v
	@echo "✅ Tests completed"

lint:
	@echo "🔍 Running code linting..."
	python -m flake8 --max-line-length=120 --ignore=E203,W503 .
	python -m black --check --diff .
	@echo "✅ Linting completed"

format:
	@echo "🎨 Formatting code..."
	python -m black .
	python -m isort .
	@echo "✅ Code formatted"

# Maintenance commands
clean:
	@echo "🧹 Cleaning temporary files..."
	find . -type f -name "*.pyc" -delete
	find . -type d -name "__pycache__" -exec rm -rf {} +
	find . -type f -name "*.log" -delete
	find . -type f -name ".coverage" -delete
	find . -type d -name ".pytest_cache" -exec rm -rf {} +
	find . -type d -name "*.egg-info" -exec rm -rf {} +
	@echo "✅ Cleanup completed"

logs:
	@echo "📋 Showing recent logs..."
	@if [ -f logs/startup.log ]; then tail -50 logs/startup.log; else echo "No startup logs found"; fi
	@if [ -f logs/system.log ]; then tail -50 logs/system.log; else echo "No system logs found"; fi

health:
	@echo "🏥 Checking system health..."
	@curl -s http://localhost:8000/api/health | python -m json.tool || echo "❌ System not responding"

status:
	@echo "📊 Getting system status..."
	@curl -s http://localhost:8000/api/status | python -m json.tool || echo "❌ System not responding"

# Database commands
db-init:
	@echo "🗄️  Initializing database..."
	@if command -v psql >/dev/null 2>&1; then \
		psql -h localhost -U autoboros -d autoboros -f deployment/init.sql; \
	else \
		echo "PostgreSQL client not found. Please install psql or run via Docker."; \
	fi

db-migrate:
	@echo "🔄 Running database migrations..."
	@echo "Database migrations would run here"

db-reset:
	@echo "⚠️  Resetting database..."
	@read -p "Are you sure? This will delete all data (y/N): " confirm && [ "$$confirm" = "y" ]
	@if command -v psql >/dev/null 2>&1; then \
		psql -h localhost -U autoboros -d autoboros -c "DROP SCHEMA IF EXISTS autoboros CASCADE; CREATE SCHEMA autoboros;"; \
		make db-init; \
	else \
		echo "PostgreSQL client not found."; \
	fi

# Docker development
docker-dev:
	@echo "🐳 Starting Docker development environment..."
	docker-compose -f docker-compose.yml -f docker-compose.dev.yml up

docker-logs:
	@echo "📋 Showing Docker logs..."
	docker-compose logs -f

docker-stop:
	@echo "🛑 Stopping Docker containers..."
	docker-compose down

docker-clean:
	@echo "🧹 Cleaning Docker resources..."
	docker-compose down -v
	docker system prune -f

# Monitoring commands
monitor:
	@echo "📈 Opening monitoring dashboards..."
	@echo "Grafana: http://localhost:3000 (admin/autoboros123)"
	@echo "Prometheus: http://localhost:9090"
	@echo "Kibana: http://localhost:5601"

# Backup commands
backup:
	@echo "💾 Creating system backup..."
	@mkdir -p backups
	@tar -czf backups/autoboros-backup-$(shell date +%Y%m%d_%H%M%S).tar.gz \
		--exclude='*.log' --exclude='__pycache__' --exclude='*.pyc' \
		--exclude='.git' --exclude='backups' .
	@echo "✅ Backup created in backups/"

# Security commands
security-check:
	@echo "🔒 Running security checks..."
	python -m safety check
	python -m bandit -r . -x tests/
	@echo "✅ Security checks completed"

# Performance commands
benchmark:
	@echo "⚡ Running performance benchmarks..."
	@echo "Benchmark results would appear here"

# Setup commands for new installations
setup:
	@echo "🛠️  Setting up AutoBoros.ai..."
	make install
	@if [ ! -f .env ]; then cp .env.example .env; echo "📝 Created .env file"; fi
	@mkdir -p logs data config web/static web/templates
	@echo "✅ Setup completed"
	@echo "💡 Run 'make quick' to start the system"

# Update commands
update:
	@echo "🔄 Updating AutoBoros.ai..."
	git pull origin main
	make install
	@echo "✅ Update completed"

# Environment-specific commands
env-dev:
	@echo "ENVIRONMENT=development" > .env.local
	@echo "DEBUG=true" >> .env.local
	@echo "AUTO_RELOAD=true" >> .env.local
	@echo "🔧 Development environment configured"

env-prod:
	@echo "ENVIRONMENT=production" > .env.local
	@echo "DEBUG=false" >> .env.local
	@echo "WORKERS=4" >> .env.local
	@echo "🚀 Production environment configured"

# Quick shortcuts
start: quick
run: dev
serve: web
up: deploy
down: docker-stop
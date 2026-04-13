.PHONY: help install setup start stop clean test lint docker-up docker-down docker-logs

help:
	@echo "QA Security Platform - Available Commands"
	@echo ""
	@echo "Setup & Installation:"
	@echo "  make install         - Install all dependencies"
	@echo "  make setup           - Setup database and initial data"
	@echo ""
	@echo "Development:"
	@echo "  make start           - Start all services"
	@echo "  make start-backend   - Start only backend (FastAPI)"
	@echo "  make start-frontend  - Start only frontend (Next.js)"
	@echo "  make stop            - Stop all services"
	@echo ""
	@echo "Docker:"
	@echo "  make docker-up       - Start Docker containers"
	@echo "  make docker-down     - Stop Docker containers"
	@echo "  make docker-logs     - Show Docker logs"
	@echo "  make docker-clean    - Clean Docker volumes"
	@echo ""
	@echo "Testing & Quality:"
	@echo "  make test            - Run tests"
	@echo "  make lint            - Run linters"
	@echo "  make format          - Format code"
	@echo ""
	@echo "Database:"
	@echo "  make migrate         - Run database migrations"
	@echo "  make seed            - Seed database with test data"
	@echo ""
	@echo "Cleaning:"
	@echo "  make clean           - Clean all build artifacts"
	@echo "  make clean-db        - Clean database (keep tables)"
	@echo ""

# Installation
install:
	@echo "Installing dependencies..."
	npm install
	cd backend && pip install -e . && cd ..
	@echo "✓ Dependencies installed"

setup:
	@echo "Setting up application..."
	docker-compose up -d
	@echo "Waiting for PostgreSQL..."
	sleep 5
	cd backend && python3 scripts/setup-db.py && cd ..
	@echo "✓ Application setup complete"

# Development
start: docker-up
	@echo "Starting all services..."
	@echo "Backend: http://localhost:8000"
	@echo "Frontend: http://localhost:3000"
	@echo "API Docs: http://localhost:8000/docs"
	@echo ""
	@echo "Starting backend..."
	cd backend && uvicorn main:app --reload --host 0.0.0.0 --port 8000 &
	@sleep 2
	@echo "Starting frontend..."
	npm run dev &
	@wait

start-backend:
	@echo "Starting backend (FastAPI)..."
	cd backend && uvicorn main:app --reload --host 0.0.0.0 --port 8000

start-frontend:
	@echo "Starting frontend (Next.js)..."
	npm run dev

stop:
	@echo "Stopping all services..."
	pkill -f "uvicorn main:app" || true
	pkill -f "next dev" || true
	@echo "✓ All services stopped"

# Docker
docker-up:
	@echo "Starting Docker containers..."
	docker-compose up -d
	@echo "✓ Docker containers started"
	@echo "  PostgreSQL: localhost:5432"
	@echo "  ZAP: http://localhost:8080"
	@echo "  Locust: http://localhost:8089"

docker-down:
	@echo "Stopping Docker containers..."
	docker-compose down
	@echo "✓ Docker containers stopped"

docker-logs:
	docker-compose logs -f

docker-clean:
	@echo "Removing Docker volumes..."
	docker-compose down -v
	@echo "✓ Docker volumes removed"

# Testing
test:
	@echo "Running tests..."
	cd backend && pytest && cd ..
	@echo "✓ Tests passed"

lint:
	@echo "Running linters..."
	@echo "Backend:"
	cd backend && pylint app/ && cd ..
	@echo "Frontend:"
	npx eslint .
	@echo "✓ Linting complete"

format:
	@echo "Formatting code..."
	@echo "Backend:"
	cd backend && black app/ && cd ..
	@echo "Frontend:"
	npx prettier --write .
	@echo "✓ Code formatted"

# Database
migrate:
	@echo "Running migrations..."
	cd backend && alembic upgrade head && cd ..
	@echo "✓ Migrations applied"

seed:
	@echo "Seeding database..."
	cd backend && python3 scripts/setup-db.py && cd ..
	@echo "✓ Database seeded"

clean-db:
	@echo "Cleaning database..."
	docker exec qa_security_db psql -U postgres -d qa_security_db -c "TRUNCATE users, projects, credentials, scan_results, scan_sessions, audit_logs CASCADE;"
	@echo "✓ Database cleaned"

# Cleaning
clean:
	@echo "Cleaning build artifacts..."
	find . -type d -name "__pycache__" -exec rm -rf {} + || true
	find . -type f -name "*.pyc" -delete || true
	rm -rf .next build dist *.egg-info || true
	@echo "✓ Cleaned"

# Development helpers
db-shell:
	docker exec -it qa_security_db psql -U postgres -d qa_security_db

zap-shell:
	docker exec -it qa_security_zap /bin/bash

logs-backend:
	@tail -f backend/logs/*.log

logs-frontend:
	@echo "Frontend logs would appear here"

# CI/CD
build:
	@echo "Building application..."
	npm run build
	@echo "✓ Build complete"

test-ci:
	@echo "Running CI tests..."
	cd backend && pytest --cov && cd ..
	npm run test
	@echo "✓ CI tests passed"

.DEFAULT_GOAL := help

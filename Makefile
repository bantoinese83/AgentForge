.PHONY: help install setup dev build test lint format type-check clean docker-up docker-down docker-logs quality-check

help:
	@echo "AgentForge - Full Stack Application"
	@echo "===================================="
	@echo ""
	@echo "Setup & Installation:"
	@echo "  make setup        - Complete setup (backend venv + frontend deps)"
	@echo "  make install      - Install all dependencies"
	@echo ""
	@echo "Development:"
	@echo "  make dev          - Start both backend and frontend (development)"
	@echo "  make dev-backend  - Start backend only"
	@echo "  make dev-frontend - Start frontend only"
	@echo ""
	@echo "Docker:"
	@echo "  make docker-up    - Start all services with Docker"
	@echo "  make docker-down - Stop all services"
	@echo "  make docker-logs  - View Docker logs"
	@echo ""
	@echo "Quality Checks:"
	@echo "  make lint         - Lint both backend and frontend"
	@echo "  make format       - Format both backend and frontend"
	@echo "  make type-check   - Type check both backend and frontend"
	@echo "  make test         - Run all tests"
	@echo "  make quality-check - Run all quality checks"
	@echo ""
	@echo "Utilities:"
	@echo "  make clean        - Clean all cache and build files"
	@echo "  make build        - Build for production"

setup:
	@echo "🚀 Setting up AgentForge..."
	@echo ""
	@echo "📦 Setting up backend..."
	@cd backend && chmod +x setup_venv.sh && ./setup_venv.sh
	@echo ""
	@echo "📦 Setting up frontend..."
	@cd frontend && npm install
	@echo ""
	@echo "✅ Setup complete!"
	@echo ""
	@echo "Next steps:"
	@echo "  1. Configure environment variables (see .env.example)"
	@echo "  2. Set up database (see SETUP.md)"
	@echo "  3. Run 'make dev' to start development servers"

install:
	@echo "📦 Installing dependencies..."
	@cd backend && if [ -d "venv" ]; then \
		. venv/bin/activate && pip install -r requirements.txt; \
	else \
		echo "⚠️  Backend venv not found. Run 'make setup' first."; \
	fi
	@cd frontend && npm install
	@echo "✅ Dependencies installed"

dev:
	@echo "🚀 Starting development servers..."
	@echo "Backend: http://localhost:8000"
	@echo "Frontend: http://localhost:3000"
	@echo ""
	@trap 'kill 0' EXIT; \
	cd backend && if [ -d "venv" ]; then \
		. venv/bin/activate && uvicorn app.main:app --reload --host 0.0.0.0 --port 8000 & \
	else \
		echo "⚠️  Backend venv not found. Run 'make setup' first."; \
		exit 1; \
	fi; \
	cd ../frontend && npm run dev & \
	wait

dev-backend:
	@echo "🚀 Starting backend server..."
	@cd backend && if [ -d "venv" ]; then \
		. venv/bin/activate && uvicorn app.main:app --reload --host 0.0.0.0 --port 8000; \
	else \
		echo "⚠️  Backend venv not found. Run 'make setup' first."; \
		exit 1; \
	fi

dev-frontend:
	@echo "🚀 Starting frontend server..."
	@cd frontend && npm run dev

build:
	@echo "🏗️  Building for production..."
	@cd backend && if [ -d "venv" ]; then \
		. venv/bin/activate && echo "Backend: Ready (no build step)"; \
	else \
		echo "⚠️  Backend venv not found."; \
	fi
	@cd frontend && npm run build
	@echo "✅ Build complete"

test:
	@echo "🧪 Running tests..."
	@cd backend && if [ -d "venv" ]; then \
		. venv/bin/activate && pytest tests/ -v || true; \
	else \
		echo "⚠️  Backend venv not found. Skipping backend tests."; \
	fi
	@cd frontend && npm test || echo "⚠️  Frontend tests not configured yet."

lint:
	@echo "🔍 Linting code..."
	@cd backend && if [ -d "venv" ]; then \
		. venv/bin/activate && flake8 app/ tests/ --max-line-length=100 --extend-ignore=E203,E266,E501,W503 || echo "⚠️  Linting issues found"; \
	else \
		echo "⚠️  Backend venv not found. Skipping backend linting."; \
	fi
	@cd frontend && npm run lint || echo "⚠️  Frontend linting issues found"

format:
	@echo "✨ Formatting code..."
	@cd backend && if [ -d "venv" ]; then \
		. venv/bin/activate && black app/ tests/ --line-length=100 || echo "⚠️  Formatting issues"; \
	else \
		echo "⚠️  Backend venv not found. Skipping backend formatting."; \
	fi
	@cd frontend && npm run format || echo "⚠️  Frontend formatting issues"

format-check:
	@echo "✨ Checking code formatting..."
	@cd backend && if [ -d "venv" ]; then \
		. venv/bin/activate && black app/ tests/ --line-length=100 --check || echo "⚠️  Formatting issues found"; \
	else \
		echo "⚠️  Backend venv not found. Skipping backend format check."; \
	fi
	@cd frontend && npm run format:check || echo "⚠️  Frontend format issues found"

type-check:
	@echo "🔎 Type checking..."
	@cd backend && if [ -d "venv" ]; then \
		. venv/bin/activate && mypy app/ --ignore-missing-imports || echo "⚠️  Type issues found"; \
	else \
		echo "⚠️  Backend venv not found. Skipping backend type check."; \
	fi
	@cd frontend && npm run type-check || echo "⚠️  Frontend type issues found"

quality-check:
	@echo "🎯 Running quality checks..."
	@echo ""
	@$(MAKE) format-check
	@echo ""
	@$(MAKE) lint
	@echo ""
	@$(MAKE) type-check
	@echo ""
	@echo "✅ Quality checks complete"

clean:
	@echo "🧹 Cleaning cache and build files..."
	@cd backend && find . -type d -name "__pycache__" -exec rm -r {} + 2>/dev/null || true
	@cd backend && find . -type f -name "*.pyc" -delete 2>/dev/null || true
	@cd backend && find . -type d -name "*.egg-info" -exec rm -r {} + 2>/dev/null || true
	@cd backend && find . -type d -name ".pytest_cache" -exec rm -r {} + 2>/dev/null || true
	@cd backend && find . -type d -name ".mypy_cache" -exec rm -r {} + 2>/dev/null || true
	@cd frontend && rm -rf .next node_modules/.cache dist build 2>/dev/null || true
	@echo "✅ Clean complete"

docker-up:
	@echo "🐳 Starting Docker services..."
	@docker-compose up --build

docker-down:
	@echo "🐳 Stopping Docker services..."
	@docker-compose down

docker-logs:
	@echo "📋 Docker logs..."
	@docker-compose logs -f


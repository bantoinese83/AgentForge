.PHONY: help install dev test lint format type-check clean run

help:
	@echo "AgentForge Backend - Available commands:"
	@echo "  make install    - Install dependencies"
	@echo "  make dev        - Install dev dependencies"
	@echo "  make test       - Run tests"
	@echo "  make lint       - Run linters (flake8)"
	@echo "  make format     - Format code (black)"
	@echo "  make type-check - Run type checker (mypy)"
	@echo "  make clean      - Clean cache files"
	@echo "  make run        - Run development server"

install:
	pip install -r requirements.txt

dev:
	pip install -r requirements.txt
	pip install black flake8 mypy pytest pytest-asyncio pytest-cov

test:
	pytest tests/ -v --cov=app --cov-report=term-missing

lint:
	flake8 app/ tests/ --max-line-length=100 --extend-ignore=E203,E266,E501,W503

format:
	black app/ tests/ --line-length=100

format-check:
	black app/ tests/ --line-length=100 --check

type-check:
	mypy app/ --ignore-missing-imports

clean:
	find . -type d -name "__pycache__" -exec rm -r {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete
	find . -type d -name "*.egg-info" -exec rm -r {} + 2>/dev/null || true
	find . -type d -name ".pytest_cache" -exec rm -r {} + 2>/dev/null || true
	find . -type d -name ".mypy_cache" -exec rm -r {} + 2>/dev/null || true

run:
	uvicorn app.main:app --reload --host 0.0.0.0 --port 8000


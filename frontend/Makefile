.PHONY: help install dev build lint format type-check check clean

help:
	@echo "AgentForge Frontend - Available commands:"
	@echo "  make install    - Install dependencies"
	@echo "  make dev        - Run development server"
	@echo "  make build      - Build for production"
	@echo "  make lint       - Run linter (ESLint)"
	@echo "  make format     - Format code (Prettier)"
	@echo "  make type-check - Run type checker (TypeScript)"
	@echo "  make check      - Run all checks"
	@echo "  make clean      - Clean build files"

install:
	npm install

dev:
	npm run dev

build:
	npm run build

lint:
	npm run lint

lint-fix:
	npm run lint:fix

format:
	npm run format

format-check:
	npm run format:check

type-check:
	npm run type-check

check:
	npm run check

clean:
	rm -rf .next
	rm -rf node_modules/.cache
	rm -rf dist
	rm -rf build


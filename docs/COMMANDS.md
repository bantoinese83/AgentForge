# AgentForge - Command Reference

All commands can be run from the **project root**. No need to `cd` into subdirectories!

## 🚀 Quick Commands

```bash
make setup          # Complete setup (first time)
make dev            # Start development servers
make help           # Show all available commands
```

## 📦 Setup & Installation

```bash
make setup          # Complete setup (backend venv + frontend deps)
make install        # Install all dependencies
```

## 🛠️ Development

```bash
make dev            # Start both backend and frontend
make dev-backend    # Start backend only (port 8000)
make dev-frontend   # Start frontend only (port 3000)
```

## 🐳 Docker

```bash
make docker-up      # Start all services with Docker
make docker-down    # Stop all Docker services
make docker-logs    # View Docker logs (follow mode)
```

## ✅ Quality Checks

```bash
make lint           # Lint both backend and frontend
make format         # Format code (Black + Prettier)
make format-check   # Check formatting without changes
make type-check     # Type check (MyPy + TypeScript)
make test           # Run all tests
make quality-check  # Run all quality checks
```

## 🧹 Utilities

```bash
make clean          # Clean all cache and build files
make build          # Build for production
make help           # Show help message
```

## 📋 Using npm (Alternative)

All commands are also available via npm:

```bash
npm run setup
npm run dev
npm run dev:backend
npm run dev:frontend
npm run lint
npm run format
npm run type-check
npm run quality-check
npm run clean
npm run docker:up
npm run docker:down
```

## 💡 Tips

1. **First time setup**: Run `make setup` once
2. **Daily development**: Just run `make dev`
3. **Before committing**: Run `make quality-check`
4. **Docker alternative**: Use `make docker-up` if you prefer containers

## 🔍 What Each Command Does

- `make setup` - Creates backend venv, installs all dependencies
- `make dev` - Starts both servers concurrently (Ctrl+C to stop)
- `make lint` - Runs Flake8 (backend) + ESLint (frontend)
- `make format` - Runs Black (backend) + Prettier (frontend)
- `make quality-check` - Runs format-check, lint, and type-check

## 📚 Related Documentation

- [Setup Guide](./SETUP.md) - Detailed setup instructions
- [Quick Start](../QUICK_START.md) - Quick start guide
- [Root Commands](./ROOT_COMMANDS.md) - Root-level approach


# AgentForge - Root-Level Commands

**Everything runs from the project root!** No need to `cd` into subdirectories.

## 🎯 The Modern Approach

All commands are available from the root using:
- **`make`** (recommended)
- **`npm run`** (alternative)
- **Scripts** (`./scripts/*.sh`)

## 🚀 Quick Start (3 Commands)

```bash
# 1. Setup (one time)
make setup

# 2. Configure .env files (see docs/SETUP.md)

# 3. Start development
make dev
```

**That's it!** Your app is running.

## 📋 All Available Commands

### Setup & Installation
```bash
make setup          # Complete setup (backend venv + frontend deps)
make install        # Install all dependencies
```

### Development
```bash
make dev            # Start both backend and frontend
make dev-backend    # Start backend only
make dev-frontend   # Start frontend only
```

### Quality Checks
```bash
make lint           # Lint both backend and frontend
make format         # Format code (Black + Prettier)
make format-check   # Check formatting
make type-check     # Type check (MyPy + TypeScript)
make test           # Run all tests
make quality-check  # Run all quality checks
```

### Docker
```bash
make docker-up      # Start all services
make docker-down    # Stop all services
make docker-logs    # View logs
```

### Utilities
```bash
make clean          # Clean cache files
make build          # Build for production
make help           # Show all commands
```

## 🎨 Using npm (Alternative)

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

## 📁 Project Structure

```
agent-forge/
├── Makefile           # Root-level orchestration
├── package.json       # npm scripts
├── scripts/           # Helper scripts
│   ├── setup.sh      # Complete setup
│   └── dev.sh        # Development server
├── backend/           # FastAPI backend
├── frontend/          # Next.js frontend
└── logs/              # Log files (auto-created)
```

## 💡 Benefits

✅ **Single command** to start everything  
✅ **No directory navigation** needed  
✅ **Consistent interface** across all commands  
✅ **Modern workflow** with Make/npm  
✅ **Easy onboarding** for new developers  

## 🔍 How It Works

The root `Makefile` orchestrates commands:
- Runs backend commands in `backend/` directory
- Runs frontend commands in `frontend/` directory
- Handles virtual environment activation automatically
- Provides consistent interface

## 📚 See Also

- [COMMANDS.md](./COMMANDS.md) - Detailed command reference
- [QUICK_START.md](../QUICK_START.md) - Quick start guide
- [SETUP.md](./SETUP.md) - Detailed setup instructions


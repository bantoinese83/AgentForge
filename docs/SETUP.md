# AgentForge Setup Guide

Complete setup instructions for development environment.

## Prerequisites

- Python 3.11+
- Node.js 18+
- Docker & Docker Compose (optional)
- Git

## Backend Setup

### 1. Create Virtual Environment

```bash
cd backend
chmod +x setup_venv.sh
./setup_venv.sh
```

Or manually:

```bash
cd backend
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install --upgrade pip
pip install -r requirements.txt
```

### 2. Environment Variables

Create `backend/.env`:

```env
OPENAI_API_KEY=your_key
ANTHROPIC_API_KEY=your_key
PINECONE_API_KEY=your_key
PINECONE_ENV=your_env
SUPABASE_URL=your_url
SUPABASE_KEY=your_key
SUPABASE_SERVICE_KEY=your_service_key
STRIPE_SECRET_KEY=your_key
FRONTEND_URL=http://localhost:3000
BACKEND_URL=http://localhost:8000
ENVIRONMENT=development
LOG_LEVEL=INFO
SECRET_KEY=your-secret-key
```

### 3. Database Setup

1. Create Supabase project
2. Run `backend/supabase_schema.sql` in SQL Editor
3. Verify tables are created

### 4. Development Tools

Install development dependencies:

```bash
source venv/bin/activate
pip install black flake8 mypy pytest pytest-asyncio pytest-cov
```

### 5. Run Backend

```bash
source venv/bin/activate
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Or use Make:

```bash
make run
```

## Frontend Setup

### 1. Install Dependencies

```bash
cd frontend
npm install
```

### 2. Environment Variables

Create `frontend/.env.local`:

```env
NEXT_PUBLIC_API_URL=http://localhost:8000
NEXT_PUBLIC_SUPABASE_URL=your_url
NEXT_PUBLIC_SUPABASE_ANON_KEY=your_key
NEXT_PUBLIC_STRIPE_PUBLISHABLE_KEY=your_key
```

### 3. Run Frontend

```bash
npm run dev
```

Or use Make:

```bash
make dev
```

## Quality Checks

### Backend

```bash
cd backend
source venv/bin/activate

# Format code
make format

# Check formatting
make format-check

# Lint
make lint

# Type check
make type-check

# Run tests
make test

# Run all checks
python scripts/quality_check.py
```

### Frontend

```bash
cd frontend

# Format code
make format

# Check formatting
make format-check

# Lint
make lint

# Type check
make type-check

# Run all checks
make check
```

## Docker Setup (Alternative)

```bash
# Build and start all services
docker-compose up --build

# Stop services
docker-compose down

# View logs
docker-compose logs -f backend
docker-compose logs -f frontend
```

## Verification

1. **Backend Health Check**
   ```bash
   curl http://localhost:8000/health
   ```

2. **Frontend**
   - Open http://localhost:3000
   - Should see landing page

3. **API Documentation**
   - Open http://localhost:8000/docs
   - Should see Swagger UI

## Troubleshooting

### Backend Issues

**Import errors:**
```bash
# Ensure virtual environment is activated
source venv/bin/activate
# Reinstall dependencies
pip install -r requirements.txt
```

**Database connection errors:**
- Verify Supabase credentials in `.env`
- Check network connectivity
- Verify schema is applied

### Frontend Issues

**Build errors:**
```bash
# Clear cache and reinstall
rm -rf node_modules .next
npm install
```

**API connection errors:**
- Verify `NEXT_PUBLIC_API_URL` in `.env.local`
- Check backend is running
- Check CORS settings

## Development Workflow

1. **Activate virtual environment** (backend)
   ```bash
   cd backend
   source venv/bin/activate
   ```

2. **Make changes** to code

3. **Run quality checks**
   ```bash
   # Backend
   make format && make lint && make type-check && make test
   
   # Frontend
   make format && make lint && make type-check
   ```

4. **Test locally**
   - Backend: http://localhost:8000
   - Frontend: http://localhost:3000

5. **Commit changes**
   ```bash
   git add .
   git commit -m "Description"
   ```

## IDE Setup

### VS Code

**Backend:**
- Install Python extension
- Set Python interpreter to `backend/venv/bin/python`
- Install Black Formatter extension
- Install Pylance extension

**Frontend:**
- Install ESLint extension
- Install Prettier extension
- Install TypeScript extension

### Recommended Settings

`.vscode/settings.json`:
```json
{
  "python.defaultInterpreterPath": "${workspaceFolder}/backend/venv/bin/python",
  "python.formatting.provider": "black",
  "python.linting.enabled": true,
  "python.linting.flake8Enabled": true,
  "editor.formatOnSave": true,
  "[python]": {
    "editor.defaultFormatter": "ms-python.black-formatter"
  },
  "[typescript]": {
    "editor.defaultFormatter": "esbenp.prettier-vscode"
  },
  "[typescriptreact]": {
    "editor.defaultFormatter": "esbenp.prettier-vscode"
  }
}
```

## Next Steps

- Read [README.md](../README.md) for project overview
- Read [ARCHITECTURE.md](./ARCHITECTURE.md) for system design
- Read [DEPLOYMENT.md](./DEPLOYMENT.md) for production deployment
- See [QUICK_START.md](../QUICK_START.md) for quick reference


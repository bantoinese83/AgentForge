# Contributing to AgentForge

Thank you for your interest in contributing to AgentForge!

## Development Setup

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd agent-forge
   ```

2. **Set up environment variables**
   ```bash
   cp .env.example .env
   # Edit .env with your API keys
   ```

3. **Start development servers**
   ```bash
   # Backend
   cd backend
   pip install -r requirements.txt
   uvicorn app.main:app --reload

   # Frontend (new terminal)
   cd frontend
   npm install
   npm run dev
   ```

## Code Style

### Python (Backend)
- Follow PEP 8
- Use Black for formatting (line length: 100)
- Use type hints
- Write docstrings for functions/classes

### TypeScript/React (Frontend)
- Use TypeScript strict mode
- Follow React best practices
- Use functional components with hooks
- Use Tailwind CSS for styling

## Testing

### Backend Tests
```bash
cd backend
pytest tests/ -v
```

### Frontend Tests
```bash
cd frontend
npm test
```

## Pull Request Process

1. Create a feature branch
2. Make your changes
3. Write/update tests
4. Ensure all tests pass
5. Update documentation if needed
6. Submit PR with clear description

## Project Structure

- `backend/`: FastAPI backend
- `frontend/`: Next.js frontend
- `docs/`: Additional documentation
- `tests/`: Test files

## Questions?

Open an issue for questions or discussions.


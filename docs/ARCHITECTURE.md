# AgentForge Architecture

## System Overview

AgentForge is a full-stack B2B SaaS application that transforms customer support chat logs into production-ready AI agents using multi-agent LLM workflows.

## Architecture Diagram

```
┌─────────────────┐
│   Next.js 15    │  Frontend (React, TypeScript, Tailwind)
│   Frontend      │  Port: 3000
└────────┬────────┘
         │ HTTP/REST
         │
┌────────▼────────┐
│   FastAPI       │  Backend API
│   Backend       │  Port: 8000
└────────┬────────┘
         │
    ┌────┴────┬──────────┬──────────┐
    │         │          │          │
┌───▼───┐ ┌──▼───┐  ┌────▼────┐ ┌───▼────┐
│Supabase│ │OpenAI│  │Anthropic│ │Pinecone│
│Postgres│ │ API  │  │   API   │ │VectorDB│
└────────┘ └──────┘  └─────────┘ └────────┘
```

## Component Details

### Frontend (Next.js 15)

**Location**: `frontend/`

**Technologies**:
- Next.js 15 (App Router)
- React 18
- TypeScript
- Tailwind CSS
- Axios for API calls

**Key Features**:
- File upload interface
- Real-time analysis status
- Results visualization
- Responsive design

### Backend (FastAPI)

**Location**: `backend/app/`

**Structure**:
```
app/
├── api/              # API routes
│   └── routers/     # Route handlers
├── agents/           # LangGraph agents
│   ├── graph.py     # Multi-agent workflow
│   └── tools.py     # Agent tools
├── core/             # Core functionality
│   ├── config.py     # Configuration
│   ├── models.py     # Pydantic models
│   ├── logging_config.py  # Structured logging
│   └── exceptions.py # Custom exceptions
├── db/               # Database
│   └── session.py    # Supabase client
├── services/         # Business logic
│   ├── analysis_service.py
│   └── chat_log_service.py
└── utils/            # Utilities
    ├── file_parser.py
    ├── validators.py
    └── rate_limiter.py
```

**Key Features**:
- RESTful API
- Structured logging
- Error handling
- Rate limiting
- File upload handling
- Multi-agent workflow

### Multi-Agent System (LangGraph)

**Workflow**:
```
START → Analyzer → Generator → Validator → END
```

**Agents**:
1. **Analyzer**: Extracts sentiment, intent, topics from chat logs
2. **Generator**: Creates agents, microsites, outreach sequences
3. **Validator**: Validates generated content

**Tools**:
- `extract_sentiment_and_intent`: Chat analysis
- `generate_support_prompt`: Agent prompt generation
- `create_microsite_content`: Microsite generation
- `generate_outreach_sequence`: Email sequence generation
- `crm_lookup`: CRM integration (mock)
- `kb_search`: Knowledge base search (mock)
- `ticket_create`: Ticket creation (mock)

### Database (Supabase PostgreSQL)

**Tables**:
- `teams`: Team/organization data
- `chat_logs`: Uploaded chat logs
- `analyses`: Analysis results
- `agents`: Generated agents
- `microsites`: Microsite content
- `outreach_sequences`: Email sequences
- `agent_metrics`: Performance metrics

**Features**:
- Row Level Security (RLS)
- Automatic backups
- Real-time subscriptions (optional)

### External Services

**OpenAI/Anthropic**:
- LLM inference for analysis
- Agent generation
- Content creation

**Pinecone** (Optional):
- Vector embeddings for chat logs
- Semantic search
- Similarity matching

**Stripe**:
- Payment processing
- Subscription management
- Usage-based billing

## Data Flow

### Chat Log Analysis Flow

```
1. User uploads file → Frontend
2. Frontend → Backend API (/chat-logs/upload)
3. Backend parses file → Stores in Supabase
4. User triggers analysis → Backend API (/analyses/)
5. Backend → LangGraph workflow
   a. Analyzer agent extracts insights
   b. Generator agent creates content
   c. Validator agent validates
6. Results stored in Supabase
7. Frontend displays results
```

## Security

### Authentication
- Supabase Auth (JWT tokens)
- API key authentication (for MVP)
- Row-level security policies

### Authorization
- Team-based access control
- Resource ownership validation
- Rate limiting per user

### Data Protection
- File size limits
- File type validation
- Input sanitization
- SQL injection prevention (Supabase)
- XSS prevention (React)

## Scalability

### Horizontal Scaling
- Stateless backend (can run multiple instances)
- Load balancer for distribution
- Shared database (Supabase)
- Shared file storage

### Vertical Scaling
- Increase container resources
- Optimize database queries
- Cache frequently accessed data

### Performance Optimizations
- Async/await for I/O operations
- Connection pooling (Supabase)
- File streaming for large uploads
- Pagination for list endpoints

## Monitoring & Observability

### Logging
- Structured JSON logs
- Request/response logging
- Error tracking
- Performance metrics

### Health Checks
- `/health`: Basic health
- `/health/ready`: Dependency checks
- `/health/live`: Liveness check

### Metrics (Future)
- Prometheus metrics
- LangSmith integration
- Cost tracking
- Usage analytics

## Deployment

### Development
- Docker Compose
- Local services
- Hot reload

### Production
- Vercel (Frontend)
- Railway/Render (Backend)
- Supabase (Database)
- Docker containers

## Future Enhancements

1. **Real-time Updates**: WebSocket for analysis progress
2. **Caching**: Redis for frequently accessed data
3. **Queue System**: Celery/RQ for background jobs
4. **CDN**: CloudFlare for static assets
5. **Monitoring**: Datadog/New Relic integration
6. **CI/CD**: GitHub Actions for automated deployment


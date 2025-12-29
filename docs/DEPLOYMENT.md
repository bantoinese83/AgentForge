# AgentForge Deployment Guide

## Prerequisites

- Docker and Docker Compose installed
- Supabase account and project
- OpenAI or Anthropic API key
- Pinecone account (optional, for vector search)
- Stripe account (for billing)

## Quick Start

### 1. Clone and Setup

```bash
git clone <repository-url>
cd agent-forge
```

### 2. Environment Variables

Copy the example environment file:

```bash
cp .env.example .env
```

Edit `.env` and fill in all required values:

```env
# API Keys
OPENAI_API_KEY=sk-...
ANTHROPIC_API_KEY=sk-ant-...
PINECONE_API_KEY=...
PINECONE_ENV=us-east1-gcp

# Supabase
SUPABASE_URL=https://xxx.supabase.co
SUPABASE_KEY=eyJhbGc...
SUPABASE_SERVICE_KEY=eyJhbGc...

# Stripe
STRIPE_SECRET_KEY=sk_test_...
STRIPE_PUBLISHABLE_KEY=pk_test_...
```

### 3. Database Setup

1. Go to your Supabase project SQL editor
2. Run the schema from `backend/supabase_schema.sql`
3. This creates all necessary tables and indexes

### 4. Start Services

```bash
docker-compose up --build
```

This will:
- Build and start the backend (port 8000)
- Build and start the frontend (port 3000)
- Set up volumes for file uploads

### 5. Verify

- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/docs
- Health Check: http://localhost:8000/health

## Production Deployment

### Option 1: Vercel (Frontend) + Railway/Render (Backend)

#### Frontend on Vercel

1. Push code to GitHub
2. Import project in Vercel
3. Set environment variables in Vercel dashboard
4. Deploy

#### Backend on Railway/Render

1. Connect GitHub repository
2. Set build command: `cd backend && pip install -r requirements.txt`
3. Set start command: `cd backend && uvicorn app.main:app --host 0.0.0.0 --port $PORT`
4. Add all environment variables
5. Deploy

### Option 2: Docker on VPS

1. Set up a VPS (DigitalOcean, AWS EC2, etc.)
2. Install Docker and Docker Compose
3. Clone repository
4. Set environment variables
5. Run `docker-compose -f docker-compose.prod.yml up -d`

### Option 3: Kubernetes

See `k8s/` directory for Kubernetes manifests (create if needed).

## Environment-Specific Configs

### Development

```env
ENVIRONMENT=development
LOG_LEVEL=DEBUG
FRONTEND_URL=http://localhost:3000
BACKEND_URL=http://localhost:8000
```

### Production

```env
ENVIRONMENT=production
LOG_LEVEL=INFO
FRONTEND_URL=https://yourdomain.com
BACKEND_URL=https://api.yourdomain.com
SECRET_KEY=<strong-random-secret>
```

## Monitoring

### Health Checks

- `/health` - Basic health check
- `/health/ready` - Readiness check (checks dependencies)
- `/health/live` - Liveness check

### Logging

Logs are structured JSON in production. View with:

```bash
docker-compose logs -f backend
```

### Metrics

Prometheus metrics available at `/metrics` (if enabled).

## Troubleshooting

### Backend won't start

1. Check environment variables: `docker-compose config`
2. Check logs: `docker-compose logs backend`
3. Verify database connection
4. Check API keys are valid

### Frontend can't connect to backend

1. Verify `NEXT_PUBLIC_API_URL` is correct
2. Check CORS settings in backend
3. Verify backend is running: `curl http://localhost:8000/health`

### Database errors

1. Verify Supabase connection
2. Check schema is applied: `backend/supabase_schema.sql`
3. Verify RLS policies allow access

### File upload issues

1. Check upload directory exists: `backend/uploads`
2. Verify file size limits in config
3. Check disk space

## Scaling

### Horizontal Scaling

- Use load balancer (nginx, Traefik)
- Multiple backend instances
- Shared database (Supabase)
- Shared file storage (S3, Supabase Storage)

### Vertical Scaling

- Increase Docker resources
- Use more powerful VPS
- Optimize database queries

## Security Checklist

- [ ] Change `SECRET_KEY` in production
- [ ] Use HTTPS in production
- [ ] Enable Supabase RLS policies
- [ ] Set up rate limiting
- [ ] Configure CORS properly
- [ ] Use environment variables for secrets
- [ ] Enable Stripe webhook signature verification
- [ ] Set up monitoring and alerts
- [ ] Regular security updates

## Backup Strategy

1. **Database**: Supabase automatic backups
2. **Files**: Backup `backend/uploads` directory
3. **Config**: Version control environment variables (securely)

## Support

For issues, check:
- Logs: `docker-compose logs`
- Health endpoints
- Supabase dashboard
- API documentation: `/docs`


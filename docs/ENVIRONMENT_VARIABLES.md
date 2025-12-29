# Environment Variables Reference

Complete reference for all environment variables used in AgentForge.

## 🔐 Backend Environment Variables (Railway)

### Required Variables

```bash
# Supabase
SUPABASE_URL=https://blyybbqzgiuqbihmrbsk.supabase.co
SUPABASE_KEY=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
SUPABASE_SERVICE_KEY=your_service_role_key_here

# API Keys (at least one required)
OPENAI_API_KEY=sk-...
# OR
ANTHROPIC_API_KEY=sk-ant-...

# Security
SECRET_KEY=your_strong_secret_key_minimum_32_characters
ALGORITHM=HS256

# Environment
ENVIRONMENT=production
LOG_LEVEL=INFO

# Application URLs
FRONTEND_URL=https://your-app.vercel.app
BACKEND_URL=https://your-backend.railway.app
```

### Optional Variables

```bash
# Pinecone (for vector search)
PINECONE_API_KEY=your_pinecone_key
PINECONE_ENV=your_environment
PINECONE_INDEX_NAME=agentforge

# Stripe (for payments)
STRIPE_SECRET_KEY=sk_live_...
STRIPE_PUBLISHABLE_KEY=pk_live_...
STRIPE_WEBHOOK_SECRET=whsec_...

# File Upload
MAX_UPLOAD_SIZE=10485760
ALLOWED_FILE_TYPES=.txt,.csv,.json,.pdf
UPLOAD_DIR=./uploads

# Rate Limiting
RATE_LIMIT_PER_MINUTE=60
RATE_LIMIT_PER_HOUR=1000

# Agent Configuration
DEFAULT_MODEL=gpt-4o-mini
FALLBACK_MODEL=claude-3-haiku-20240307
MAX_TOKENS=4000
TEMPERATURE=0.7

# Production Settings
WORKERS=4
MAX_CONNECTIONS=1000
TIMEOUT_KEEP_ALIVE=5
LOG_ACCESS=true
LOG_FORMAT=json

# Monitoring
SENTRY_DSN=https://...
ENABLE_SENTRY=true
```

## 🌐 Frontend Environment Variables (Vercel)

### Required Variables

```bash
# API Configuration
NEXT_PUBLIC_API_URL=https://your-backend.railway.app

# Supabase
NEXT_PUBLIC_SUPABASE_URL=https://blyybbqzgiuqbihmrbsk.supabase.co
NEXT_PUBLIC_SUPABASE_ANON_KEY=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```

### Optional Variables

```bash
# Stripe
NEXT_PUBLIC_STRIPE_PUBLISHABLE_KEY=pk_live_...
```

**Important**: Frontend variables must start with `NEXT_PUBLIC_` to be accessible in the browser.

## 📋 Variable Descriptions

### Backend Variables

| Variable | Type | Default | Description |
|----------|------|---------|-------------|
| `SUPABASE_URL` | string | - | Supabase project URL |
| `SUPABASE_KEY` | string | - | Supabase anon/public key |
| `SUPABASE_SERVICE_KEY` | string | - | Supabase service role key (admin) |
| `OPENAI_API_KEY` | string | - | OpenAI API key |
| `ANTHROPIC_API_KEY` | string | - | Anthropic API key |
| `SECRET_KEY` | string | - | Secret key for JWT (32+ chars) |
| `ENVIRONMENT` | string | `development` | Environment: `development` or `production` |
| `LOG_LEVEL` | string | `INFO` | Logging level: `DEBUG`, `INFO`, `WARNING`, `ERROR` |
| `FRONTEND_URL` | string | `http://localhost:3000` | Frontend URL for CORS |
| `BACKEND_URL` | string | `http://localhost:8000` | Backend URL |
| `WORKERS` | int | `4` | Number of Uvicorn workers |
| `MAX_UPLOAD_SIZE` | int | `10485760` | Max file upload size (bytes) |
| `RATE_LIMIT_PER_MINUTE` | int | `60` | Rate limit per minute |
| `DEFAULT_MODEL` | string | `gpt-4o-mini` | Default LLM model |

### Frontend Variables

| Variable | Type | Default | Description |
|----------|------|---------|-------------|
| `NEXT_PUBLIC_API_URL` | string | - | Backend API URL |
| `NEXT_PUBLIC_SUPABASE_URL` | string | - | Supabase project URL |
| `NEXT_PUBLIC_SUPABASE_ANON_KEY` | string | - | Supabase anon key |
| `NEXT_PUBLIC_STRIPE_PUBLISHABLE_KEY` | string | - | Stripe publishable key |

## 🔒 Security Notes

1. **Never commit `.env` files** to git
2. **Service Role Key** should never be exposed to frontend
3. **Secret Key** must be strong (32+ characters, random)
4. **API Keys** should be rotated regularly
5. Use **environment-specific** values (dev vs prod)

## 🚀 Platform-Specific Setup

### Railway (Backend)

1. Go to project → **Variables** tab
2. Add all backend variables
3. Variables are automatically available to the app
4. Update `FRONTEND_URL` after Vercel deployment

### Vercel (Frontend)

1. Go to project → **Settings** → **Environment Variables**
2. Add all `NEXT_PUBLIC_*` variables
3. Select environment (Production, Preview, Development)
4. Redeploy after adding variables

## 📝 Quick Setup Commands

### Railway

```bash
# Install Railway CLI
npm i -g @railway/cli

# Login
railway login

# Link project
railway link

# Set variables
railway variables set SUPABASE_URL=https://...
railway variables set SUPABASE_KEY=...
# ... etc
```

### Vercel

```bash
# Install Vercel CLI
npm i -g vercel

# Login
vercel login

# Link project
vercel link

# Set variables
vercel env add NEXT_PUBLIC_API_URL
vercel env add NEXT_PUBLIC_SUPABASE_URL
# ... etc
```

## ✅ Verification

After setting variables, verify:

1. **Backend**: `curl https://your-backend.railway.app/health`
2. **Frontend**: Visit `https://your-app.vercel.app`
3. **Check logs** for any missing variable errors

## 🔗 Related Documentation

- [Deployment Guide](./DEPLOYMENT_VERCEL_RAILWAY.md)
- [Production Guide](./PRODUCTION.md)
- [Supabase Setup](./SUPABASE_SETUP.md)


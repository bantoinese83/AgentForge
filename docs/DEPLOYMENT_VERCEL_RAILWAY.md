# Deployment Guide: Vercel + Railway

Complete guide for deploying AgentForge with Vercel (frontend) and Railway (backend).

> **Quick Start**: See [Deployment Quick Start](./DEPLOYMENT_QUICK_START.md) for a 10-minute deployment guide.

## 🚀 Quick Start

1. **Deploy Backend to Railway** (5 minutes)
2. **Deploy Frontend to Vercel** (5 minutes)
3. **Configure Environment Variables** (2 minutes)
4. **Test Deployment** (1 minute)

## 📦 Part 1: Railway Backend Deployment

### Step 1: Create Railway Project

1. Go to [Railway](https://railway.app)
2. Click **"New Project"**
3. Select **"Deploy from GitHub repo"**
4. Choose your `agent-forge` repository
5. Select **"backend"** directory or root (Railway will detect Dockerfile)

### Step 2: Configure Build Settings

Railway will auto-detect the Dockerfile. Verify:
- **Root Directory**: `backend` (or leave empty if Dockerfile is in root)
- **Dockerfile Path**: `backend/Dockerfile`
- **Start Command**: Auto-detected from `railway.toml`

### Step 3: Set Environment Variables

In Railway dashboard, go to **Variables** tab and add:

```bash
# Supabase
SUPABASE_URL=https://blyybbqzgiuqbihmrbsk.supabase.co
SUPABASE_KEY=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
SUPABASE_SERVICE_KEY=your_service_role_key_here

# API Keys
OPENAI_API_KEY=your_openai_api_key
ANTHROPIC_API_KEY=your_anthropic_api_key
PINECONE_API_KEY=your_pinecone_api_key
PINECONE_ENV=your_pinecone_environment
PINECONE_INDEX_NAME=agentforge

# Environment
ENVIRONMENT=production
LOG_LEVEL=INFO
DEBUG=false

# Security
SECRET_KEY=your_strong_secret_key_minimum_32_characters
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# Application URLs (update after Vercel deployment)
FRONTEND_URL=https://your-app.vercel.app
BACKEND_URL=https://your-backend.railway.app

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

# Monitoring (Optional)
SENTRY_DSN=your_sentry_dsn
ENABLE_SENTRY=true
```

### Step 4: Deploy

1. Railway will automatically build and deploy
2. Wait for deployment to complete (~3-5 minutes)
3. Copy your Railway URL: `https://your-project.railway.app`

### Step 5: Configure Domain (Optional)

1. Go to **Settings** → **Networking**
2. Click **"Generate Domain"** or add custom domain
3. Copy the domain URL

## 🌐 Part 2: Vercel Frontend Deployment

### Step 1: Create Vercel Project

1. Go to [Vercel](https://vercel.com)
2. Click **"Add New Project"**
3. Import your GitHub repository
4. Select **"agent-forge"**

### Step 2: Configure Build Settings

Vercel will auto-detect Next.js. Verify:
- **Framework Preset**: Next.js
- **Root Directory**: `frontend`
- **Build Command**: `npm run build` (auto-detected)
- **Output Directory**: `.next` (auto-detected)
- **Install Command**: `npm install` (auto-detected)

### Step 3: Set Environment Variables

In Vercel dashboard, go to **Settings** → **Environment Variables**:

```bash
# API Configuration
NEXT_PUBLIC_API_URL=https://your-backend.railway.app

# Supabase
NEXT_PUBLIC_SUPABASE_URL=https://blyybbqzgiuqbihmrbsk.supabase.co
NEXT_PUBLIC_SUPABASE_ANON_KEY=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...

# Stripe (Optional)
NEXT_PUBLIC_STRIPE_PUBLISHABLE_KEY=pk_live_your_key
```

**Important**: 
- Use `NEXT_PUBLIC_` prefix for client-side variables
- Update `NEXT_PUBLIC_API_URL` with your Railway backend URL

### Step 4: Deploy

1. Click **"Deploy"**
2. Wait for build to complete (~2-3 minutes)
3. Copy your Vercel URL: `https://your-app.vercel.app`

### Step 5: Update Backend CORS

After getting Vercel URL, update Railway environment:
```bash
FRONTEND_URL=https://your-app.vercel.app
```

Railway will automatically redeploy with new CORS settings.

## 🔄 Part 3: Connect Frontend to Backend

### Update Vercel Environment

1. Go to Vercel → **Settings** → **Environment Variables**
2. Update `NEXT_PUBLIC_API_URL` with your Railway backend URL
3. Redeploy (Vercel will auto-redeploy on variable change)

### Update Railway CORS

1. Go to Railway → **Variables**
2. Update `FRONTEND_URL` with your Vercel URL
3. Railway will auto-redeploy

## ✅ Verification

### Test Backend

```bash
curl https://your-backend.railway.app/health
```

Expected response:
```json
{
  "status": "healthy",
  "timestamp": "...",
  "environment": "production"
}
```

### Test Frontend

1. Visit: `https://your-app.vercel.app`
2. Check browser console for errors
3. Test file upload functionality

### Test Integration

1. Upload a chat log file
2. Verify it reaches the backend
3. Check analysis results

## 🔧 Troubleshooting

### Backend Issues

**Problem**: Railway deployment fails
- **Solution**: Check build logs, verify Dockerfile path
- **Solution**: Ensure all environment variables are set

**Problem**: CORS errors
- **Solution**: Verify `FRONTEND_URL` in Railway matches Vercel URL exactly
- **Solution**: Check backend logs for CORS configuration

**Problem**: Database connection fails
- **Solution**: Verify `SUPABASE_URL` and `SUPABASE_SERVICE_KEY` are correct
- **Solution**: Check Supabase project is active

### Frontend Issues

**Problem**: Vercel build fails
- **Solution**: Check build logs, verify Node.js version
- **Solution**: Ensure all `NEXT_PUBLIC_` variables are set

**Problem**: API calls fail
- **Solution**: Verify `NEXT_PUBLIC_API_URL` is correct
- **Solution**: Check Railway backend is running
- **Solution**: Verify CORS is configured correctly

**Problem**: Environment variables not loading
- **Solution**: Variables must start with `NEXT_PUBLIC_` for client-side
- **Solution**: Redeploy after adding variables

## 📊 Monitoring

### Railway

- **Logs**: View in Railway dashboard
- **Metrics**: CPU, Memory, Network usage
- **Health Checks**: Automatic health monitoring

### Vercel

- **Analytics**: Built-in analytics dashboard
- **Logs**: Function logs in dashboard
- **Performance**: Core Web Vitals tracking

## 🔐 Security Checklist

- [ ] All secrets in environment variables (not in code)
- [ ] `SECRET_KEY` is strong and unique
- [ ] `SUPABASE_SERVICE_KEY` is kept secret
- [ ] CORS configured with specific origins
- [ ] HTTPS enabled (automatic on both platforms)
- [ ] Rate limiting enabled
- [ ] Error tracking configured (Sentry)

## 🚀 Continuous Deployment

Both platforms support automatic deployments:

- **Railway**: Auto-deploys on push to main branch
- **Vercel**: Auto-deploys on push to main branch

### Branch Deployments

- **Railway**: Create branch in Railway for preview deployments
- **Vercel**: Automatic preview deployments for pull requests

## 📝 Environment Variable Reference

### Railway (Backend)

| Variable | Required | Description |
|----------|----------|-------------|
| `SUPABASE_URL` | ✅ | Supabase project URL |
| `SUPABASE_KEY` | ✅ | Supabase anon key |
| `SUPABASE_SERVICE_KEY` | ✅ | Supabase service role key |
| `OPENAI_API_KEY` | ✅ | OpenAI API key |
| `SECRET_KEY` | ✅ | Strong secret key (32+ chars) |
| `FRONTEND_URL` | ✅ | Vercel frontend URL |
| `ENVIRONMENT` | ✅ | Set to `production` |

### Vercel (Frontend)

| Variable | Required | Description |
|----------|----------|-------------|
| `NEXT_PUBLIC_API_URL` | ✅ | Railway backend URL |
| `NEXT_PUBLIC_SUPABASE_URL` | ✅ | Supabase project URL |
| `NEXT_PUBLIC_SUPABASE_ANON_KEY` | ✅ | Supabase anon key |

## 🔗 Quick Links

- **Railway Dashboard**: https://railway.app/dashboard
- **Vercel Dashboard**: https://vercel.com/dashboard
- **Supabase Dashboard**: https://supabase.com/dashboard/project/blyybbqzgiuqbihmrbsk

## 📚 Related Documentation

- [Production Guide](./PRODUCTION.md)
- [Supabase Setup](./SUPABASE_SETUP.md)
- [Environment Variables](../.env.example)


# 🚀 Quick Deployment Guide: Vercel + Railway

**Deploy AgentForge in 10 minutes!**

## Step 1: Deploy Backend to Railway (5 min)

1. **Go to Railway**: https://railway.app
2. **New Project** → **Deploy from GitHub repo**
3. **Select** `agent-forge` repository
4. **Configure**:
   - Root Directory: `backend` (or leave empty)
   - Railway will auto-detect Dockerfile
5. **Add Environment Variables** (see below)
6. **Deploy** → Wait for build
7. **Copy URL**: `https://your-project.railway.app`

## Step 2: Deploy Frontend to Vercel (5 min)

1. **Go to Vercel**: https://vercel.com
2. **Add New Project** → **Import Git Repository**
3. **Select** `agent-forge` repository
4. **Configure**:
   - Framework Preset: Next.js (auto-detected)
   - Root Directory: `frontend`
   - Build Command: `npm run build` (auto)
   - Output Directory: `.next` (auto)
5. **Add Environment Variables** (see below)
6. **Deploy** → Wait for build
7. **Copy URL**: `https://your-app.vercel.app`

## Step 3: Connect Frontend to Backend (2 min)

1. **Update Vercel**:
   - Settings → Environment Variables
   - Update `NEXT_PUBLIC_API_URL` = `https://your-project.railway.app`

2. **Update Railway**:
   - Variables tab
   - Update `FRONTEND_URL` = `https://your-app.vercel.app`

3. **Both will auto-redeploy** ✅

## 📋 Environment Variables

### Railway (Backend) - Required

```bash
SUPABASE_URL=https://blyybbqzgiuqbihmrbsk.supabase.co
SUPABASE_KEY=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
SUPABASE_SERVICE_KEY=get_from_supabase_dashboard
OPENAI_API_KEY=sk-...
SECRET_KEY=your_strong_secret_32_chars_minimum
ENVIRONMENT=production
FRONTEND_URL=https://your-app.vercel.app
BACKEND_URL=https://your-project.railway.app
```

### Vercel (Frontend) - Required

```bash
NEXT_PUBLIC_API_URL=https://your-project.railway.app
NEXT_PUBLIC_SUPABASE_URL=https://blyybbqzgiuqbihmrbsk.supabase.co
NEXT_PUBLIC_SUPABASE_ANON_KEY=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```

## ✅ Verify Deployment

```bash
# Test backend
curl https://your-project.railway.app/health

# Test frontend
open https://your-app.vercel.app
```

## 📚 Full Documentation

- [Complete Deployment Guide](./docs/DEPLOYMENT_VERCEL_RAILWAY.md)
- [Environment Variables](./docs/ENVIRONMENT_VARIABLES.md)
- [Production Guide](./docs/PRODUCTION.md)

## 🎯 That's it! Your app is live! 🎉


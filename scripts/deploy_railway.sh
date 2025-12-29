#!/bin/bash
# Railway deployment helper script

set -e

echo "🚂 Railway Deployment Helper"
echo "=============================="
echo ""

# Check if Railway CLI is installed
if ! command -v railway &> /dev/null; then
    echo "❌ Railway CLI not found"
    echo "📦 Install it: npm i -g @railway/cli"
    exit 1
fi

echo "✅ Railway CLI found"
echo ""

# Check if logged in
if ! railway whoami &> /dev/null; then
    echo "🔐 Please login to Railway:"
    railway login
fi

echo "📋 Current Railway status:"
railway whoami
echo ""

# Deploy backend
echo "🚀 Deploying backend to Railway..."
cd backend
railway up
cd ..

echo ""
echo "✅ Deployment complete!"
echo ""
echo "📝 Next steps:"
echo "1. Set environment variables in Railway dashboard"
echo "2. Get your Railway URL from the dashboard"
echo "3. Update FRONTEND_URL in Railway with your Vercel URL"
echo "4. Update NEXT_PUBLIC_API_URL in Vercel with your Railway URL"


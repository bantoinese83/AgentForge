#!/bin/bash
# Vercel deployment helper script

set -e

echo "▲ Vercel Deployment Helper"
echo "=========================="
echo ""

# Check if Vercel CLI is installed
if ! command -v vercel &> /dev/null; then
    echo "❌ Vercel CLI not found"
    echo "📦 Install it: npm i -g vercel"
    exit 1
fi

echo "✅ Vercel CLI found"
echo ""

# Check if logged in
if ! vercel whoami &> /dev/null; then
    echo "🔐 Please login to Vercel:"
    vercel login
fi

echo "📋 Current Vercel status:"
vercel whoami
echo ""

# Deploy frontend
echo "🚀 Deploying frontend to Vercel..."
cd frontend
vercel --prod
cd ..

echo ""
echo "✅ Deployment complete!"
echo ""
echo "📝 Next steps:"
echo "1. Set environment variables in Vercel dashboard"
echo "2. Get your Vercel URL from the dashboard"
echo "3. Update NEXT_PUBLIC_API_URL with your Railway backend URL"
echo "4. Update FRONTEND_URL in Railway with your Vercel URL"


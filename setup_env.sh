#!/bin/bash
# Setup environment variables from examples

echo "Setting up environment variables..."

# Backend .env
if [ ! -f .env ]; then
    cp .env.example .env
    echo "✅ Created .env file"
else
    echo "⚠️  .env already exists, skipping..."
fi

# Frontend .env.local
if [ ! -f frontend/.env.local ]; then
    cp frontend/.env.local.example frontend/.env.local
    echo "✅ Created frontend/.env.local file"
else
    echo "⚠️  frontend/.env.local already exists, skipping..."
fi

echo ""
echo "📝 Next steps:"
echo "1. Edit .env and add your API keys"
echo "2. Get SUPABASE_SERVICE_KEY from: https://supabase.com/dashboard/project/blyybbqzgiuqbihmrbsk/settings/api"
echo "3. Edit frontend/.env.local if needed"

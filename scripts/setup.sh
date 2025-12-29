#!/bin/bash
# Complete setup script for AgentForge
# Sets up both backend and frontend

set -e

echo "🚀 AgentForge Setup"
echo "=================="
echo ""

# Colors
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m'

# Check Python
if ! command -v python3 &> /dev/null; then
    echo -e "${YELLOW}⚠️  Python 3 not found. Please install Python 3.11+${NC}"
    exit 1
fi

# Check Node.js
if ! command -v node &> /dev/null; then
    echo -e "${YELLOW}⚠️  Node.js not found. Please install Node.js 18+${NC}"
    exit 1
fi

# Backend setup
echo -e "${BLUE}📦 Setting up backend...${NC}"
cd backend
if [ ! -d "venv" ]; then
    chmod +x setup_venv.sh
    ./setup_venv.sh
else
    echo "Virtual environment already exists"
    source venv/bin/activate
    pip install --upgrade pip
    pip install -r requirements.txt
fi
cd ..

# Frontend setup
echo ""
echo -e "${BLUE}📦 Setting up frontend...${NC}"
cd frontend
npm install
cd ..

echo ""
echo -e "${GREEN}✅ Setup complete!${NC}"
echo ""
echo "Next steps:"
echo "  1. Copy .env.example to .env and configure"
echo "  2. Set up Supabase database (see SETUP.md)"
echo "  3. Run 'make dev' or 'npm run dev' to start"
echo ""


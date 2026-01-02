#!/bin/bash

# Quick start script for Podcast Picks Automation

set -e

echo "🎙️ Podcast Picks Automation - Quick Start"
echo "=========================================="
echo ""

# Check if .env files exist
if [ ! -f backend/.env ]; then
    echo "⚠️  Backend .env not found. Copying from example..."
    cp backend/.env.example backend/.env
    echo "📝 Please edit backend/.env with your credentials"
fi

if [ ! -f frontend/.env ]; then
    echo "⚠️  Frontend .env not found. Copying from example..."
    cp frontend/.env.example frontend/.env
    echo "📝 Please edit frontend/.env with your credentials"
fi

if [ ! -f scripts/.env ]; then
    echo "⚠️  Scripts .env not found. Copying from example..."
    cp scripts/.env.example scripts/.env
    echo "📝 Please edit scripts/.env with your credentials"
fi

echo ""
echo "🔧 Installing dependencies..."
echo ""

# Install backend dependencies
echo "📦 Installing backend dependencies..."
cd backend
if [ ! -d "venv" ]; then
    python3 -m venv venv
fi
source venv/bin/activate
pip install -r requirements.txt
deactivate
cd ..

# Install frontend dependencies
echo "📦 Installing frontend dependencies..."
cd frontend
npm install
cd ..

# Install scripts dependencies
echo "📦 Installing scripts dependencies..."
pip install -r scripts/requirements.txt

echo ""
echo "✅ Setup complete!"
echo ""
echo "📚 Next steps:"
echo "1. Configure your .env files with Supabase and API credentials"
echo "2. Run the database setup scripts from docs/SETUP_GUIDE.md"
echo "3. Sync sports data: cd scripts && python sync_nfl.py --season 2024 --weeks 1-18"
echo "4. Start backend: cd backend && source venv/bin/activate && uvicorn app.main:app --reload"
echo "5. Start frontend: cd frontend && npm run dev"
echo ""
echo "📖 For detailed instructions, see docs/SETUP_GUIDE.md"

#!/bin/bash
# MoodLens — Local Dev Startup
# Run this once from the project root: bash start.sh

set -e

echo ""
echo "🧠 MoodLens — Starting local dev server"
echo "─────────────────────────────────────────"

# Check Python
if ! command -v python3 &> /dev/null; then
  echo "❌ Python 3 not found. Install it from https://python.org"
  exit 1
fi

# Create virtualenv if needed
if [ ! -d ".venv" ]; then
  echo "📦 Creating virtual environment..."
  python3 -m venv .venv
fi

# Activate
source .venv/bin/activate

# Install dependencies
echo "📦 Installing dependencies..."
pip install -q -r backend/requirements.txt

echo ""
echo "✅ Ready! Starting server..."
echo ""
echo "  🌐 Open your browser at:  http://localhost:8000/app"
echo "  📖 API docs at:           http://localhost:8000/docs"
echo ""
echo "  Press Ctrl+C to stop."
echo "─────────────────────────────────────────"
echo ""

# Start FastAPI (serves both API + frontend)
cd backend
uvicorn main:app --host 0.0.0.0 --port 8000 --reload

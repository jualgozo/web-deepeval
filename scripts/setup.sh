#!/bin/bash
set -e

echo "🚀 Installing DeepEval Web..."

# Check prerequisites
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed. Please install Python 3.10 or higher."
    exit 1
fi

if ! command -v node &> /dev/null; then
    echo "⚠️  Node.js is not installed. Frontend build will be skipped."
fi

# Create virtual environment
echo "📦 Creating Python virtual environment..."
python3 -m venv .venv
source .venv/bin/activate

# Install Python dependencies
echo "📥 Installing Python dependencies..."
pip install --upgrade pip
pip install -r backend/requirements.txt

# Create data directories
mkdir -p data/uploads

# Create .env from example if not present
if [ ! -f .env ]; then
    echo "📝 Creating .env from .env.example..."
    cp .env.example .env
fi

# Build frontend if it exists and Node.js is available
if [ -d "frontend" ] && command -v node &> /dev/null; then
    echo "📦 Installing frontend dependencies..."
    cd frontend
    npm install
    npm run build
    cd ..
else
    if [ ! -d "frontend" ]; then
        echo "⚠️  Frontend directory not found. Skipping frontend build."
    else
        echo "⚠️  Node.js not found. Skipping frontend build."
    fi
fi

echo ""
echo "✅ Setup complete!"
echo ""
echo "To start the application:"
echo "  source .venv/bin/activate"
echo "  python -m uvicorn backend.app.main:app --reload"
echo ""
echo "Then open http://localhost:8000 in your browser."
echo "For development, also run: cd frontend && npm run dev"
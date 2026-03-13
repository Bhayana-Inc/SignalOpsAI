#!/bin/bash

# SignalOps AI Startup Script

echo "🚀 SignalOps AI Setup & Startup"
echo "================================"
echo ""

# Check Python version
echo "📋 Checking Python version..."
python_version=$(python3 --version 2>&1 | awk '{print $2}')
echo "   Found Python $python_version"

# Check Node version
echo "📋 Checking Node version..."
node_version=$(node --version 2>&1)
echo "   Found Node $node_version"
echo ""

# Backend Setup
echo "🔧 Setting up backend..."
cd backend

# Check if venv exists
if [ ! -d "venv" ]; then
    echo "   Creating virtual environment..."
    python3 -m venv venv
fi

# Activate venv
echo "   Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo "   Installing Python dependencies..."
pip install -q -r requirements.txt

# Check for .env
if [ ! -f ".env" ]; then
    echo "   ⚠️  No .env file found!"
    echo "   Creating .env from template..."
    cp .env.example .env
    echo ""
    echo "   ⚠️  IMPORTANT: Edit backend/.env and add your API key!"
    echo "   You need either:"
    echo "   - ANTHROPIC_API_KEY (get from https://console.anthropic.com)"
    echo "   - OPENAI_API_KEY (get from https://platform.openai.com)"
    echo ""
    read -p "   Press Enter once you've added your API key to backend/.env..."
fi

# Initialize data
echo "   Initializing vector store..."
python init_data.py

# Start backend in background
echo "   Starting backend server..."
python main.py &
BACKEND_PID=$!
echo "   Backend running on http://localhost:8000 (PID: $BACKEND_PID)"
cd ..

# Frontend Setup
echo ""
echo "🎨 Setting up frontend..."
cd frontend

# Install dependencies if needed
if [ ! -d "node_modules" ]; then
    echo "   Installing Node dependencies..."
    npm install
fi

# Start frontend
echo "   Starting frontend server..."
npm run dev &
FRONTEND_PID=$!
echo "   Frontend running on http://localhost:3001 (PID: $FRONTEND_PID)"
cd ..

echo ""
echo "✅ Setup complete!"
echo ""
echo "🌐 Access the application:"
echo "   Frontend: http://localhost:3001"
echo "   Backend API: http://localhost:8000"
echo "   API Docs: http://localhost:8000/docs"
echo ""
echo "📝 To stop the servers:"
echo "   kill $BACKEND_PID $FRONTEND_PID"
echo ""
echo "💡 Tip: Check the README.md for detailed usage instructions"
echo ""

# Keep script running
wait

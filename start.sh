#!/bin/bash
# Quick start script for the Feasibility Co-Pilot

echo "=== Zoning & Federal Program Feasibility Co-Pilot ==="
echo "Sky Solutions | Federal AI Hackathon March 2026"
echo ""

if [ ! -f ".env" ]; then
  echo "⚠️  .env file not found. Copying from .env.example..."
  cp .env.example .env
  echo "✅ .env created. Please edit it and add your ANTHROPIC_API_KEY."
  echo ""
fi

# Start backend
echo "Starting backend (FastAPI)..."
cd backend
if [ ! -d "venv" ]; then
  echo "Creating Python virtual environment..."
  python3 -m venv venv
fi
source venv/bin/activate 2>/dev/null || source venv/Scripts/activate
pip install -r requirements.txt -q
uvicorn app.main:app --reload --port 8000 &
BACKEND_PID=$!
cd ..

# Start frontend
echo "Starting frontend (React + Vite)..."
cd frontend
npm install -q
npm run dev &
FRONTEND_PID=$!
cd ..

echo ""
echo "✅ Backend running at: http://localhost:8000"
echo "✅ Frontend running at: http://localhost:5173"
echo ""
echo "Press Ctrl+C to stop both servers."

# Wait for Ctrl+C
trap "kill $BACKEND_PID $FRONTEND_PID 2>/dev/null; exit" SIGINT SIGTERM
wait

#!/usr/bin/env bash
echo "================================================================"
echo "Starting Antigravity AI-First CRM HCP Module Prototype..."
echo "================================================================"

# Start FastAPI Backend in background
echo "Starting FastAPI Backend on port 8000..."
cd backend && uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload &
BACKEND_PID=$!

# Start Vite Frontend
echo "Starting Vite React Frontend on port 5173..."
cd ../frontend && npm run dev &
FRONTEND_PID=$!

echo "Both servers launched!"
echo "Backend PID: $BACKEND_PID | Frontend PID: $FRONTEND_PID"
echo "Open http://localhost:5173 in your browser."

trap "kill $BACKEND_PID $FRONTEND_PID" EXIT
wait

@echo off
echo ================================================================
echo Starting Antigravity AI-First CRM HCP Module Prototype...
echo ================================================================

echo Starting FastAPI Backend (Port 8000)...
start "FastAPI Backend" cmd /k "cd backend && uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload"

echo Starting Vite React Frontend (Port 5173)...
start "Vite React Frontend" cmd /k "cd frontend && npm run dev"

echo Both servers launched! Open http://localhost:5173 in your browser.
pause

@echo off
echo Starting Pi One Meeting Intelligence System...

:: Start Backend
start "Pi One Backend" cmd /k "call venv\Scripts\activate && uvicorn api.main:app --reload --port 8000"

:: Start Frontend
start "Pi One Frontend" cmd /k "cd frontend && npm run dev"

echo.
echo ==================================================
echo 🚀 Components Started!
echo.
echo 🖥️  Frontend: http://localhost:5173
echo ⚙️  Backend:  http://localhost:8000/docs
echo.
echo To stop, simply close the opened terminal windows.
echo ==================================================
pause

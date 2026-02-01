@echo off
echo Killing old API server...
taskkill /F /IM uvicorn.exe 2>nul

echo Waiting 3 seconds...
timeout /t 3 >nul

echo Starting API server...
cd meeting-intelligence
python -m uvicorn api.main:app --reload --port 8000

pause

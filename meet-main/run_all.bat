@echo off

echo 🚀 Starting LiveKit Video Conference System...

echo 🧹 Cleaning up old processes...
taskkill /F /IM node.exe >nul 2>&1
taskkill /F /IM livekit-server.exe >nul 2>&1
taskkill /F /IM python.exe >nul 2>&1
timeout /t 1 >nul

echo 1️⃣  Starting LiveKit Server...
start "LiveKit Server" cmd /k "livekit-server.exe --config livekit.yaml"
timeout /t 3

echo 2️⃣  Starting Next.js Frontend...
start "Next.js Frontend" cmd /k "pnpm dev"
timeout /t 5

echo 3️⃣  Starting Python Translation Agent...
start "Python Agent" cmd /k "cd ..\agent-starter-python-main && venv\Scripts\uv run --python 3.12 python src/agent.py dev"
timeout /t 2

echo.
echo ✅ All services started!
echo 📱 Open http://localhost:3000
echo 🧠 Agent is listening for subtitles...
echo. 
pause

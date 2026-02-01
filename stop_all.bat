@echo off
title Pi One - SYSTEM SHUTDOWN
color 0C

echo ============================================================
echo    Pi One - Stopping ALL Systems
echo ============================================================
echo.

echo [1/4] Stopping Web Servers (Node.js)...
taskkill /F /IM node.exe /T 2>nul
echo       Next.js & React stopped.

echo [2/4] Stopping Backend Services (Python & Go)...
taskkill /F /IM python.exe /T 2>nul
taskkill /F /IM livekit-server.exe /T 2>nul
taskkill /F /IM uvicorn.exe /T 2>nul
taskkill /F /IM celery.exe /T 2>nul
echo       API, Celery & LiveKit stopped.

echo [3/4] Stopping Docker Containers...
docker stop mindmap-redis mindmap-postgres mindmap-neo4j 2>nul
echo       Databases stopped.

echo [4/4] Cleanup complete.
echo.
echo    Good bye!
timeout /t 3

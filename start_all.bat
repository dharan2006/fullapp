@echo off
title Pi One - MASTER LAUNCHER
color 0A

echo ============================================================
echo    Pi One - UNIVERSAL SYSTEM LAUNCHER
echo    Starting 8 Services in Optimized Order...
echo ============================================================
echo.

set BASE_DIR=%~dp0
set MI_DIR=%BASE_DIR%meeting-intelligence
set MM_DIR=%BASE_DIR%meet-main
set AG_DIR=%BASE_DIR%agent-starter-python-main

:: ---------------------------------------------------------
:: PHASE 1: INFRASTRUCTURE (Databases)
:: ---------------------------------------------------------
echo [Phase 1/5] Starting Databases (Docker)...

:: 1. Redis
docker start mindmap-redis 2>nul || docker run -d --name mindmap-redis -p 6379:6379 redis:alpine

:: 2. PostgreSQL
docker start mindmap-postgres 2>nul || docker run -d --name mindmap-postgres -e POSTGRES_USER=postgres -e POSTGRES_PASSWORD=password -e POSTGRES_DB=meeting_intelligence -p 5432:5432 postgres:15-alpine

:: 3. Neo4j
docker start mindmap-neo4j 2>nul || docker run -d --name mindmap-neo4j -e NEO4J_AUTH=neo4j/password -e NEO4J_dbms_memory_pagecache_size=256M -p 7474:7474 -p 7687:7687 neo4j:5

echo    Waiting for databases to initialize...
timeout /t 5 /nobreak >nul

:: ---------------------------------------------------------
:: PHASE 2: VIDEO CONFERENCE SYSTEM
:: ---------------------------------------------------------
echo [Phase 2/5] Starting Video System...

:: 4. LiveKit Server
echo    Starting LiveKit Server...
start "LiveKit Server" "%MM_DIR%\run_livekit.bat"

:: 5. Video Frontend
echo    Starting Video Frontend...
start "Video App (Next.js)" cmd /k "cd /d %MM_DIR% && pnpm dev"

:: ---------------------------------------------------------
:: PHASE 3: THE LISTENER (AGENT)
:: ---------------------------------------------------------
echo [Phase 3/5] Starting The Agent...

:: 6. Python Agent (Explicit Activation)
echo    Starting AI Voice Agent...
start "Python Agent" cmd /k "cd /d %AG_DIR% && call venv\Scripts\activate && python src/agent.py dev"

:: ---------------------------------------------------------
:: PHASE 4: INTELLIGENCE SYSTEM
:: ---------------------------------------------------------
echo [Phase 4/5] Starting Intelligence System...

:: 7. Celery Worker (Explicit Activation)
echo    Starting Celery Worker...
start "Celery Worker" cmd /k "cd /d %MI_DIR% && call venv\Scripts\activate && celery -A celery_app worker --loglevel=info --pool=solo"

:: 8. Intelligence API (Explicit Activation)
echo    Starting Intelligence API...
start "Intelligence API" cmd /k "cd /d %MI_DIR% && call venv\Scripts\activate && uvicorn api.main:app --reload --host 0.0.0.0 --port 8000"

:: 9. Intelligence Frontend
echo    Starting Report UI...
start "Report UI (React)" cmd /k "cd /d %MI_DIR%\frontend && npm run dev"

:: ---------------------------------------------------------
:: PHASE 5: AI ENGINE
:: ---------------------------------------------------------
echo [Phase 5/5] Checking AI Engine...

:: 10. Ollama
ollama list >nul 2>&1
if %ERRORLEVEL% EQU 0 (
    echo    Ollama is already running.
) else (
    echo    Starting Ollama...
    start "Ollama" ollama serve
)

echo.
echo ============================================================
echo    ALL SYSTEMS GO! 🚀
echo ============================================================
echo.
echo    1. Video Meeting App:   http://localhost:3000
echo    2. Intelligence Dash:   http://localhost:5174
echo    3. API Documentation:   http://localhost:8000/api/docs
echo.
echo    Press any key to open the Video App...
pause >nul
start http://localhost:3000

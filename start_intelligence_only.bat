@echo off
title Pi One - INTELLIGENCE STUDIO (Standalone)
color 0B

echo ============================================================
echo    Pi One - KNOWLEDGE STUDIO (Standalone)
echo    Starting Intelligence Engine...
echo ============================================================
echo.

set BASE_DIR=%~dp0
set MI_DIR=%BASE_DIR%meeting-intelligence

:: ---------------------------------------------------------
:: PHASE 1: INFRASTRUCTURE
:: ---------------------------------------------------------
echo [Phase 1/4] Starting Databases...

:: 1. Redis
docker start mindmap-redis 2>nul || docker run -d --name mindmap-redis -p 6379:6379 redis:alpine

:: 2. PostgreSQL
docker start mindmap-postgres 2>nul || docker run -d --name mindmap-postgres -e POSTGRES_USER=postgres -e POSTGRES_PASSWORD=password -e POSTGRES_DB=meeting_intelligence -p 5432:5432 postgres:15-alpine

:: 3. Neo4j
docker start mindmap-neo4j 2>nul || docker run -d --name mindmap-neo4j -e NEO4J_AUTH=neo4j/password -e NEO4J_dbms_memory_pagecache_size=256M -p 7474:7474 -p 7687:7687 neo4j:5

echo    Waiting for databases...
timeout /t 3 /nobreak >nul

:: ---------------------------------------------------------
:: PHASE 2: PROCESSING ENGINE
:: ---------------------------------------------------------
echo [Phase 2/4] Starting Processing Engine...

:: 4. Celery Worker
start "Celery Worker" cmd /k "cd /d %MI_DIR% && call venv\Scripts\activate && celery -A celery_app worker --loglevel=info --pool=solo"

:: 5. Intelligence API
start "Intelligence API" cmd /k "cd /d %MI_DIR% && call venv\Scripts\activate && uvicorn api.main:app --reload --host 0.0.0.0 --port 8000"

:: ---------------------------------------------------------
:: PHASE 3: USER INTERFACE
:: ---------------------------------------------------------
echo [Phase 3/4] Starting Dashboard...

:: 6. React Frontend
start "Knowledge Dashboard" cmd /k "cd /d %MI_DIR%\frontend && npm run dev"

:: ---------------------------------------------------------
:: PHASE 4: AI MODEL
:: ---------------------------------------------------------
echo [Phase 4/4] Checking AI...

ollama list >nul 2>&1
if %ERRORLEVEL% EQU 0 (
    echo    Ollama is ready.
) else (
    echo    Starting Ollama...
    start "Ollama" ollama serve
)

echo.
echo ============================================================
echo    STUDIO READY! 🧠
echo ============================================================
echo    Dashboard: http://localhost:5174
echo.
echo    Press any key to open the Dashboard...
pause >nul
start http://localhost:5174

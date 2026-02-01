@echo off
echo ========================================
echo 📦 Installing Dependencies for All Projects
echo ========================================

echo.
echo 1️⃣ Installing Agent Dependencies...
cd agent-starter-python-main
if not exist "venv" (
    echo Creating virtual environment...
    python -m venv venv
)
call venv\Scripts\activate
echo Installing UV package manager...
pip install uv
echo Running UV sync...
uv sync
call venv\Scripts\deactivate

echo.
echo 2️⃣ Installing Meeting Intelligence Backend Dependencies...
cd ..\meeting-intelligence
if not exist "venv" (
    echo Creating virtual environment...
    python -m venv venv
)
call venv\Scripts\activate
echo Installing requirements...
pip install -r requirements.txt
call venv\Scripts\deactivate

echo.
echo 3️⃣ Installing Meeting Intelligence Frontend Dependencies...
cd frontend
if not exist "node_modules" (
    echo Installing npm packages...
    npm install
) else (
    echo Frontend dependencies already installed
)

echo.
echo 4️⃣ Installing Video Conference Dependencies...
cd ..\..\meet-main

echo Checking for pnpm...
where pnpm >nul 2>nul
if %errorlevel% neq 0 (
    echo ⚠️ pnpm not found. Installing pnpm globally...
    call npm install -g pnpm
)

echo Installing/Reinstalling pnpm packages...
echo (Using --force to ensure clean installation after project move)
pnpm install --force

cd ..

echo.
echo ========================================
echo ✅ All Dependencies Installed!
echo ========================================
echo.
echo Next steps:
echo 1. Configure .env files (see INTEGRATION_PLAN.md)
echo 2. Start external services (Neo4j, PostgreSQL, Ollama)
echo 3. Run start_all.bat
echo.
pause

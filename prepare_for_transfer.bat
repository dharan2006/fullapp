@echo off
echo ==================================================
echo 🧹 Cleaning Project for Transfer (Reducing Size)
echo ==================================================
echo.
echo This script will delete node_modules, venv, and build artifacts
echo to make the project folder small enough to transfer easily.
echo.
pause

echo.
echo 1️⃣ Cleaning 'meet-main' (Next.js)...
if exist "meet-main\node_modules" (
    echo - Deleting node_modules...
    rmdir /s /q "meet-main\node_modules"
)
if exist "meet-main\.next" (
    echo - Deleting .next build...
    rmdir /s /q "meet-main\.next"
)

echo.
echo 2️⃣ Cleaning 'meeting-intelligence' (Backend & Frontend)...
if exist "meeting-intelligence\venv" (
    echo - Deleting python venv...
    rmdir /s /q "meeting-intelligence\venv"
)
if exist "meeting-intelligence\__pycache__" (
    echo - Deleting __pycache__...
    rmdir /s /q "meeting-intelligence\__pycache__"
)
if exist "meeting-intelligence\frontend\node_modules" (
    echo - Deleting frontend node_modules...
    rmdir /s /q "meeting-intelligence\frontend\node_modules"
)
if exist "meeting-intelligence\frontend\dist" (
    echo - Deleting frontend dist...
    rmdir /s /q "meeting-intelligence\frontend\dist"
)

echo.
echo 3️⃣ Cleaning 'agent-starter-python-main' (Agent)...
if exist "agent-starter-python-main\venv" (
    echo - Deleting python venv...
    rmdir /s /q "agent-starter-python-main\venv"
)
if exist "agent-starter-python-main\.venv" (
    echo - Deleting .venv...
    rmdir /s /q "agent-starter-python-main\.venv"
)
if exist "agent-starter-python-main\__pycache__" (
    echo - Deleting __pycache__...
    rmdir /s /q "agent-starter-python-main\__pycache__"
)

echo.
echo 4️⃣ Removing Temporary Files...
if exist "agent-starter-python-main\transcripts\*.txt" (
    echo - (Optional) Transcripts are NOT being deleted to preserve history.
)

echo.
echo ==================================================
echo ✨ Cleanup Complete! 
echo ==================================================
echo 1. You can now ZIP this entire folder.
echo 2. Move it to the new system.
echo 3. Run 'install_dependencies.bat' on the new system to restore everything.
echo.
pause

@echo off
title LiveKit Server
echo Starting LiveKit Server...

:: Navigate to the script's directory
cd /d "%~dp0"

:: Run LiveKit with the specific keys matching your frontend .env
:: Note the space in "devkey: secret..." is important!
livekit-server.exe --dev --bind 0.0.0.0 --keys "devkey: secretsecretsecretsecretsecretsecret1234"

if %ERRORLEVEL% NEQ 0 (
    echo.
    echo ❌ LiveKit Server crashed or failed to start!
    pause
)

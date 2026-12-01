@echo off
title 3D Queue Manager - Public Online Tunnel
echo =======================================================
echo   3D QUEUE MANAGER - PUBLIC ONLINE SHARING
echo =======================================================
echo.
echo [*] Step 1: Starting local application on port 5000...
start "" "%~dp0start.bat"

echo [*] Waiting 5 seconds for local server to initialize...
timeout /t 5 /nobreak >nul

echo.
echo [*] Step 2: Generating instant public HTTPS URL via localtunnel...
echo [*] Share this generated URL with professors, teammates, or evaluators!
echo.
set "PATH=%LOCALAPPDATA%\Nodejs\node-v20.18.0-win-x64;%PATH%"
npx --yes localtunnel --port 5000

pause

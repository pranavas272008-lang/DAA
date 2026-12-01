@echo off
title 3D Queue Manager - Print Farm Platform (DAA Capstone)
cd /d "%~dp0backend"

echo =======================================================
echo   3D QUEUE MANAGER - PRODUCTION PRINT FARM FLEET
echo   Design ^& Analysis of Algorithms Capstone
echo   Team: POLNATI ABHIRAMA KRISHNA, OBILI SAI NIKIL, PRANAV A S
echo =======================================================
echo.
echo [*] Checking port 5000...
for /f "tokens=5" %%a in ('netstat -aon ^| findstr ":5000" ^| findstr "LISTENING"') do (
    echo [*] Freeing port 5000 from PID %%a...
    taskkill /F /PID %%a >nul 2>&1
)

echo.
echo -------------------------------------------------------
echo   Default Sign-In Credentials:
echo   - Admin:    admin@lab.local    / AdminPass123!
echo   - Operator: operator@lab.local / OperatorPass123!
echo -------------------------------------------------------
echo.
echo [*] Launching application in your browser...
echo [*] URL: http://127.0.0.1:5000
start "" cmd /c "timeout /t 3 /nobreak >nul && start http://127.0.0.1:5000"

echo [*] Starting multi-tenant backend server...
echo.

if exist "%LOCALAPPDATA%\Python\pythoncore-3.14-64\python.exe" (
    "%LOCALAPPDATA%\Python\pythoncore-3.14-64\python.exe" -m uvicorn app.main:app --host 0.0.0.0 --port 5000
    goto end
)

where py >nul 2>&1
if %ERRORLEVEL% EQU 0 (
    py -m uvicorn app.main:app --host 0.0.0.0 --port 5000
    goto end
)

where python >nul 2>&1
if %ERRORLEVEL% EQU 0 (
    python -m uvicorn app.main:app --host 0.0.0.0 --port 5000
    goto end
)

echo.
echo [ERROR] Python was not detected on this machine.
pause

:end
if %ERRORLEVEL% NEQ 0 (
    echo.
    echo Server halted with code %ERRORLEVEL%.
    pause
)

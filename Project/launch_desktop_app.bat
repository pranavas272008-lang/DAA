@echo off
title 3D Printer Queue Manager - Desktop Application
cd /d "%~dp0"

if exist "%LOCALAPPDATA%\Python\pythoncore-3.14-64\python.exe" (
    "%LOCALAPPDATA%\Python\pythoncore-3.14-64\python.exe" desktop_app.py
    goto end
)

where py >nul 2>&1
if %ERRORLEVEL% EQU 0 (
    py desktop_app.py
    goto end
)

where python >nul 2>&1
if %ERRORLEVEL% EQU 0 (
    python desktop_app.py
    goto end
)

echo [ERROR] Python executable not found on this machine.
pause

:end

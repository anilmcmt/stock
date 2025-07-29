@echo off
echo 🚀 Starting Indian Stocks Expert FastAPI Application
echo.

:: Check if Python is installed
python --version > nul 2>&1
if errorlevel 1 (
    echo ❌ Python is not installed or not in PATH
    echo Please install Python 3.9+ from https://python.org
    pause
    exit /b 1
)

:: Run the startup script
python start_fastapi.py

pause
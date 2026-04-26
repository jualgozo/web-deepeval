@echo off
setlocal enabledelayedexpansion

echo Installing DeepEval Web...

REM Check prerequisites
where python >nul 2>nul
if %errorlevel% neq 0 (
    echo ERROR: Python is not installed. Please install Python 3.10 or higher.
    exit /b 1
)

where node >nul 2>nul
if %errorlevel% neq 0 (
    echo WARNING: Node.js is not installed. Frontend build will be skipped.
)

REM Create virtual environment
echo Creating Python virtual environment...
python -m venv .venv
if %errorlevel% neq 0 (
    echo ERROR: Failed to create virtual environment.
    exit /b 1
)
call .venv\Scripts\activate

REM Install Python dependencies
echo Installing Python dependencies...
pip install --upgrade pip
pip install -r backend\requirements.txt
if %errorlevel% neq 0 (
    echo ERROR: Failed to install Python dependencies.
    exit /b 1
)

REM Create data directories
if not exist data\uploads mkdir data\uploads

REM Create .env from example if not present
if not exist .env (
    echo Creating .env from .env.example...
    copy .env.example .env
)

REM Build frontend if it exists and Node.js is available
where node >nul 2>nul
if %errorlevel% equ 0 (
    if exist frontend (
        echo Installing frontend dependencies...
        cd frontend
        call npm install
        call npm run build
        cd ..
    ) else (
        echo Frontend directory not found. Skipping frontend build.
    )
) else (
    echo Node.js not found. Skipping frontend build.
)

echo.
echo Setup complete!
echo.
echo To start the application:
echo   .venv\Scripts\activate
echo   python -m uvicorn backend.app.main:app --reload
echo.
echo Then open http://localhost:8000 in your browser.

endlocal
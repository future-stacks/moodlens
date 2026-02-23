@echo off
echo.
echo  MoodLens — Starting local dev server
echo  ──────────────────────────────────────

:: Check Python
python --version >nul 2>&1
if errorlevel 1 (
    echo  ERROR: Python not found. Install from https://python.org
    pause
    exit /b 1
)

:: Create venv if needed
if not exist ".venv" (
    echo  Creating virtual environment...
    python -m venv .venv
)

:: Activate
call .venv\Scripts\activate.bat

:: Install
echo  Installing dependencies...
pip install -q -r backend\requirements.txt

echo.
echo  Ready! Open your browser at:  http://localhost:8000/app
echo  API docs at:                  http://localhost:8000/docs
echo.
echo  Press Ctrl+C to stop.
echo  ──────────────────────────────────────
echo.

cd backend
uvicorn main:app --host 0.0.0.0 --port 8000 --reload

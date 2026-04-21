@echo off
REM START_APPLICATION.bat
REM Quick script to start backend server on Windows

echo.
echo ================================
echo Healthcare GenAI RAG Assistant
echo ================================
echo.

REM Check if .env exists
if not exist .env (
    echo ERROR: .env file not found!
    echo Please create .env with GROQ_API_KEY=your_key
    pause
    exit /b 1
)

echo [OK] .env file found
echo.

REM Check if backend directory exists
if not exist backend (
    echo ERROR: backend directory not found!
    pause
    exit /b 1
)

echo [OK] Backend directory found
echo.
echo ========================================
echo STARTING BACKEND SERVER...
echo ========================================
echo.
echo Server will run at: http://127.0.0.1:8000
echo Keep this window open during development
echo.
echo To start frontend in a NEW terminal, run:
echo   cd frontend-static
echo   python -m http.server 5500
echo.
echo Then open browser to: http://localhost:5500
echo.
echo Press Ctrl+C to stop the server
echo.

REM Run from project root to avoid import errors
myenv\Scripts\python.exe -m uvicorn backend.api:app --reload --host 127.0.0.1 --port 8000

echo.
echo ========================================
echo Backend stopped
echo ========================================
pause

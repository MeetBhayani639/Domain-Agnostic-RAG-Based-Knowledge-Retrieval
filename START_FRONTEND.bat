@echo off
REM START_FRONTEND.bat
REM Quick script to start frontend server on Windows

echo.
echo ================================
echo Starting Frontend Server
echo ================================
echo.

REM Check if frontend-static directory exists
if not exist frontend-static (
    echo ERROR: frontend-static directory not found!
    echo Please ensure you are in the project root directory
    pause
    exit /b 1
)

echo [OK] frontend-static directory found
echo.

cd frontend-static

echo ========================================
echo STARTING FRONTEND SERVER...
echo ========================================
echo.
echo Server will run at: http://127.0.0.1:5500
echo.
echo Opening in browser...
echo.

REM Try to open in default browser (Windows)
start http://127.0.0.1:5500

echo Serving HTTP on http://127.0.0.1:5500
echo Press Ctrl+C to stop the server
echo.

python -m http.server 5500

echo.
echo ========================================
echo Frontend server stopped
echo ========================================
pause

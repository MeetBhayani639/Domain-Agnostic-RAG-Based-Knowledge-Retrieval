@echo off
REM VERIFY_SETUP.bat
REM Verify that everything is set up correctly

echo.
echo ================================
echo PROJECT VERIFICATION SCRIPT
echo ================================
echo.

setlocal enabledelayedexpansion

REM Initialize error counter
set ERRORS=0

REM Check for required directories
echo Checking directories...
if exist backend (
    echo [OK] backend/ directory found
) else (
    echo [ERROR] backend/ directory NOT found
    set /a ERRORS+=1
)

if exist frontend-static (
    echo [OK] frontend-static/ directory found
) else (
    echo [ERROR] frontend-static/ directory NOT found
    set /a ERRORS+=1
)

if exist src (
    echo [OK] src/ directory found
) else (
    echo [ERROR] src/ directory NOT found
    set /a ERRORS+=1
)

echo.
echo Checking files...

if exist .env (
    echo [OK] .env file found
) else (
    echo [ERROR] .env file NOT found - you need to create it
    set /a ERRORS+=1
)

if exist requirements.txt (
    echo [OK] requirements.txt found
) else (
    echo [ERROR] requirements.txt NOT found
    set /a ERRORS+=1
)

if exist backend\api.py (
    echo [OK] backend/api.py found
) else (
    echo [ERROR] backend/api.py NOT found
    set /a ERRORS+=1
)

if exist frontend-static\index.html (
    echo [OK] frontend-static/index.html found
) else (
    echo [ERROR] frontend-static/index.html NOT found
    set /a ERRORS+=1
)

if exist frontend-static\style.css (
    echo [OK] frontend-static/style.css found
) else (
    echo [ERROR] frontend-static/style.css NOT found
    set /a ERRORS+=1
)

if exist frontend-static\app.js (
    echo [OK] frontend-static/app.js found
) else (
    echo [ERROR] frontend-static/app.js NOT found
    set /a ERRORS+=1
)

echo.
echo Checking Python...

python --version >nul 2>&1
if !ERRORLEVEL! equ 0 (
    echo [OK] Python is installed
    python --version
) else (
    echo [ERROR] Python is NOT installed or not in PATH
    set /a ERRORS+=1
)

echo.
echo Checking virtual environment...

if exist myenv (
    echo [OK] Virtual environment (myenv) exists
) else (
    echo [WARNING] Virtual environment not found - you may need to create it
)

echo.
echo ================================
echo VERIFICATION RESULTS
echo ================================
echo.

if !ERRORS! equ 0 (
    echo [SUCCESS] All checks passed!
    echo.
    echo You can now run:
    echo   - START_BACKEND.bat (in cmd terminal 1)
    echo   - START_FRONTEND.bat (in cmd terminal 2)
    echo.
    echo Then open: http://localhost:5500
) else (
    echo [ERROR] Found !ERRORS! issue(s)
    echo.
    echo Please fix the errors above before running the application
)

echo.
pause

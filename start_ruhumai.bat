@echo off
REM RuhumAI Startup Launcher
REM Automatically handles virtual environment and startup

echo ========================================
echo   Ruhum AI - Personal Assistant
echo ========================================
echo.

REM Check if we're in the right directory
if not exist "server.py" (
    echo ERROR: server.py not found. Please run this from the RuhumAI folder.
    pause
    exit /b 1
)

REM Check for virtual environment
if exist ".venv\Scripts\activate.bat" (
    echo Activating virtual environment...
    call .venv\Scripts\activate.bat
) else (
    echo No virtual environment found. Using system Python.
    echo For better isolation, consider creating a venv.
)

REM Run bootstrap check
echo Running startup checks...
python bootstrap.py
if errorlevel 1 (
    echo.
    echo Bootstrap check failed. Please fix issues above.
    pause
    exit /b 1
)

echo.
echo Starting RuhumAI server...
echo.
echo When ready, open: http://localhost:5000
echo Press Ctrl+C to stop the server
echo.

python server.py

echo.
echo RuhumAI stopped.
pause
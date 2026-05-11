@echo off
REM RuhumAI Voice Mode Launcher
REM Starts RuhumAI with voice capabilities emphasized

echo ========================================
echo   Ruhum AI - Voice Assistant Mode
echo ========================================
echo.

if not exist "server.py" (
    echo ERROR: server.py not found. Please run this from the RuhumAI folder.
    pause
    exit /b 1
)

if exist ".venv\Scripts\activate.bat" (
    echo Activating virtual environment...
    call .venv\Scripts\activate.bat
)

echo Running startup checks...
python bootstrap.py
if errorlevel 1 (
    echo.
    echo Bootstrap check failed. Please fix issues above.
    pause
    exit /b 1
)

echo.
echo Starting RuhumAI with voice support...
echo.
echo Voice features available in the web interface.
echo Open: http://localhost:5000
echo.
echo Press Ctrl+C to stop
echo.

python server.py

echo.
echo RuhumAI stopped.
pause
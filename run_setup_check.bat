@echo off
REM RuhumAI Setup Check Launcher
REM Runs comprehensive setup validation

echo ========================================
echo   Ruhum AI - Setup Checker
echo ========================================
echo.

if not exist "setup_checker.py" (
    echo ERROR: setup_checker.py not found. Please run this from the RuhumAI folder.
    pause
    exit /b 1
)

if exist ".venv\Scripts\activate.bat" (
    echo Activating virtual environment...
    call .venv\Scripts\activate.bat
    python --version
    python -c "import sys; print('Python executable:', sys.executable)"
) else (
    echo No virtual environment found, using system Python...
    python --version
)

echo Running setup diagnostics...
echo.

python setup_checker.py

echo.
echo Setup check complete.
pause
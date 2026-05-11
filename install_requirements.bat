@echo off
REM RuhumAI Requirements Installer
REM Safely installs/updates Python dependencies

echo ========================================
echo   Ruhum AI - Install Requirements
echo ========================================
echo.

if not exist "requirements.txt" (
    echo ERROR: requirements.txt not found.
    pause
    exit /b 1
)

REM Check Python availability
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python not found. Please install Python 3.10+ first.
    echo Download from: https://python.org
    pause
    exit /b 1
)

REM Activate venv if exists
if exist ".venv\Scripts\activate.bat" (
    echo Activating virtual environment...
    call .venv\Scripts\activate.bat
)

echo Installing/updating requirements...
echo This may take a few minutes...
echo.

pip install -r requirements.txt

if errorlevel 1 (
    echo.
    echo ERROR: Failed to install requirements.
    echo Check your internet connection and try again.
    pause
    exit /b 1
)

echo.
echo Requirements installed successfully!
echo Run 'run_setup_check.bat' to verify everything works.
pause
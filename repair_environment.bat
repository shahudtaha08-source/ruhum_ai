@echo off
REM RuhumAI Environment Repair
REM Recreates virtual environment and reinstalls dependencies

echo ========================================
echo   Ruhum AI - Environment Repair
echo ========================================
echo.

if not exist "requirements.txt" (
    echo ERROR: requirements.txt not found.
    pause
    exit /b 1
)

echo This will recreate the virtual environment and reinstall dependencies.
echo Existing venv will be removed.
echo.
set /p confirm="Continue? (y/N): "
if /i not "%confirm%"=="y" goto cancel

REM Remove old venv
if exist ".venv" (
    echo Removing old virtual environment...
    rmdir /s /q .venv
)

REM Create new venv
echo Creating new virtual environment...
python -m venv .venv
if errorlevel 1 (
    echo ERROR: Failed to create virtual environment.
    pause
    exit /b 1
)

REM Activate and install
echo Activating virtual environment...
call .venv\Scripts\activate.bat

echo Installing requirements...
pip install -r requirements.txt
if errorlevel 1 (
    echo ERROR: Failed to install requirements.
    pause
    exit /b 1
)

echo.
echo Environment repaired successfully!
echo Run 'start_ruhumai.bat' to start RuhumAI.
goto end

:cancel
echo Repair cancelled.

:end
pause
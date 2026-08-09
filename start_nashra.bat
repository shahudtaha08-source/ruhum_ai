@echo off
setlocal enabledelayedexpansion
cd /d "%~dp0"
echo.
echo Starting Nashra...
echo.

where python >nul 2>&1
if errorlevel 1 (
  echo [ERROR] Python not found in PATH.
  echo Install Python 3.10+ and try again.
  pause
  exit /b 1
)

where ollama >nul 2>&1
if errorlevel 1 (
  echo [ERROR] Ollama not found in PATH.
  echo Install Ollama from https://ollama.com and add it to PATH.
  pause
  exit /b 1
)

python -c "import webview" 2>nul
if errorlevel 1 (
  echo [ERROR] Python package 'pywebview' is not installed.
  echo Install it with: pip install pywebview
  pause
  exit /b 1
)

echo Launching Ollama...
start "Ollama" cmd /k "ollama serve"
echo Waiting for Ollama to initialize...
timeout /t 6 /nobreak >nul

echo Launching Nashra desktop app...
start "Nashra" cmd /k "python desktop_launcher.py"
echo.
echo Nashra startup sequence initiated.
echo - Ollama window is running.
echo - Nashra desktop app window should open shortly.
echo.
echo Close both windows when you are done.
pause
endlocal

@echo off
setlocal
cd /d "%~dp0backend"

if exist ".venv\Scripts\python.exe" goto install

py --version >nul 2>nul
if not errorlevel 1 (
  py -m venv .venv
  goto install
)

python --version >nul 2>nul
if not errorlevel 1 (
  python -m venv .venv
  goto install
)

echo Python 3.11 or 3.12 was not found.
echo Install Python from https://www.python.org/downloads/windows/
echo Select "Add Python to PATH", reopen this folder, and try again.
pause
exit /b 1

:install
echo Installing backend dependencies...
".venv\Scripts\python.exe" -m pip install -r requirements.txt
if errorlevel 1 (
  echo Backend dependency installation failed.
  pause
  exit /b 1
)

echo.
echo TraceTutor backend: http://127.0.0.1:8000
echo API documentation:   http://127.0.0.1:8000/docs
echo Keep this window open. Press Ctrl+C to stop.
".venv\Scripts\python.exe" -m uvicorn app.main:app --host 127.0.0.1 --port 8000
pause


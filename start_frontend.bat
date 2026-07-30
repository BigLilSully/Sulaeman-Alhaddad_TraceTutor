@echo off
setlocal
cd /d "%~dp0frontend"

npm --version >nul 2>nul
if errorlevel 1 (
  echo Node.js and npm were not found.
  echo Install the current Node.js LTS release from https://nodejs.org/
  echo Reopen this folder and try again.
  pause
  exit /b 1
)

if not exist "node_modules" (
  echo Installing frontend dependencies...
  call npm install
  if errorlevel 1 (
    echo Frontend dependency installation failed.
    pause
    exit /b 1
  )
)

echo.
echo TraceTutor frontend: http://127.0.0.1:5173
echo Keep this window open. Press Ctrl+C to stop.
call npm run dev -- --host 127.0.0.1 --port 5173
pause


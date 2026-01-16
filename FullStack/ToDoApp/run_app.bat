@echo off
set PROJECT_DIR=%~dp0
cd /d "%PROJECT_DIR%"

echo Cleaning up port 3000...
for /f "tokens=5" %%a in ('netstat -aon ^| findstr :3000') do taskkill /f /pid %%a 2>nul

echo Starting To-Do App Backend...
start "To-Do Backend" cmd /k ".\venv\Scripts\python.exe main.py"

echo Starting To-Do App Frontend...
cd frontend
start "To-Do Frontend" cmd /k "npm run dev"

echo App is starting. You can close this window.
timeout /t 5
exit

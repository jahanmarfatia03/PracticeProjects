@echo off
cd /d "%~dp0"

REM Clean up port 3000
for /f "tokens=5" %%a in ('netstat -aon ^| findstr :3000') do taskkill /f /pid %%a 2>nul

REM Start Backend hidden
REM We use powershell to start the process to ensure it stays in background properly
start "" /B powershell -WindowStyle Hidden -Command "Start-Process '.\venv\Scripts\python.exe' -ArgumentList 'main.py' -WindowStyle Hidden"

REM Wait for startup
timeout /t 4 /nobreak >nul

REM Open Browser
start http://localhost:3000
exit

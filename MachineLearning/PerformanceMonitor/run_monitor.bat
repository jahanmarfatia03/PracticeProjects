@echo off
cd /d "%~dp0"
echo Starting Laptop Hardware Monitor...
echo Navigate to http://localhost:8000 in your browser to view the dashboard.
python -m uvicorn backend.main:app --host 0.0.0.0 --port 8000
pause

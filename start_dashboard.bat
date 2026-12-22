@echo off
setlocal
cd /d "%~dp0"

if not exist ".venv\Scripts\python.exe" (
    echo The project is not set up yet. Please run run_demo.bat once first.
    pause
    exit /b 1
)

echo Dashboard: http://127.0.0.1:8000   (press CTRL+C to stop)
echo (The vulnerable website should also be running - use start_website.bat.)
start "" "http://127.0.0.1:8000"
.venv\Scripts\python.exe dashboard\app.py

endlocal

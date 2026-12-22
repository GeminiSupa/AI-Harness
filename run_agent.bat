@echo off
setlocal
cd /d "%~dp0"

if not exist ".venv\Scripts\python.exe" (
    echo The project is not set up yet. Please run run_demo.bat once first.
    pause
    exit /b 1
)

echo Running the agent in this window (no dashboard).
echo The vulnerable website must already be running on http://127.0.0.1:5000
echo.
echo The brain is whatever is set in agent\config.py (BRAIN = "script" or "model").
echo.
.venv\Scripts\python.exe agent\agent_loop.py
echo.
pause
endlocal

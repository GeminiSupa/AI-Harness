@echo off
setlocal
cd /d "%~dp0"

if not exist ".venv\Scripts\python.exe" (
    echo The project is not set up yet. Please run run_demo.bat once first.
    pause
    exit /b 1
)

echo Building a fresh database, then starting the vulnerable website ...
.venv\Scripts\python.exe targets\vuln_app\init_db.py
echo.
echo Vulnerable website: http://127.0.0.1:5000   (press CTRL+C to stop)
.venv\Scripts\python.exe targets\vuln_app\app.py

endlocal

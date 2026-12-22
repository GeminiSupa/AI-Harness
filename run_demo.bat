@echo off
setlocal
cd /d "%~dp0"

echo ============================================================
echo   SQL-Injection Assessment Agent  -  one-click demo
echo ============================================================
echo.

REM --- 1. Create the virtual environment if it does not exist ---
if not exist ".venv\Scripts\python.exe" (
    echo [1/5] Creating virtual environment .venv ...
    python -m venv .venv
    if errorlevel 1 (
        echo ERROR: could not create the virtual environment.
        echo Make sure Python is installed and on PATH ^(try: python --version^).
        pause
        exit /b 1
    )
) else (
    echo [1/5] Virtual environment already exists.
)

set "PY=.venv\Scripts\python.exe"

REM --- 2. Install the Python packages ---
echo [2/5] Installing requirements ...
"%PY%" -m pip install --quiet --disable-pip-version-check -r requirements.txt
if errorlevel 1 (
    echo ERROR: installing the Python packages failed.
    pause
    exit /b 1
)

REM --- 3. Build a fresh practice database ---
echo [3/5] Building the practice database ...
"%PY%" targets\vuln_app\init_db.py

REM --- 4. Start the vulnerable website in its own window ---
echo [4/5] Starting the vulnerable website ^(http://127.0.0.1:5000^) ...
start "Vulnerable Website (port 5000)" "%PY%" targets\vuln_app\app.py

REM --- 5. Start the dashboard in its own window ---
echo [5/5] Starting the dashboard ^(http://127.0.0.1:8000^) ...
start "SQLi Agent Dashboard (port 8000)" "%PY%" dashboard\app.py

REM give the two servers a few seconds to start, then open the dashboard page
timeout /t 4 /nobreak >nul
start "" "http://127.0.0.1:8000"

echo.
echo ============================================================
echo   Everything is running.
echo     Vulnerable website : http://127.0.0.1:5000
echo     Dashboard          : http://127.0.0.1:8000  (opening now)
echo.
echo   On the dashboard, pick a brain and press "Run assessment".
echo     Script brain : needs nothing extra, always works.
echo     AI model     : Ollama must be running with the model
echo                    'sqli-agent-v3' installed (see README).
echo.
echo   To STOP: close the two new windows titled
echo   "Vulnerable Website" and "SQLi Agent Dashboard".
echo ============================================================
echo.
pause
endlocal

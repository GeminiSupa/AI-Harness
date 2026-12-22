@echo off
REM ===================================================================
REM  Start the password-protected public link to your local AI model.
REM  Double-click this file on the HOME PC (the one with the model).
REM  Two black windows will open. KEEP THEM OPEN and keep this PC ON.
REM ===================================================================
setlocal
cd /d "%~dp0"

REM Read your secret password from password.txt (not shown on screen).
set /p GATE_PASS=<password.txt
set GATE_USER=maaz
set GATE_PORT=8080
set OLLAMA_URL=http://127.0.0.1:11434

echo Starting the password gate...
start "Password Gate (keep open)" "d:\Uni\Information Security Project\.venv\Scripts\python.exe" gatekeeper.py

REM give the gate a moment to come up
ping -n 3 127.0.0.1 >nul

echo Starting the Cloudflare tunnel...
echo.
echo   ====================================================
echo    YOUR PUBLIC LINK will appear in the OTHER window,
echo    in a box, looking like:
echo        https://something-random.trycloudflare.com
echo   ====================================================
echo.
start "Cloudflare Tunnel (your link is in here)" cloudflared.exe tunnel --url http://127.0.0.1:8080 --no-autoupdate

echo Both started. To STOP later: just close both black windows.
echo (Reminder: the link CHANGES every time you restart the tunnel.)
pause

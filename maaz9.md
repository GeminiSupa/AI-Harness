# Day 9 — 2026-12-22

## Goal today: make the project easy to run (one click + a web dashboard), and get the AI model onto my other PC

### Moved the AI model to Google Drive
- The AI model file (`sqli-agent-v3.gguf`, about 8.5 GB) is too big for GitHub, so I
  need another way to carry it to the lab PC.
- We copied the model's data file out of Ollama's store into my Downloads folder and
  renamed the copy to `sqli-agent-v3.gguf`. (We avoided the OneDrive Desktop folder on
  purpose, so OneDrive would not try to auto-sync 8.5 GB.)
- I uploaded it to Google Drive (folder "infosec model"). Confirmed it is there. On the
  lab PC I will download it, put it in the `model/` folder, and run
  `ollama create sqli-agent-v3 -f Modelfile.sqli-agent-v3`.
- After the upload finished I can delete the local copy to get my disk space back.

### Built one-click batch files (Windows)
- So I do not have to type commands at the lab, we made four double-click files:
  - `run_demo.bat` — does EVERYTHING: makes the virtual environment, installs the
    packages, builds the database, starts the practice website, starts the dashboard,
    and opens the dashboard in my browser.
  - `start_website.bat` — start only the practice website.
  - `start_dashboard.bat` — start only the dashboard.
  - `run_agent.bat` — run the agent in a plain terminal.

### Built a web dashboard (a front-end to interact with the agent)
- New file `dashboard/app.py` — a small Flask web page at http://127.0.0.1:8000.
- What it does: I pick a brain (Script or AI model) and press "Run assessment". It runs
  the real agent and shows every step LIVE on the page (Thought / Command / Observation),
  then shows the final report (VULNERABLE or not, and the stolen flag).
- How it streams live: it uses "Server-Sent Events" (SSE = a one-way channel from the
  server to the browser that stays open), so each new line appears the moment the agent
  prints it. The dashboard does NOT contain any attack logic itself — all the real work
  still lives in `agent/`. It just runs the agent and displays its output.
- Two status dots show if the website (:5000) and the model server (:11434) are running.
- To let the dashboard choose Script vs AI model without editing a file each time,
  `config.py` now reads an environment variable `AGENT_BRAIN` (and falls back to the
  value in the file if that variable is not set).

### Two real bugs I found and fixed while testing
1. **Stale report bug:** if the agent crashed (for example the website was not running),
   the dashboard showed an OLD report from a previous run and falsely said "VULNERABLE".
   Fix: the dashboard now checks the report file's timestamp and only shows a report that
   THIS run actually produced; otherwise it says the run did not finish.
2. **Leftover website process:** Flask's debug "auto-reloader" was starting a second
   hidden process that kept holding port 5000 even after I closed the window, which would
   make the next run fail with "port already in use". Fix: I turned off just the reloader
   (`use_reloader=False`) so each window is one clean process that stops when closed.

### Tested it end-to-end
- Started the website + dashboard, ran a Script-mode assessment through the dashboard:
  it streamed the steps, confirmed the injection (database error leaked), stole the flag
  `CTF{sql_injection_confirmed}`, and produced a fresh "VULNERABLE" report. Then I shut
  everything down and confirmed no leftover processes.
- Updated the README "START HERE" guide with the one-click method and the dashboard.

### Next steps
- At the lab PC: run `run_demo.bat`, download the model from Google Drive for model mode.
- Keep Script mode as the reliable demo for the viva; show model mode as the AI brain.

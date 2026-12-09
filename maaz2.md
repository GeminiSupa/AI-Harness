# Day 2 — 2026-12-06

> ⏩ **START HERE WHEN I COME BACK.**
> Done so far: understood the training data, understood the harness idea, and
> **built the vulnerable practice website** (`targets/vuln_app/`). It works and the
> SQL injection is proven. The server is currently **stopped**.
>
> To run the practice site again (in a terminal):
> ```
> cd "d:/Uni/Information Security Project"
> ./.venv/Scripts/python.exe targets/vuln_app/init_db.py   # build/reset database
> ./.venv/Scripts/python.exe targets/vuln_app/app.py       # start site, then open http://127.0.0.1:5000
> ```
>
> **Next decision to make:** the "fork" — does the AI agent run real shell commands
> (in Kali Linux), or just reason while our Python does the web testing?
> **Then:** start building the harness (`agent_loop.py`) that drives the AI against
> the practice site. (Optional: a walkthrough of *why* the code is vulnerable and
> what the safe version looks like — good viva material.)

Focused on actually *understanding* the training data (not just having it).

## What I did / learned today

- **Downloaded and looked at the real dataset file** myself. The raw `.jsonl` file
  looked like a mess — that's normal, because that format is made for machines to
  read, not people. I don't need to read it raw.

- **Got the data explained in plain language.** Key words I now understand:
  - *Conversation* = one complete practice hacking session. There are 535 of them.
  - *Message* = one single turn inside a conversation (28,731 total).
  - *Roles* = system (the rulebook), user (gives the goal + reports results),
    assistant (the AI agent that reasons and runs one command).
  - *Trajectory* = the whole chain of steps from start to goal.
  - *Token* = a small piece of text the AI reads (~4 letters); our AI reads up to 8192.

- **Walked through one real example (conversation #335)** — a real SQL injection:
  scan the machine → find a website → add a `'` to test it → database error proves
  the weakness → use `sqlmap` to list the database, the tables, and dump the `user`
  table → got real usernames and passwords → log in as root. This is basically the
  thing my whole project is about, and I understood it.

- **Cleared up my confusions:**
  - The "action space" list is just a *count* of commands that appear in the
    examples. It does NOT limit what the AI can do. I was worried it restricted the
    model — it doesn't.
  - "SQL injection" is one specific type inside the broader family "web injection".
    For my project I only care about SQL injection.
  - I do NOT need to be a SQL-injection expert (like the AlphaGo team weren't Go
    champions) — but for the viva I should be comfortable with the basics, and I'm
    getting there.
  - The agent's natural home is a Kali Linux environment (Linux with security tools
    like nmap and sqlmap pre-installed). I'm on Windows, so later we'd run Kali via
    WSL or a virtual machine.

- **Made things readable:** learned I can press **Ctrl+Shift+V** in VS Code to see
  `.md` files as clean formatted pages instead of raw symbols.

- **Saved my profile** into `CLAUDE.md` so future sessions explain things simply,
  define every term, and avoid idioms (English is my second language).

- **Rewrote the dataset report** (`docs/phase1_dataset_report.md`) in beginner-
  friendly language with a small dictionary and the worked example.

- **Understood how the agent is controlled (the "harness").** Key ideas I now get:
  - The AI model (LLM) can only **produce text** — it cannot touch the computer.
    It *proposes* a command; it cannot run anything itself.
  - The **harness** is the program (for us, a Python file, `agent_loop.py`) that
    does the real work: it asks the AI for its next step, reads the text, actually
    runs the command, captures the result, feeds it back to the AI, and loops.
  - The harness is also the "boss" that decides when to STOP.
  - Claude Code / Cursor / Antigravity are big general harnesses. **We will build
    our own small, specific harness** for this project.
  - Good analogy: the AI is a smart consultant on the phone who can only talk; the
    harness is the assistant at the keyboard who actually types the commands, reads
    the screen back, and ends the call.

- **Decided how stopping works (concept level):**
  - The *harness* decides success, by reading the result and checking for proof of
    SQL injection (not relying on the AI to say "done").
  - A run ends in one of three ways: (1) weakness confirmed, (2) hit a step limit
    (suggested ~20–30 steps), or (3) hit a time limit (suggested ~5 min).
  - To avoid repeating itself: step limit (safety net) + remembering commands
    already tried + feeding history back so it "sees" what it did.
  - The step limit is a safety net, NOT a muzzle — set high enough that a real
    solution still fits. Because I build the practice site, I know the right answer,
    so I can verify the agent found it and measure its success rate.

- **Learned what the "fork" means** (a decision point with two options), for how the
  harness runs the AI's commands:
  - Path 1: run the AI's real shell commands in a Kali Linux environment (matches
    the training data, needs a Linux setup + safety rules).
  - Path 2: AI only reasons, and our Python code does the actual web testing
    (safer, but more glue code). To be decided when we build `agent_loop.py`.

## Blockers / open questions
- Dataset is small (6.49 MB) and only ~15% touches SQL injection — fine for Phase 1,
  but real SQL-injection skill is later work (my own practice data).

- **Built the deliberately-vulnerable practice website** (my first real build step).
  Files live in `targets/vuln_app/`:
  - `app.py` — a small fake online shop (Python + Flask) with a login page and a
    product search. It has SQL injection weaknesses *on purpose*. Runs only on
    127.0.0.1 (my own machine), so it is safe.
  - `init_db.py` — builds `database.db` (a one-file SQLite database) with 3 fake
    users, 4 products, and 1 secret flag (`CTF{sql_injection_confirmed}`).
  - Set up a **virtual environment** (`.venv`) = a private folder holding this
    project's Python packages, so the system Python stays clean. Installed Flask
    3.1.3 into it.
  - To run: `init_db.py` once, then `app.py`, then open http://127.0.0.1:5000.
- **Proved the weakness works** (tested with curl):
  - Sending a single quote `'` made the site show a database error = proof it's
    injectable.
  - A "UNION injection" made the product search also dump the `users` table — I
    could read every username and password.
  - Same trick stole the secret flag.
  - On the login page, username `admin' -- ` with any password logged me in as
    admin (the `--` is a SQL comment that skips the password check).
- New words I learned: UNION (glues a second query's results onto the first),
  `--` (a SQL comment that makes the database ignore the rest of the line),
  virtual environment, SQLite (a database that lives in a single file).

- **Decided: the agent runs inside an isolated virtual machine (VM), not on my real
  computer.** Reason: safety. A VM is a separate, sealed computer running inside
  mine; programs in it cannot touch my real files. My real computer = the "host";
  the VM = the "guest". This is called "sandboxing". Good viva point.
  - This also settled the earlier "fork": because the VM makes it safe, the agent
    will run **real shell commands** (Path 1), which also matches the training data.
  - Plan: a VirtualBox VM (free) running Kali Linux; both the practice website and
    the agent run inside that VM.
  - Still to decide later: where the heavy AI model actually runs (inside the VM on
    CPU, or on a free cloud GPU that the in-VM agent talks to).
  - New words: virtual machine (a computer inside my computer), host (my real PC),
    guest (the VM), isolation/sandbox (sealed off so it can't touch my files),
    VirtualBox (free software that runs VMs).

- **Started the VM setup.** Checked my computer: 32 GB RAM (plenty), Hyper-V off
  (good), but `C:` only has ~25 GB free so the VM must live on `D:` (207 GB free),
  and CPU virtualization looked **OFF** (I need to enable "SVM Mode" in the BIOS).
  - Downloaded **VirtualBox 7.2.22** installer and the **Kali 2026.3 pre-built
    VirtualBox image** into `D:\VM-Setup\` (Kali is a ready-made VM, so no long
    install — just import it).
  - Wrote a beginner step-by-step guide: `docs/vm_setup_guide.md`.
  - New words: BIOS/UEFI (settings screen before Windows starts), SVM Mode (AMD's
    name for CPU virtualization), `.7z` (a compressed archive), `.vbox` (VM
    settings file), `.vdi` (the VM's virtual hard disk), checksum (a fingerprint
    that proves a download is complete and genuine).

## Next steps
- Enable CPU virtualization (SVM Mode) in the BIOS if Task Manager shows it OFF.
- Install VirtualBox, unpack the Kali `.7z`, and add the VM (all in `docs/vm_setup_guide.md`).
- Boot Kali (login kali/kali), update it, then copy the practice website into the VM.
- Then start building the harness (`agent_loop.py`) that drives the AI against the
  practice site, inside the VM.

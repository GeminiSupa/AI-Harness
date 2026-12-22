# Local SQLi Vulnerability Assessment Agent

> # 🚀 START HERE — complete guide to install and run this project
>
> **If you just cloned this and want to run it, read this whole section top to bottom.**
> It has every step, including how to move the AI model between computers. No prior
> knowledge is assumed. (Tip: in VS Code press **Ctrl+Shift+V** to read this nicely.)
>
> ## Two ways to run it
> - **Script mode** — a fixed list of known-good attacks. **Works immediately after
>   cloning**, no AI model needed. Use this first to prove everything works.
> - **Model mode** — the fine-tuned AI chooses each attack. Needs the AI model, which
>   is **not** in GitHub (it is about 8.5 GB). See Step 7.
>
> ## 🖱️ Easiest way — one click, with a web dashboard (Windows)
> After you have done **Step 1** (install Python; install Ollama only if you want model
> mode), just **double-click `run_demo.bat`** in the project folder. It sets up
> everything for you — makes the virtual environment, installs the packages, builds the
> database, starts the practice website, starts the dashboard, and opens it in your
> browser. Then on the dashboard page:
> 1. Pick a **brain**: *Script* (always works) or *AI model* (needs Ollama + the model).
> 2. Press **Run assessment** and watch each step appear live.
> 3. The final report (VULNERABLE / not, plus the stolen flag) shows at the bottom.
>
> Two small dots on the page tell you if the website (:5000) and the model server
> (:11434) are running (green = running, red = not). To stop everything, close the two
> new windows titled *"Vulnerable Website"* and *"SQLi Agent Dashboard"*.
>
> **The batch files (double-click any of them on Windows):**
> - `run_demo.bat` — the all-in-one above (website + dashboard + browser).
> - `start_website.bat` — start only the practice website.
> - `start_dashboard.bat` — start only the dashboard.
> - `run_agent.bat` — run the agent in a terminal (no dashboard; uses the brain set in `config.py`).
>
> If you prefer to understand each step yourself (good for the viva), use the manual
> Steps 2–7 below instead — they do exactly the same things by hand.
>
> ## Step 0 — What the folders are (so you know what you are looking at)
> ```
> AI-Harness/
> ├─ README.md              this file (start here)
> ├─ requirements.txt       the Python packages to install
> ├─ run_demo.bat           ONE-CLICK: set up + start website + dashboard (Windows)
> ├─ start_website.bat      start only the practice website (Windows)
> ├─ start_dashboard.bat    start only the web dashboard (Windows)
> ├─ run_agent.bat          run the agent in a terminal (Windows)
> ├─ dashboard/             THE WEB FRONT-END (a page to run the agent and watch it live)
> │  └─ app.py              a small Flask app; runs the agent and streams its output
> ├─ agent/                 THE AGENT (the tool that does the attacking)
> │  ├─ agent_loop.py       the main program: the attack loop + report writer
> │  ├─ config.py           SETTINGS you change (script vs model mode, target, limits)
> │  ├─ model_brain.py      talks to the AI model
> │  ├─ executor.py         runs the AI's commands SAFELY (localhost only, no shell)
> │  └─ analyzer.py         decides if an attack worked (error leaked / flag stolen)
> ├─ targets/vuln_app/      THE PRACTICE WEBSITE (the thing being attacked)
> │  ├─ app.py              the fake vulnerable shop "ShopSmart"
> │  └─ init_db.py          builds its database (run once)
> ├─ model/                 AI training + the recipe to rebuild the model
> │  ├─ train_sft.ipynb     the Kaggle notebook that trained the AI (optional)
> │  ├─ generate_sqli_data.py  makes training examples (optional)
> │  └─ Modelfile.sqli-agent-v3  recipe to rebuild the model on a new PC (Step 7)
> ├─ reports/               the agent writes its report here (agent_report.md)
> ├─ docs/                  extra guides (Kaggle training, VM setup, dataset report)
> ├─ tools/remote-access/   OPTIONAL: reach the model from another location
> ├─ maaz1.md … maaz8.md    my day-by-day work diary
> └─ VIVA_PREP_COMPLETE.docx, PROJECT_MASTER_REFERENCE.md, …   study/reference docs
> ```
> Not in GitHub (you recreate each — see Step 9): `.venv/`, `database.db`, `data/`,
> and the AI model.
>
> ## Step 1 — Install the prerequisites (once per PC)
> - **Git** — https://git-scm.com  (downloads the code)
> - **Python 3.11 or newer** — https://www.python.org  (on Windows, TICK "Add Python to PATH" during install)
> - **Ollama** — https://ollama.com  (only for model mode; runs the AI model)
>
> ## Step 2 — Download (clone) the project
> ```
> git clone https://github.com/GeminiSupa/AI-Harness.git
> cd AI-Harness
> ```
>
> ## Step 3 — Make a virtual environment and install the packages
> A **virtual environment** is a private folder holding this project's Python packages.
>
> **Windows (PowerShell):**
> ```
> python -m venv .venv
> .venv\Scripts\Activate.ps1
> pip install -r requirements.txt
> ```
> (If PowerShell blocks activation, run once: `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`, then try again.)
>
> **Linux / macOS:**
> ```
> python3 -m venv .venv
> source .venv/bin/activate
> pip install -r requirements.txt
> ```
>
> ## Step 4 — Build the practice database
> ```
> python targets/vuln_app/init_db.py
> ```
>
> ## Step 5 — Start the practice website (keep this terminal open)
> ```
> python targets/vuln_app/app.py
> ```
> Then open **http://127.0.0.1:5000** in a browser to see the "ShopSmart" shop.
>
> ## Step 6 — Run the agent in SCRIPT mode (works right now)
> Open `agent/config.py` and make sure it says `BRAIN = "script"`. Then, in a **second**
> terminal (with the virtual environment activated):
> ```
> python agent/agent_loop.py
> ```
> Windows tip: if you see a text/encoding error, first run `set PYTHONUTF8=1`, then the
> command again. It should confirm the injection and steal the flag
> `CTF{sql_injection_confirmed}`, and write `reports/agent_report.md`. That is success.
>
> ## Step 7 — Run in MODEL mode (the AI brain), including MOVING the model
> The AI model is ~8.5 GB, too big for GitHub. Move it with Google Drive (or a USB drive).
>
> **7a. On the PC that already has the model — export the model file.**
> Find where the model file is:
> ```
> ollama show sqli-agent-v3 --modelfile
> ```
> Look at the `FROM` line; it points to a file. On the original PC it is:
> ```
> D:\OllamaModels\blobs\sha256-c0ed756ee781e3260511c031f5ee58bdd3b168d0683075bbcb30a5a6b3d7d91b
> ```
> Copy that file and rename the copy to `sqli-agent-v3.gguf` (PowerShell):
> ```
> Copy-Item "D:\OllamaModels\blobs\sha256-c0ed756ee781e3260511c031f5ee58bdd3b168d0683075bbcb30a5a6b3d7d91b" "$HOME\Desktop\sqli-agent-v3.gguf"
> ```
> Then **upload `sqli-agent-v3.gguf` to your Google Drive**.
>
> **7b. On the new PC — download and rebuild the model.**
> 1. Download `sqli-agent-v3.gguf` from Google Drive. (If Drive says it cannot scan a
>    large file, click **Download anyway**.)
> 2. Put the downloaded `sqli-agent-v3.gguf` inside the project's `model/` folder, next
>    to `Modelfile.sqli-agent-v3`.
> 3. Make sure Ollama is installed and running, then:
> ```
> cd model
> ollama create sqli-agent-v3 -f Modelfile.sqli-agent-v3
> cd ..
> ```
> 4. Confirm: `ollama list` should now show `sqli-agent-v3`.
>
> **7c. Run the agent with the AI.**
> In `agent/config.py` set:
> ```
> BRAIN = "model"
> MODEL_NAME = "sqli-agent-v3"
> ```
> Then start the website (Step 5) and run the agent (Step 6). Honest note: model mode is
> inconsistent run-to-run (it is a small local model); script mode is the reliable demo.
>
> ## Step 8 — Troubleshooting
> - **"python is not recognized"** → Python is not on PATH; reinstall it and tick "Add
>   Python to PATH", or type `py` instead of `python`.
> - **PowerShell blocks activation** → run `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` once.
> - **"Address already in use" / port 5000 busy** → something else uses port 5000; close
>   it, or change the port in `targets/vuln_app/app.py` AND `TARGET_URL` in `agent/config.py`.
> - **Garbled / encoding error on Windows** → run `set PYTHONUTF8=1` before the python command.
> - **Model mode: "could not reach the model"** → Ollama is not running, or the name in
>   `config.py` does not match `ollama list`.
>
> ## Step 9 — What is NOT in GitHub (and how to get it back)
> | Thing | Why left out | How to recreate |
> |---|---|---|
> | `.venv/` | big, machine-specific | Step 3 |
> | `targets/vuln_app/database.db` | generated | Step 4 |
> | `data/` (training data) | large; only needed to re-train | re-download from Hugging Face (see `docs/`) |
> | the AI model (`sqli-agent-v3`, ~8.5 GB) | far too big for GitHub | Step 7 (Google Drive / USB) |
> | `kaggle.json`, `password.txt`, `cloudflared.exe` | secrets / big binary | only for training or the optional remote-access tool |
>
> ---
>
> _The rest of this README is the project's design document (why it was built this way).
> You do not need it to run the project._
>
> ---

A fully local, black-box AI **agent** that autonomously assesses **locally-hosted,
self-built vulnerable web applications** for SQL-injection (SQLi) weaknesses and
produces a vulnerability report. Built as a semester project for an Information
Security course.

> This README is the **single source of truth** for the project. (It replaces an
> earlier `PROJECT_BRIEF.md`, which has been folded in here and deleted.)

> ⚠️ **Scope & ethics — read first.**
> This is a security-research / learning project for **authorized testing only**.
> - All target web apps are built by me and run on my own machine (`localhost`).
> - The agent is **only ever pointed at `127.0.0.1` / `localhost` targets I own.**
> - It is **never** run against any website, server, or system I do not own.
> - A host allowlist is enforced in code (see `config.py`) so the agent refuses
>   non-local targets by default.
> - The agent's actions are bounded to **confirming** a weakness exists (minimal
>   proof, e.g. retrieving one marker value), not maximal data extraction — it is
>   an assessment tool, not a data-exfiltration tool.
> - The agent operates **black-box**: it has no access to the target app's source
>   code, exactly as a real external tester would.

---

## What it does

- **Input:** a local URL and its endpoints (black-box — the agent is *not* given
  the app's source code).
- **Process:** explores the app for injectable inputs (query params, form fields),
  reasons about which SQLi technique to try (error-based, boolean-based,
  time-based), issues a probe, reads the response, and decides its next step —
  an iterative **observe → think → act** loop, not a fixed script.
- **Output:** a structured vulnerability report (JSON + human-readable Markdown/HTML)
  listing each finding with evidence, injection type, affected parameter, and severity.
- **Scope:** **discovery and confirmation only.** No remediation / no auto-fixing,
  and no extraction beyond what's needed to prove a finding.

## What it is NOT

- Not a general-purpose internet scanner. Local targets only.
- Not a full exploitation framework (it confirms the vuln with minimal evidence;
  it does not dump whole databases or pivot further than needed to prove the
  finding).
- Not a single-shot classifier (see next section for why).

---

## Approach: why this is an agent, not just a classifier

An earlier framing of this project planned a rule-based / scikit-learn **response
classifier** (fixed logic: send known payloads, pattern-match the response). That
only solves half the problem — it can't adapt when a payload needs adjusting based
on how the app behaves.

Most public "SQL injection + ML" material (large Kaggle/Mendeley/IEEE datasets of
labeled queries) also solves the wrong problem: a **binary classification** of
"is this input malicious?" That is a *defensive* task and a single-shot label — it
does not apply here.

This project needs an **agentic** model: one that takes an action, observes the
result, and decides the next action — a **sequential decision-making loop**, the
way a human tester works. That drives a two-phase training plan:

1. **Phase 1 — SFT (Supervised Fine-Tuning)** *(current sprint).*
   Fine-tune a model on recorded examples of real security-assessment walkthroughs
   (situation → thought → command → result) so it learns to imitate the general
   pattern of reasoning through an assessment.
2. **Phase 2 — RL / RLVR (Reinforcement Learning from Verifiable Rewards)**
   *(planned follow-on, after Phase 1 works end-to-end).*
   Let the Phase-1 model practice against my own local test app, with each attempt
   automatically scored pass/fail (did it correctly confirm a known, intentionally
   planted weakness?), and adjust the model from that feedback.
   Reference implementations to draw on: Pentest-R1, PrivEsc-LLM, AutoPenBench,
   InterCode-CTF, CTF-Dojo.

A lightweight classifier (scikit-learn or a small transformer) may still be used
*inside* the agent as **one signal** the analyzer step consults when judging
whether a response looks like a successful injection — but it is a component, not
the whole design.

---

## Base model choice (Phase 1)

**Primary: `fdtn-ai/Foundation-Sec-8B-Instruct`** — Cisco Foundation AI's
security model. It is **Meta Llama 3.1 8B** with continued pretraining on a curated
**cybersecurity corpus**, then instruction/chat-tuned. It already carries
security-domain priors (CVEs, exploits, pentest language) that a general-purpose
model lacks — the right prior for a SQLi pentest agent, and a stronger story for an
Information Security course.

**Fallback: `unsloth/gemma-3n-E4B-it`** — general-purpose, but matches a published
Unsloth recipe for the exact training dataset below (lowest-risk, fastest to a
working pipeline). Use this only if the free GPU gives trouble with the 8B model.

**Stretch alternative:** `fdtn-ai/Foundation-Sec-8B-Reasoning` — Cisco's reasoning
variant that emits explicit Thought traces (a natural match for the
Thought → Command format), reportedly competitive with much larger models on
security benchmarks. Newer and fiddlier to fine-tune/serve, so not the primary for
a 2-week sprint.

Both 8B Foundation-Sec and the ~4B-effective Gemma fine-tune comfortably in 4-bit
QLoRA on a free 16 GB GPU.

---

## Architecture (all runs locally on my machine)

```
┌─────────────────────────────────────────────────────────────┐
│  MY LAPTOP (everything is local at runtime)                   │
│                                                               │
│   ┌───────────────┐        HTTP         ┌─────────────────┐   │
│   │  SQLi Agent    │ ─────────────────▶ │  Local vuln app │   │
│   │  (Python +     │ ◀───────────────── │  (Flask/Node)   │   │
│   │   fine-tuned   │     responses      │  127.0.0.1:5000 │   │
│   │   local model) │                    └─────────────────┘   │
│   │  1. Crawler    │                                          │
│   │  2. Agent loop │        ┌──────────────────────────┐     │
│   │     (observe → │ ─────▶ │  Fine-tuned local model   │     │
│   │     think →    │ ◀───── │  (decides next action)    │     │
│   │     act)       │        └──────────────────────────┘     │
│   │  3. Analyzer   │                                          │
│   │  4. Reporter   │                                          │
│   └───────────────┘                                          │
│          │                                                    │
│          ▼                                                    │
│   report.json / report.md                                     │
└─────────────────────────────────────────────────────────────┘
```

The agent, the target app, and the fine-tuned model **all run on the same local
machine at inference time.** There is no cloud component at runtime. (Model
*training* happens once, for free, on Kaggle/Colab — see below — and the trained
adapter weights are downloaded and used locally.)

---

## Components

| # | Component     | Role |
|---|---------------|------|
| 1 | **Crawler**   | Finds endpoints, query params, and form fields on the local app. |
| 2 | **Agent loop**| The fine-tuned model reasons over each observation and decides the next probe to send — an iterative observe → think → act cycle, not a fixed payload list. |
| 3 | **Analyzer**  | Judges whether a response indicates SQLi: DB error strings, boolean differentials (true vs. false page), timing (for time-based blind), optionally assisted by a lightweight classifier. |
| 4 | **Reporter**  | Emits `report.json` and a readable `report.md` / `report.html`. |

---

## Tech stack (planned)

- **Language:** Python 3.11
- **HTTP:** `httpx` or `requests`
- **Crawling / HTML parsing:** `beautifulsoup4`
- **Agent model:** `fdtn-ai/Foundation-Sec-8B-Instruct` (fallback
  `unsloth/gemma-3n-E4B-it`), fine-tuned via **SFT + QLoRA** (4-bit) using the
  **Unsloth** library and Hugging Face **TRL**'s `SFTTrainer` — trained once on a
  free Colab/Kaggle GPU (local GPU is unusable for this), adapter weights
  downloaded and run locally at inference time.
- **Analyzer assist (optional):** `scikit-learn` classifier on request+response
  features, trained and run locally on CPU, no GPU needed.
- **Report:** `jinja2` templates → Markdown/HTML.
- **Target apps:** Flask (Python) deliberately-vulnerable mini-apps, plus DVWA
  (and/or sqli-labs) for validation.

### Dev machine (determines ML plan)
- CPU: Ryzen 5 5600X (6c/12t) — strong, runs the agent and any local classifier easily.
- RAM: 32 GB — ample.
- GPU: AMD Radeon R5 430, 2 GB — **not usable for model training** (too small, no
  CUDA). The local machine is for orchestration/scripting/inference only;
  fine-tuning is offloaded to a free cloud GPU and the adapter weights downloaded.

---

## Phase 1 training plan (SFT) — the current sprint

### Where training runs
- **Kaggle (preferred):** free **GPU T4 x2** (16 GB each) or P100 (16 GB), up to
  9 h/session, 30 h/week. More stable than Colab free tier.
- **Colab (fallback):** single T4 (16 GB), free tier, disconnects more
  aggressively.

### Dataset
- **`supersamdev/pentestr1-chat`** on Hugging Face (derived from the public
  academic `KHenryAegis/Pentest-R1`) — ~500+ real, multi-step pentest walkthroughs
  already converted to chat format (Thought → Command → Observation).
- **Known limitation:** it covers **general** penetration testing (priv-esc, web
  exploits, network attacks), **not SQLi-only**. It is the fastest path to a
  working, trainable pipeline. Narrowing to SQLi-specific data is explicit
  follow-up work — generate SQLi trajectories by running an agent / sqlmap against
  a local DVWA or sqli-labs target and recording the real request/response steps.

### Steps
1. Open a Kaggle notebook; enable accelerator **GPU T4 x2** and **Internet**.
2. `pip install unsloth`.
3. `datasets.load_dataset("supersamdev/pentestr1-chat")`; inspect 2–3 examples to
   confirm the Thought/Command/Observation chat format before training.
4. Load the base model in **4-bit** via Unsloth `FastLanguageModel.from_pretrained(...)`.
   (If using Foundation-Sec-8B, point at the `fdtn-ai/Foundation-Sec-8B-Instruct`
   weights and use the **Llama-3.1 chat template**, not Gemma's.)
5. Configure the **LoRA adapter — rank 16–32** to start (higher rank = more
   capacity but more VRAM; stay in 16–32 on a 16 GB GPU).
6. Run `SFTTrainer` for **2–3 epochs** over the ~500 examples. Expect roughly
   **1–3 hours** on a T4.
7. Save the **LoRA adapter weights only** (a few hundred MB — not the full model).

### Validation / smoke test
- Feed the fine-tuned model a target description and check that its
  Thought → Command output looks like genuine SQL-injection reasoning/commands,
  not generic chat.

### Definition of done for Phase 1
- Training pipeline runs end-to-end on Kaggle without errors.
- LoRA adapter weights saved and reloadable.
- Given a prompt describing a target, the model produces structured
  Thought → Command output that is at least **plausible pentesting reasoning**
  (it does **not** need to be SQLi-specific or fully correct yet — that is
  Phase 1.5 / Phase 2 work).

---

## Project layout (planned)

```
Information Security Project/
├── README.md               ← this file (single source of truth, kept updated)
├── CLAUDE.md               ← guidance for AI-assisted sessions + diary rules
├── maaz1.md, maaz2.md, …   ← per-day work diary (one file per working day)
├── docs/
│   ├── phase1_dataset_report.md  ← local analysis of the training data
│   ├── vm_setup_guide.md         ← beginner guide to set up the Kali VM
│   └── kaggle_training_guide.md  ← beginner guide to run the fine-tuning
├── .venv/                  ← private Python environment for this project
├── agent/
│   ├── config.py           ← [BUILT] settings + localhost-only allowlist
│   ├── analyzer.py         ← [BUILT] detection logic (error-based + flag; more later)
│   ├── agent_loop.py       ← [BUILT] the harness: observe → think → act loop + report
│   │                          (brain is a placeholder; the AI model plugs in later)
│   └── crawler.py          ← (future) auto-discover inputs to test
├── model/
│   ├── train_sft.ipynb     ← [BUILT] Phase 1: SFT fine-tune notebook (run on Kaggle)
│   ├── train_rl.ipynb      ← (future) Phase 2 (stretch): RLVR fine-tune
│   └── adapter_weights/    ← (future) trained LoRA adapter (downloaded, used locally)
├── targets/
│   └── vuln_app/           ← my deliberately-vulnerable Flask app
├── reports/                ← generated reports
└── data/                   ← training datasets
```

---

## Roadmap (2 weeks)

### Week 1 — core black-box agent
- [ ] Day 1–2: Build 1 deliberately-vulnerable Flask app (login + search endpoints).
- [ ] Day 2–3: Crawler + input discovery.
- [ ] Day 3–5: Phase 1 SFT fine-tune (Kaggle) + wire the agent loop to the model.
- [ ] Day 5–6: Reporter (JSON + Markdown). End-to-end demo working.
- [ ] Day 7: Test against DVWA to validate.

### Week 2 — evaluation + polish
- [ ] Day 8–9: Collect/log the agent's own trajectories against my vuln app.
- [ ] Day 9–11: (Stretch) Phase 2 RLVR fine-tune on Kaggle; compare against Phase 1 alone.
- [ ] Day 11–12: Compare imitation-only vs. practice-trained agent (success-rate metrics).
- [ ] Day 13: Final report generation + write-up.
- [ ] Day 14: Slack buffer / demo prep.

---

## Explicitly out of scope for this sprint (future phases)

- Phase 2: RL/RLVR training against a live local target with automatic
  success/failure scoring.
- Building a SQLi-specific trajectory dataset (via DVWA/sqli-labs + agent or
  sqlmap runs).
- Any deployment, external tool-calling harness, or integration beyond the agent
  loop + the fine-tuned model.

---

## Training data (options being considered)

1. **Public security-assessment walkthrough corpus** (`supersamdev/pentestr1-chat`,
   from the academic Pentest-R1 dataset) — for Phase 1 SFT. General, not SQLi-only;
   fastest path to a working pipeline.
2. **Self-generated** — run the agent against my own vuln apps and log
   `(observation, action, result)` trajectories. Most relevant data because it
   matches my actual task; used for Phase 2 and for narrowing to SQLi-specific
   behavior.
3. **Hybrid** — SFT on the public walkthrough corpus, then Phase 2 practice on
   self-generated local trajectories.

---

## Deliverables

- The agent (source).
- At least one deliberately-vulnerable local test app.
- A sample generated **vulnerability report**.
- A short write-up: approach, training results (metrics), limitations.

---

## Ground rules

- Target system is locally-hosted and owned by me. No testing against any system I
  do not own or have explicit authorization to test.
- The agent has no codebase/source access to its target — it operates black-box.
- **The agent runs inside an isolated virtual machine (VM), not on the host.** This
  sandboxes it so it can never touch the real machine's files. Both the practice
  website and the agent run inside the same VM.

## How the agent runs (decided)

- **Isolation:** a VirtualBox VM running **Kali Linux** (Linux pre-loaded with
  security tools such as `sqlmap`). The practice website and the agent both run
  inside this VM.
- **Action style ("the fork", decided):** the agent runs **real shell commands**
  (Path 1), which is safe because of the VM isolation and matches the training data.
  (The rejected alternative was: the model only reasons while Python does the HTTP
  probing.)
- **Open item:** where the fine-tuned model runs (inside the VM on CPU vs. on a
  free cloud GPU that the in-VM agent calls over the network) — to be decided.

---

## Status

- [x] Project scoped
- [x] README created (single source of truth; brief folded in)
- [x] Base model chosen (Foundation-Sec-8B-Instruct, Gemma fallback)
- [x] Training data downloaded + analyzed (see `docs/phase1_dataset_report.md`)
- [x] Vulnerable test app built (`targets/vuln_app/` — Flask shop with SQLi in search + login)
- [x] Harness completed (`agent/` — script + AI-model brains, safe command runner, analyzer, report)
- [x] Phase 1 SFT fine-tune done — adapter trained (loss ~1.82 → ~0.60), saved in `model/adapter_weights/`
- [x] Kali VM set up and project run inside it
- [ ] Serve the trained model (e.g. export to GGUF, run with Ollama) so it can drive the agent
- [ ] Crawler (auto-discover inputs)
- [ ] Smarter analyzer (unexpected-data, boolean-based, time-based)
- [ ] (Stretch) Phase 2 RLVR fine-tune
- [ ] Final report + write-up

_Last updated: 2026-12-12_

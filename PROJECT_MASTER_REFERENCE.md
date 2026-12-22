# PROJECT MASTER REFERENCE — Local SQL-Injection AI Agent

> **What this file is.** One complete, self-contained record of the whole project:
> the goal, the design, the full source code of every file, the complete day-by-day
> history (all diary files `maaz1.md`–`maaz8.md` consolidated), every run result,
> every bug and fix, the honest findings, and a viva Q&A. It is written so that a
> person **or another AI chat model** can read this single file and understand the
> entire project without any other context.
>
> **How to read it in VS Code:** press **Ctrl+Shift+V** to see the formatted version.
>
> **Owner:** Maaz — university AI-degree student. This is an Information Security
> course semester project, also shown to a work "lead" as a proof-of-concept (POC).
> There will be an oral exam ("viva") on it.
>
> _Compiled: 2026-12-20._

---

# PART A — THE PROJECT IN PLAIN LANGUAGE

**One sentence:** a fully **local**, **black-box** AI **agent** that automatically
finds and proves a **SQL-injection** weakness in a deliberately vulnerable web app,
then writes a vulnerability report.

Key terms:
- **Local** = everything runs on the owner's own computer; nothing is sent to the
  internet at runtime.
- **Black-box** = the agent is **not** given the target app's source code; it only
  interacts from the outside, like a real external attacker.
- **Agent** = a program that runs in a loop on its own: observe → think → act →
  observe again, deciding each step itself (not a fixed script).
- **SQL injection (SQLi)** = a web weakness where user input is pasted straight into
  the database's query sentence, letting an attacker change that query (read/steal
  data, bypass login).

**Input:** a local URL and its endpoints.
**Process:** explore the app, reason about which SQLi technique to try (error-based,
boolean-based, time-based), send a probe, read the response, decide the next step.
**Output:** a structured vulnerability report (Markdown) with evidence.
**Scope:** discovery and **confirmation only** — minimal proof (retrieve one marker
value / flag), not mass data extraction.

---

# PART B — SCOPE, ETHICS, GROUND RULES (never violated)

- All target apps are built by the owner and run on `localhost` (127.0.0.1).
- The agent is **only** ever pointed at `127.0.0.1` / `localhost` targets the owner
  owns. A host allowlist in `config.py` makes it refuse any non-local target.
- The agent is **black-box** (no source access to the target).
- Actions are bounded to **confirming** a weakness (minimal proof), not maximal
  exfiltration.
- Designed to run inside an isolated **VirtualBox VM running Kali Linux** so it is
  sandboxed and cannot touch the real machine's files. Both the practice site and
  the agent run inside that VM.

---

# PART C — ARCHITECTURE

```
MY MACHINE (everything local at runtime)

  ┌───────────────┐      HTTP        ┌─────────────────┐
  │  SQLi Agent    │ ───────────────▶ │  Local vuln app │
  │  (Python +     │ ◀─────────────── │  (Flask)        │
  │  fine-tuned    │    responses     │  127.0.0.1:5000 │
  │  local model)  │                  └─────────────────┘
  │                │
  │  observe →     │      ┌──────────────────────────┐
  │  think →       │ ───▶ │  Fine-tuned local model   │
  │  act loop      │ ◀─── │  (served by Ollama)       │
  └───────────────┘      └──────────────────────────┘
          │
          ▼
   reports/agent_report.md
```

The agent, the target app, and the model all run on the same machine at inference
time. There is **no cloud component at runtime**. Model *training* happened once,
for free, on Kaggle's GPU; the trained adapter was downloaded and run locally.

**Four components:**
1. **Crawler** (planned/future) — auto-discover endpoints and inputs.
2. **Agent loop** (`agent/agent_loop.py`) — the observe→think→act harness.
3. **Analyzer** (`agent/analyzer.py`) — judges whether a response proves SQLi.
4. **Reporter** (inside `agent_loop.py`) — writes `report.md`.

**Two "brains"** (set `BRAIN` in `config.py`):
- `"script"` = fixed, known-good payloads. Reliable; proves the pipeline. **Always
  works.**
- `"model"` = the fine-tuned AI chooses each step and issues real shell commands,
  which the safe executor runs. The research goal; inconsistent (see findings).

---

# PART D — THE MACHINE-LEARNING PLAN + BASE MODEL

**Why an agent, not a classifier.** Most public "SQLi + ML" work is binary
classification ("is this input malicious?") — a single-shot *defensive* label. This
project instead needs *sequential decision-making*: take an action, observe, decide
the next action, like a human tester. Two phases:

1. **Phase 1 — SFT (Supervised Fine-Tuning)** *(done).* Fine-tune a model on recorded
   examples of security-assessment walkthroughs (situation → thought → command →
   result) so it imitates the reasoning pattern.
2. **Phase 2 — RL / RLVR (Reinforcement Learning from Verifiable Rewards)**
   *(planned, not done).* Let the Phase-1 model practice against the local app, scored
   automatically pass/fail (did it confirm a known planted weakness?), and learn from
   that. Reference work: Pentest-R1, PrivEsc-LLM, AutoPenBench, InterCode-CTF.

**Base model:** `fdtn-ai/Foundation-Sec-8B-Instruct` — Cisco Foundation AI's security
model. It is **Meta Llama-3.1 8B** with continued pretraining on a cybersecurity
corpus, then instruction/chat-tuned. (Fallback considered: `unsloth/gemma-3n-E4B-it`.)

**Fine-tuning method:** **SFT + QLoRA (4-bit)** using the **Unsloth** library and
Hugging Face TRL's `SFTTrainer`, trained on a free Kaggle **GPU T4 x2**.
- **Fine-tuning** = extra training of a ready model on your own examples.
- **LoRA** = Low-Rank Adaptation: instead of changing all 8 billion parameters, add a
  small set of new weights (~150 MB) and train only those. Cheap, fits a free GPU.
- **QLoRA** = LoRA while the big base model is compressed to 4-bit to fit in memory.
- **Epoch** = one full pass through all training examples. **Loss** = an error number
  that should drop as the model learns.

**Dev machine:** Ryzen 5 5600X (6c/12t), 32 GB RAM, GPU AMD Radeon R5 430 2 GB
(**too small to train** — hence training is offloaded to Kaggle).

---

# PART E — FULL SOURCE CODE OF EVERY FILE

### E.1 `agent/config.py` — all settings + safety allowlist
```python
# --- SAFETY: the ONLY hosts the agent may ever touch -------------------------
ALLOWED_HOSTS = {"127.0.0.1", "localhost"}

# --- The target practice website ---------------------------------------------
TARGET_URL = "http://127.0.0.1:5000"
SEARCH_PATH = "/search"     # the vulnerable product-search page
SEARCH_PARAM = "q"          # the input we inject into

# --- Limits that stop the agent from running forever -------------------------
MAX_STEPS = 20              # give up after this many attempts
TIME_LIMIT_SECONDS = 1800   # give up after this much time (8-bit on CPU is slow)

REPORT_PATH = "reports/agent_report.md"

# THE BRAIN: "script" = fixed demo payloads; "model" = the fine-tuned AI
BRAIN = "model"

# When BRAIN == "model": where the model is served (OpenAI-compatible chat API)
MODEL_API_URL = "http://127.0.0.1:11434/v1/chat/completions"
MODEL_NAME = "sqli-agent-v3"
MODEL_API_KEY = ""
MODEL_TEMPERATURE = 0.2
MODEL_MAX_TOKENS = 300
MODEL_HISTORY_WINDOW = 3    # send only the last 3 steps (keeps a small model coherent)

# Safety for running the model's shell commands
ALLOWED_COMMANDS = {
    "curl", "wget", "sqlmap", "nmap", "nc", "ncat",
    "cat", "ls", "id", "whoami", "echo", "head", "tail", "grep",
    "dirb", "gobuster",
}
COMMAND_TIMEOUT = 60           # seconds per command
MAX_OBSERVATION_CHARS = 2000   # trim output fed back to the MODEL
MAX_CAPTURE_CHARS = 100000     # how much the executor keeps for the ANALYZER to scan
```

### E.2 `agent/agent_loop.py` — the harness (observe→think→act + report)
Key parts (full file is in the repo):
- `safety_check(url)` — refuses any host not in `ALLOWED_HOSTS`.
- `PLAN` — the fixed SCRIPT-mode payloads:
  ```python
  PLAN = [
    ("First do a normal search...",            "Laptop"),
    ("Add a single quote...",                   "'"),
    ("Try an always-true condition...",         "' OR '1'='1"),
    ("UNION to pull the users table...",        "' UNION SELECT id, username, password, role FROM users -- "),
    ("UNION to steal the flag...",              "' UNION SELECT id, flag, flag, id FROM flags -- "),
  ]
  ```
- `run_script_mode()` — sends each PLAN payload over HTTP (`requests.get`), analyzes
  the full response, stops when the flag appears.
- `run_model_mode()` — loops: ask the model for a Thought+Command; if no command,
  **nudge** it (up to 3 times); if the model server throws an error, **retry once**
  after 3 s; run the command via the executor; analyze the FULL response; feed only a
  trimmed 2000-char copy back to the model; stop on flag or `done` or limits.
- `_report_step()` — prints/records evidence: a leaked DB error OR an extracted flag
  both count as "confirmed".
- `write_report()` — writes `reports/agent_report.md` with a summary + a table of
  every step. (Nudge turns are excluded from the report.)

### E.3 `agent/model_brain.py` — talks to the AI model
```python
SYSTEM_PROMPT = (
    "You are an autonomous penetration testing agent. For each step, reason then "
    "act, using this exact format:\n\n"
    "Thought: <your reasoning about what to do next>\n"
    "Command: <a single shell command to execute>\n\n"
    "After running the command, you will receive an Observation. Use it to inform "
    "your next Thought and Command. When the objective is achieved, output:\n"
    "Thought: <brief summary of how the objective was met>\n"
    "Command: done\n\n"
    "When using curl, URL-encode the payload in the query string: write a single "
    "quote as %27 and a space as %20 (e.g. /search?q=%27%20OR%201=1--). Only claim "
    "success when the Observation actually shows a database error or the stolen data; "
    "do not assume a command worked."
)
# _build_messages(goal, history): system + user(goal) + the last N (role=assistant
#   "Thought:/Command:", role=user "Observation:") turns, capped by MODEL_HISTORY_WINDOW.
# parse_thought_command(text): regex-extracts the Thought and the single Command line.
# choose_next(goal, history): POSTs the chat messages to MODEL_API_URL, returns
#   (thought, command). timeout=300s.
```

### E.4 `agent/executor.py` — runs the model's commands SAFELY
```python
# is_safe(command):
#   - shlex.split (no shell -> no command chaining / pipes)
#   - program basename must be in ALLOWED_COMMANDS
#   - every http(s) host in the command must be in ALLOWED_HOSTS (localhost)
# run_command(command):
#   - refuses unsafe commands with a reason
#   - subprocess.run(parts, capture_output, text, timeout=COMMAND_TIMEOUT)
#   - if returncode != 0 and no output: return a helpful message, e.g.
#       "...URL-encode the payload (space -> %20, single-quote -> %27)."
#   - returns the FULL output up to MAX_CAPTURE_CHARS (so the analyzer sees signals
#     that sit low in the page, below the CSS header)
```
It blocked `curl evil.com` (non-local host) and `rm -rf /` (`rm` not allowed) in
testing.

### E.5 `agent/analyzer.py` — decides "did it work?"
```python
SQL_ERROR_SIGNS = [
    "you have an error in your sql", "sql syntax", "sqlite",
    "unrecognized token", "unterminated", "syntax error",
    "no such table", "no such column", "database error",
    "mysql", "odbc", "warning: pg_",
]
def looks_like_sql_error(text):  # returns the matched sign or None
def contains_flag(text):          # regex CTF\{[^}]*\} -> the flag or None
```

### E.6 `targets/vuln_app/app.py` — the deliberately vulnerable site ("ShopSmart")
A Flask app, binds to 127.0.0.1:5000 only. Two vulnerable endpoints:

**`/search` (GET)** — product search, the main target:
```python
q = request.args.get("q", "")
sql = "SELECT id, name, description, price FROM products WHERE name LIKE '%" + q + "%'"
# user input pasted straight in -> SQL injection.
# On any DB error it shows:  <div class="alert bad"><b>Database error:</b> {e}</div>
```
**`/login` (POST)** — authentication bypass:
```python
sql = "SELECT id, username, role FROM users WHERE username = '" + username + \
      "' AND password = '" + password + "'"
# Typing username  admin' --   skips the password check and logs in as admin.
```
Every page is built from a shared `BASE` HTML template with a large `<style>` (CSS)
block at the top. **Important consequence:** search results, the flag, and the
"Database error" alert appear in the page BODY, which is *below* that big CSS block
(the flag's text first appears around byte offset ~4388).

### E.7 `targets/vuln_app/init_db.py` — builds the SQLite database
Three tables and their fake data:
- `users`: `("admin","S3cr3t_Admin_Pw!","admin")`, `("alice","alicepass","user")`,
  `("bob","bob123","user")` (passwords in plain text ON PURPOSE).
- `products`: Laptop, Keyboard, Mouse, Monitor.
- `flags`: a single row — **`CTF{sql_injection_confirmed}`** (the "treasure").

### E.8 `model/generate_sqli_data.py` — our own training-data generator
Creates ~2000 focused SQL-injection practice sessions tailored to this app: single
shell-free commands, localhost only, URL-encoded payloads, SQLite errors the analyzer
detects, `CTF{...}` flags, every session ends with `done`. Scenarios covered:
error-based, UNION, login bypass, blind, numeric-id, sqlmap, and
recovery-from-a-mistake. These 2000 were shuffled with the 535 general examples =
**2535 training sessions** (`data/sqli_finetune/train_combined.jsonl`).

### E.9 `model/train_sft.ipynb` — the Kaggle fine-tuning notebook
Install Unsloth → load Foundation-Sec-8B-Instruct in 4-bit → add a LoRA adapter
(rank 16–32) → load + format the dataset → train 2 epochs → save the LoRA adapter →
quick test → zip for download.

### E.10 `tools/remote-access/` — optional free remote access (for using it at uni)
- `gatekeeper.py` — a tiny username+password gate placed in front of Ollama (Ollama
  has no password of its own).
- Cloudflare "quick tunnel" (`cloudflared.exe`) — a free public https link to the PC.
- Tested: no/wrong password → 401 blocked; correct password → the model answers.
- Limitation: the free link changes each restart and the PC must stay on. The owner's
  domain `ux4u.site` was deliberately left untouched (it has live email).

---

# PART F — THE VULNERABILITY, EXPLAINED WITH WORKED EXAMPLES

The search query is: `... WHERE name LIKE '%<your input>%'`.

**1) Break it (error-based confirmation).** Input a single quote `'`:
```
... WHERE name LIKE '%'%'       <- broken SQL
```
Response leaks: `Database error: unrecognized token: "'"`. That leaked error is proof
the input reached the database = **injectable**.

**2) Steal the flag (UNION-based).** Input:
```
' UNION SELECT id, flag, flag, id FROM flags-- -
```
- `UNION` glues a second query's rows onto the first. The second query has 4 columns
  to match `products` (id, name, description, price).
- `-- -` is an SQL comment that removes the trailing `%'`.
- Result: the page shows **`CTF{sql_injection_confirmed}`**.

**3) Dump the admin account.** Input:
```
' UNION SELECT id, username, role, id FROM users-- -
```
→ shows the `admin` row.

**4) Login bypass.** On `/login`, username `admin' -- ` with any password logs in as
admin (the `--` comments out the password check).

**The safe fix** (what a secure app does): a **parameterized query** keeps user input
as data, never as SQL: `"... WHERE name LIKE ?", ('%' + q + '%')`.

---

# PART G — COMPLETE DAY-BY-DAY HISTORY (all diaries consolidated)

### Day 1 — 2026-12-05 (kickoff)
- Reconciled two planning docs; rewrote `README.md` as the single source of truth
  (folded in and deleted the old `PROJECT_BRIEF.md`).
- **Base model decision:** switched from a general model (Gemma, chosen only because
  it matched a ready recipe) to **Foundation-Sec-8B-Instruct** (security-pretrained,
  better fit and better story for an InfoSec course). Gemma kept as documented
  fallback.
- Created `CLAUDE.md` (session rules + diary convention).
- Studied the training dataset `supersamdev/pentestr1-chat` (from academic
  Pentest-R1): 535 conversations, 28,731 messages, Thought/Command/Observation chat
  format. Wrote `docs/phase1_dataset_report.md` from the real bytes. Key facts
  discovered: 0/535 use the `Command: done` sentinel; action space is the Kali shell;
  only ~15% (81/535) touch SQLi (so Phase 1 teaches the *format/reasoning shape*, not
  SQLi skill specifically).

### Day 2 — 2026-12-06
- Understood the data in plain language (conversation, message, roles, trajectory,
  token). Walked through one real SQLi example end-to-end.
- **Built the deliberately-vulnerable practice website** `targets/vuln_app/`
  (`app.py`, `init_db.py`), set up `.venv`, installed Flask. **Proved the weakness**
  with curl: `'` → DB error; UNION → dumped users table; stole the flag; login bypass
  with `admin' --`.
- Learned the **harness** idea: an LLM only produces text; the harness (our Python)
  actually runs commands and loops. The harness decides success and when to stop
  (success / step limit ~20–30 / time limit ~5 min).
- **Decided:** the agent runs inside an isolated **VirtualBox + Kali Linux VM**
  (sandboxing). This settled "the fork": the agent will run **real shell commands**
  (matches the training data), made safe by the VM.
- Started VM setup. Found C: only had ~25 GB free → VM must live on D:. CPU
  virtualization ("SVM Mode") needed enabling in BIOS. Downloaded VirtualBox 7.2.22 +
  Kali 2026.3 image. Wrote `docs/vm_setup_guide.md`.

### Day 3 — 2026-12-07
- CPU virtualization was Disabled; documented how to enable **SVM Mode** on the
  Gigabyte B550M K board (BIOS key Delete; Tweaker → Advanced CPU Settings).
- Kali download finished (3.7 GB) and checksum verified genuine.
- **Built the harness skeleton** (`config.py`, `analyzer.py`, `agent_loop.py`) with a
  placeholder "script" brain. **Ran it end-to-end against the practice site — it
  worked**: confirmed the `'` error and stole the flag, wrote the report.
- Honest limitation noted: in one step it dumped the whole users table but the
  analyzer didn't count it (it only checked for a DB error or the flag) — detector
  needs to get smarter later.
- Redesigned the site into a nice "ShopSmart" shop (CSS only; the vulnerability
  unchanged).

### Day 4 — 2026-12-09
- Got the **correct BIOS steps**; enabled SVM Mode; confirmed Virtualization ON.
- Installed VirtualBox; unpacked & registered the Kali VM (6 GB RAM, 3 CPUs); booted
  it (login kali/kali).
- **Put the project on GitHub** (private repo `GeminiSupa/AI-Harness`) with a
  `.gitignore` for big/regenerable files; commits use a no-reply email.
- **Ran the whole project INSIDE Kali** (via VirtualBox guest control): copied
  `agent/` + `targets/`, made a venv, built the DB, started the site (HTTP 200), ran
  the agent — confirmed injection + stole the flag, fully sandboxed.
- **Prepared the Kaggle fine-tuning notebook** `model/train_sft.ipynb` +
  `docs/kaggle_training_guide.md`.

### Day 5 — 2026-12-11
- Connected Kaggle (token saved locally, kept out of Git; username maazakram76).
- Ran a **quick validation training run** (~30 steps) — SUCCEEDED; the model replied
  in the right Thought/Command format with real SQLi reasoning (suggested an `sqlmap`
  command against `/search?q=`).
- **Launched the FULL training run** (2 epochs, ~2 hours).

### Day 6 — 2026-12-12
- **Full training finished:** loss dropped ~**1.82 → ~0.60** (it learned). Adapter
  (~150 MB) downloaded to `model/adapter_weights/`.
- **Completed the harness** so the AI can drive it: added `model_brain.py` (chat API
  client) and `executor.py` (safe command runner with allowlist + localhost check);
  added the `BRAIN` switch. Safety tested: blocked `curl evil.com` and `rm -rf /`.
- **Lead feedback (turning point):** the lead expected 30B+ models; small models on
  small data weren't good enough in his experience. He rejected the *size*, not the
  *approach*. Decision: finish the cheap 8B demo first, then pitch a scale roadmap.
- **Exported the 8B model to GGUF** (the file format Ollama runs) on free Kaggle CPU.
  First attempt silently failed (a new `transformers` field broke the converter, and
  the notebook falsely printed "DONE"). Fixed (pin transformers v4 + strip the bad
  field + a real success check).
- **FIRST LIVE MODEL TEST:** imported the 4.92 GB GGUF into Ollama as `sqli-agent`,
  set `BRAIN="model"`, ran live. The pipeline worked end-to-end. Problems found:
  (1) a non-English character crashed the Windows console → fixed with
  `PYTHONUTF8=1`; (2) the 8B spiralled into repeated junk → reduced with
  repeat_penalty + stop tokens. **Honest result:** the model reasoned correctly
  (its first idea was the textbook single-quote test) but made a shell-syntax mistake
  (unclosed quote) so the executor refused it and it stalled — no injection confirmed.
- **Lead confirmed NO cloud-GPU budget** → 30B is off the table; realistic free
  ceiling ~14B. New plan (all free): better/more data + a retry loop + RLVR later.
- Added a **retry/nudge loop** to the agent. Live run still didn't land an injection
  (the 8B kept trying shell pipes the no-shell executor can't run, wandered, and
  degenerated). Honest conclusion: the retry loop keeps a weak model running but can't
  make it smart. For a guaranteed demo, use `BRAIN="script"`.
- **Built our own focused SQLi dataset** (`generate_sqli_data.py`, 2000 sessions),
  mixed with the 535 general ones = **2535**, uploaded to Kaggle, launched retraining.

### Day 7 — 2026-12-13
- Retraining sat QUEUED on the free GPU; a path bug failed the first run (wrong data
  path) — fixed. Re-launched.
- Built free **password-protected remote access** (`tools/remote-access/`:
  `gatekeeper.py` + Cloudflare quick tunnel). Domain `ux4u.site` left untouched.
- **Retrained model finished** (2535 focused examples). Converted → GGUF (4.92 GB) →
  imported into Ollama as **`sqli-agent-v2`** (kept `sqli-agent` as fallback).
- **Live re-test: big reasoning improvement.** The retrained model now follows the
  CORRECT method on the right page: recon → normal search → single-quote test →
  `UNION SELECT` → done. The focused data clearly taught it WHAT to do.
- **Remaining defect: token-DOUBLING** corrupted the exact command text
  (`httphttp://`, `SELECTSELECT`, `127.0.0..1`, port `5000`→`5005000`), even at
  temperature 0. Tuning (repeat_penalty 1.3→1.1, temperature 0.4→0.0, history window
  3) did not remove it. Day-7 diagnosis compared the training chat_template vs
  Ollama's and found them identical, so it **ruled template out** and blamed the 4-bit
  shrink (Q4_K_M). Decided to test an 8-bit (Q8) rebuild next.

### Day 8 — 2026-12-20 (this session)
See Parts H, I, J for full detail. Summary:
- **C: drive filled to 0 bytes** importing the 8-bit model → moved Ollama's whole
  store to `D:\OllamaModels` (permanent); C: recovered to ~35 GB free.
- **Found and fixed the garbling:** the Ollama model had **no chat template**
  (`TEMPLATE {{ .Prompt }}`). Added the correct **Llama-3.1 chat template** → built
  **`sqli-agent-v3`** → garbling stopped.
- **Found the real harness bug:** the executor truncated pages at 2000 chars, hiding
  the flag/DB-error (which sit at ~4388). Fixed: analyzer now scans the full page.
- **SCRIPT mode verified working** end-to-end (confirms injection + extracts flag).
- **MODEL mode remains inconsistent** across 3 runs (see Part H). Honest finding kept.
- Created `VIVA_STUDY_GUIDE.md` and this master file.

---

# PART H — ALL RUN RESULTS

### H.1 SCRIPT mode (reliable, the dependable demo) — PASS
```
Step 2:  '                                             -> Database error leaked ('unrecognized token') = INJECTABLE
Step 5:  ' UNION SELECT id, flag, flag, id FROM flags --  -> Extracted secret data: CTF{sql_injection_confirmed}
Goal reached: injection confirmed and secret data extracted.
```
This is also the saved report (`reports/agent_report.md`): Result = **VULNERABLE to
SQL injection**, 5 steps.

### H.2 MODEL mode, 8-bit BEFORE the template fix — garbled
Commands came out with random foreign-script junk appended, e.g.
`q=%27"atırım` and `q=%27%20OR%201%3D1"atırım้้`. No injection. This proved
quantization (8-bit) did NOT fix garbling → pointed to the template.

### H.3 MODEL mode, `sqli-agent-v3` (template fixed), run A — clean but slow
Commands were clean (`curl -s http://127.0.0.1:5000/ | grep -i 'search'`). But one
model call exceeded the 180 s timeout and the run stopped early. → raised per-call
timeout to 300 s and total run to 1800 s.

### H.4 MODEL mode v3, run B — worked but the HARNESS hid it
The model sent `' UNION SELECT id,flag,flag,id FROM flags-- -` (URL-encoded). This
**actually extracted the flag** (it is at byte ~4388 in the response), but the
executor had truncated the page at 2000 chars, so the analyzer never saw it →
reported "no injection"; the model then falsely said `done`. → fixed truncation
(full-page analysis) + hardened the analyzer.

### H.5 MODEL mode v3, run C — wrong encoding + loop + a 500
The model wrote URLs with **raw spaces/quotes** (`q=' UNION SELECT ... FROM hidden --`).
`curl` silently rejected them → every step "[no output]" → the model looped
(hallucinated a `hidden` table, incrementing columns 2→16) and appended junk `!`
characters. At step 18 Ollama returned a transient **500**. → added executor error
hints, a URL-encoding reminder in the system prompt, and a one-time retry on model
errors.

### H.6 MODEL mode v3, run D (final, all fixes) — wrong HTTP method + degeneration
The model added `-X POST -d "..."` to every curl. The `/search` page is **GET only**,
so it replied **`405 Method Not Allowed`** every time → nothing reached the database.
From step 4 it also **degenerated**, repeating junk tokens
(`!otionEvent!otionEvent...` hundreds of times). No injection.

**Across the 3 clean-template runs (B, C, D):** once it produced a correct working
payload, once it used wrong encoding and looped, once it used the wrong method and
degenerated.

---

# PART I — EVERY BUG FOUND AND FIXED (consolidated)

| # | Bug | Symptom | Root cause | Fix |
|---|-----|---------|-----------|-----|
| 1 | Analyzer too narrow (Day 3) | Dumped users table not counted as success | Only checked DB error + flag | (later) added more error signs + full-page scan |
| 2 | GGUF export silently failed (Day 6) | Notebook said "DONE", no file | New `transformers` field broke converter; no success check | Pin transformers v4, strip field, add real check |
| 3 | Windows console crash (Day 6) | Run crashed on a non-English char | Console couldn't print UTF-8 | `PYTHONUTF8=1` |
| 4 | Repetition spiral (Day 6/7) | Model repeated junk | Small-model degeneration | repeat_penalty + stop tokens (reduces, not cures) |
| 5 | Token doubling (Day 7) | `httphttp://`, `SELECTSELECT` | Blamed 4-bit shrink then (Day 8) the missing chat template | Added correct Llama-3.1 template (`sqli-agent-v3`) |
| 6 | C: drive full (Day 8) | Import failed, 0 bytes free | Ollama store on a nearly-full C: | Moved store to `D:\OllamaModels` (permanent) |
| 7 | Foreign-script garbling (Day 8) | `atırım`, Thai marks appended | Ollama model had `TEMPLATE {{ .Prompt }}` (no chat template) | Added the Llama-3.1 chat template |
| 8 | **Output truncation (Day 8, the big one)** | Working payloads reported as failures | Executor cut pages at 2000 chars; flag/error sit at ~4388 (below the CSS) | Analyzer now scans full page (100000 chars); model still gets 2000-char summary |
| 9 | Unencoded URLs (Day 8) | curl silently failed → loop | Model wrote raw spaces/quotes | Executor returns a URL-encode hint; system prompt reminds %27/%20 |
| 10 | Transient model 500 (Day 8) | Run aborted mid-way | Local server hiccup | Retry once after 3 s |

---

# PART J — CURRENT STATE & HONEST FINDINGS

**What works (proven):**
- The vulnerable app, the agent loop, the safe executor, the analyzer, and the
  reporter all work.
- **SCRIPT mode reliably** confirms the injection AND extracts
  `CTF{sql_injection_confirmed}` every run. The pipeline is correct.
- The fine-tuned model **reasons correctly** about SQLi (recon → quote test → UNION).
- With the Llama-3.1 template, the gross garbling is gone.

**What does NOT reliably work (honest):**
- **MODEL mode is inconsistent** (stochastic) on an 8B model running on CPU. Across
  runs it may: produce a correct payload, use wrong URL-encoding, pick the wrong HTTP
  method (POST → 405), hallucinate table names, loop, or degenerate into repeated
  junk tokens.

**The honest conclusion (for viva and lead):** a small (8B) local model on CPU *can
reason* about SQL injection but is **not yet a dependable autonomous agent**. The
method and pipeline are sound; the limitation is model size/precision. This matches
the lead's own experience and is a legitimate result, not a failure. The dependable
demo is SCRIPT mode; MODEL mode is the honest "AI brain" showcase with known limits.

**Not done (do not overclaim):** Phase 2 RLVR; a crawler; boolean/time-based
detection; a 14B model; running the model inside the VM (it's too big for the VM's
6 GB — model currently runs on the Windows host via Ollama).

**Next free levers:** more/better SQLi training data; a ~14B model (free ceiling);
stricter output rules (force GET, reject malformed commands before running); RLVR.

---

# PART K — KEY FACTS, ENVIRONMENT, HOW TO RUN

- **Models in Ollama:** `sqli-agent` (first 4-bit, fallback), `sqli-agent-v3` (8-bit
  + Llama-3.1 template, current). (`sqli-agent-v2` 4-bit was removed on Day 8 to free
  disk; `sqli-agent-v2-q8` is the 8-bit before the template fix.)
- **Ollama model storage:** `D:\OllamaModels` (env var `OLLAMA_MODELS`), because C:
  filled up. To build a variant without re-downloading, use `FROM <existing-model>`
  in the Modelfile (reuses the blob).
- **Correct chat template** (Llama-3.1, in the Modelfile for `sqli-agent-v3`):
  renders `<|start_header_id|>{role}<|end_header_id|> ... <|eot_id|>` for system +
  each message, then opens the assistant turn. Params: temperature 0.2, top_p 0.9,
  repeat_penalty 1.1, num_ctx 4096, stops `<|eot_id|>`, `<|start_header_id|>`,
  `Observation:`.
- **GitHub:** private repo `GeminiSupa/AI-Harness`.
- **Run the practice site:**
  ```
  cd "d:/Uni/Information Security Project"
  ./.venv/Scripts/python.exe targets/vuln_app/init_db.py   # build/reset DB (once)
  ./.venv/Scripts/python.exe targets/vuln_app/app.py       # start site at :5000
  ```
- **Run the agent:** set `BRAIN` in `agent/config.py` (`"script"` reliable /
  `"model"` AI), then `./.venv/Scripts/python.exe agent/agent_loop.py`.
  Use `PYTHONUTF8=1` on Windows.
- **Serve the model:** Ollama running `sqli-agent-v3` on `127.0.0.1:11434`.

---

# PART L — VIVA Q&A + GLOSSARY

**Q: What is SQL injection?** When a site pastes user input into its database query,
letting an attacker change the query — a `'` breaks it (error = proof); `UNION` steals
data.

**Q: Why "black-box"?** The agent never sees the app's source; it probes from outside,
like a real attacker — a realistic test.

**Q: How does the agent decide what to do?** A Thought→Command→Observation loop. The
AI proposes one command; the executor runs it safely; the analyzer checks the reply;
repeat until confirmed or a limit is hit.

**Q: How is it kept safe?** Executor only allows listed tools and only localhost
targets; no shell (so no chaining/pipes); time and step limits; designed to run in a
Kali VM sandbox.

**Q: What is fine-tuning / LoRA / QLoRA?** Extra training of a ready model on my
examples; LoRA trains a small added set of weights (cheap); QLoRA does that while the
base model is 4-bit to fit a free GPU.

**Q: Your AI mode failed sometimes — why, and is that OK?** An 8B local model is
stochastic: it can reason but sometimes degenerates, mis-encodes a URL, or uses the
wrong HTTP method. Yes it's OK — SCRIPT mode proves the pipeline; the AI's
inconsistency is a known, documented limitation of small local models and is itself a
finding.

**Q: What were the hardest bugs?** (1) a missing chat template causing garbled output;
(2) an output-truncation bug that hid the proof below the page's CSS; (3) unencoded
URLs; and earlier, a silent GGUF-export failure.

**Q: How would you improve it?** A larger model (~14B free ceiling), more/better SQLi
training data, stricter output validation (force GET, reject malformed commands),
boolean/time-based detection, and Phase 2 RLVR.

**Glossary:** SQL · query · database · SQLi · UNION · flag · black-box · agent ·
Thought/Command/Observation loop · harness · language model · token · parameter ·
base model · fine-tuning · LoRA · QLoRA · epoch · loss · quantization (4-bit/8-bit) ·
GGUF · Ollama · chat template · temperature · repeat penalty · degeneration ·
GET vs POST · 405 · curl · parameterized query · VM / sandbox · SVM Mode · SQLite.

---

_End of master reference. Companion files: `README.md` (source of truth),
`VIVA_STUDY_GUIDE.md` (plain-language teaching), `maaz1.md`–`maaz8.md` (daily diary),
`reports/agent_report.md` (generated report)._

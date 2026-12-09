# Day 1 — 2026-12-05

Kickoff day. Pinned down the direction of the project and set up how we'll work.

## What I did / decided today

- **Reconciled the two planning docs.** The old `README.md` described an older plan
  (a rule-based / scikit-learn SQLi *scanner* + classifier). The `PROJECT_BRIEF.md`
  I pasted in described the real plan: an **agentic** model trained with SFT now and
  RL/RLVR later. Decided the README was out of date.

- **Rewrote the README as the single source of truth.** Folded everything from
  `PROJECT_BRIEF.md` into `README.md` (two-phase SFT→RLVR plan, training recipe,
  dataset + its limitation, definition of done, ground rules) and then
  **deleted `PROJECT_BRIEF.md`** so there's only one doc to maintain.

- **Base model decision — switched off Gemma.** Asked why the brief chose a
  general-purpose model (`gemma-3n-E4B-it`). Turns out it was only picked because it
  matched a ready-made Unsloth recipe, not because it was the best fit. Looked into
  Cisco's open-weight security models instead:
  - `fdtn-ai/Foundation-Sec-8B` — Llama 3.1 8B continued-pretrained on a
    cybersecurity corpus (+ Instruct and Reasoning variants).
  - **Decision:** use **`Foundation-Sec-8B-Instruct`** as the primary base model —
    it's security-pretrained (better fit + better story for an InfoSec course) and
    still fine-tunes on a free 16 GB T4 with QLoRA. Keep **Gemma as a documented
    fallback** if the free GPU struggles. Reasoning variant noted as a stretch.
  - (I said "I don't know" on the pick, so Claude made the call and de-risked it
    with the fallback.)

- **Set up how future sessions work.** Created `CLAUDE.md` so every future session
  reads the README first and keeps this diary going automatically — one
  `maazN.md` file per working day.

- **Dug into the training data** (`supersamdev/pentestr1-chat`) before touching any
  code. What I learned:
  - 535 conversations / ~28.7k messages, JSONL `{"messages":[{role,content}]}`,
    MIT license, ~6.5 MB, token lengths up to ~8.2k (hence context 8192).
  - It's **agent-trajectory data**: system prompt sets a `Thought:` / `Command:`
    (one shell command) / `Observation:` loop, ending in `Command: done`.
  - Looked at a real row: a HackTheBox/TryHackMe box (`0day.thm`) — nmap → dirsearch
    → Shellshock reverse shell as www-data → OverlayFS (CVE-2015-1328) privesc to
    root. Commands are real shell commands from public writeups; the `Thought`
    reasoning was reverse-engineered by an LLM and then proofread.
  - **Two gaps I now understand:** (1) the data is *general* pentesting, **no SQLi
    category** — Phase 1 teaches the *format + reasoning shape*, not SQLi skill
    (SQLi specialization stays Phase 1.5/2); (2) the action space is the **Kali
    shell**, not web forms — so later we'll have to decide whether our agent
    executes the model's shell `Command:` lines or just uses the model to reason
    while Python does the HTTP probing. Not deciding that yet.

- **Downloaded the dataset and generated a real report.** Realised everything so far
  was read off the internet (nothing local), so I pulled the actual file
  (`data/pentestr1_chat/pentestr1_chat.jsonl`, 6.49 MB, 535 rows) and wrote an
  analysis script that produced `docs/phase1_dataset_report.md` — numbers computed
  from the bytes, not copied from the card. Verified findings (some correct the
  secondhand info):
  - 535 conversations, 28,731 messages, one identical system prompt, ~26 assistant
    steps per conversation (max 94); approx tokens max ~6.6k → fits context 8192.
  - **0/535 conversations use the `Command: done` sentinel** even though the system
    prompt defines it — trajectories just stop on the last command. If I want a
    completion signal I have to add it myself.
  - Action space = Kali shell. Top tools: curl, cat, echo, cd, ls, nmap, python3,
    ssh, nc, wget, msfconsole, searchsploit… (not web forms).
  - **SQLi presence is higher than the paper implied:** ~15% of trajectories
    (81/535) touch it, `sqlmap` used in 42 — but usually one step in a bigger box,
    and hand-written payloads (UNION SELECT etc.) are rare.

## Blockers / open questions
- None blocking. Model choice can still flip to Gemma if the T4 fights the 8B model.
- Architecture fork noted (not yet decided): model emits executable shell commands
  vs. model reasons + Python harness does the HTTP/SQLi probing.

## Next steps (Day 2)
- Start the deliberately-vulnerable Flask app (login + search endpoints).
- Begin the crawler / input-discovery piece.
- Later: open a Kaggle notebook and confirm the `supersamdev/pentestr1-chat`
  dataset format before training.

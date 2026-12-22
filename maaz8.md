# Day 8 — 2026-12-20

## Goal today: test the better 8-bit model, and fix a big disk problem

### The disk emergency (C: drive filled to 0 bytes)
- I tried to add a higher-quality version of my agent's AI model to Ollama.
  ("8-bit" vs the old "4-bit" = how finely the model stores its numbers; 8-bit
  keeps more detail. I hoped it would fix the garbled-text bug.)
- The import failed: my **C: drive ran completely out of space (0 bytes free)**.
  Ollama stores all its models on C: by default, and importing a model needs about
  double its size in free space temporarily. C: was already nearly full.
- **Fix:** we moved Ollama's whole model store (18 GB) off C: onto a single tidy
  folder, `D:\OllamaModels`, and made that permanent (the `OLLAMA_MODELS` setting).
  We also deleted leftover scratch files from C:.
- Result: **C: went from 0 → ~35 GB free.** D: still has ~150 GB. My original
  model was kept safe as a fallback the whole time.

### The real bug behind the garbled text (IMPORTANT finding)
- First I imported the 8-bit model and re-tested. It **still** produced garbled
  commands (random foreign-language characters stuck on the end, e.g. "atırım").
  → So **quantization (4-bit vs 8-bit) was NOT the cause.** That ruled out one
  theory — useful to know.
- The actual cause: the model in Ollama had **no chat template**
  (`TEMPLATE {{ .Prompt }}`). My base model is **Foundation-Sec-8B-Instruct**, which
  is Llama-3.1-based and needs the **Llama-3.1 chat template** (the special tokens
  that mark where the system text, the user text, and the model's reply go). Without
  it, the model "drifts" and emits junk tokens.
- **Fix:** built a corrected model (`sqli-agent-v3`) *from the existing 8-bit model*
  with the proper Llama-3.1 template — instant, no re-download, reused the same
  8 GB on disk.
- Re-test: **the garbling is gone.** The agent now writes clean, valid commands
  (e.g. `curl -s "http://127.0.0.1:5000/search?q=Mouse"`).

### New, smaller issue: speed
- The 8-bit model is **slow on CPU** — one step exceeded the old 180-second
  request limit, and the whole run had only a 300-second total budget.
- Raised the limits (per-call 300 s; total run 1800 s = 30 min) so the slower but
  higher-quality model can finish a full assessment. A longer full run is in
  progress to confirm it now finds and proves the SQL-injection.

### The BIGGEST bug of the day: the harness was hiding the wins
- After the garbling was fixed, the agent STILL reported "no injection found" — even
  on payloads that actually worked when I tested them by hand.
- Root cause: the executor **cut every web page off at 2000 characters**. But the
  practice site puts a big block of CSS (styling) at the top of every page, and the
  proof (the leaked "Database error" message, or the stolen flag) sits LOWER down —
  the flag first appears at character ~4388. So the agent was literally throwing
  away the evidence before looking at it.
- Fix: the analyzer now scans the **full** page (up to 100,000 chars) while the AI
  model is still fed only a short 2000-char summary (so its context stays small).
- Also hardened the analyzer to recognise the site's own "Database error:" label
  and "no such table"/"no such column" messages.

### Proof the target is genuinely exploitable (I confirmed by hand)
- `q='`  → leaks `Database error: unrecognized token: "'"`
- `' UNION SELECT id,flag,flag,id FROM flags-- -` → dumps `CTF{sql_injection_confirmed}`
- `' UNION SELECT id,username,role,id FROM users-- -` → dumps the **admin** account.

### SCRIPT mode now works end-to-end (reliable demo secured)
- Ran the fixed-payload "SCRIPT" brain: it confirmed the injection (database error
  on `'`) AND extracted the flag `CTF{sql_injection_confirmed}` via UNION.
- This is my **guaranteed demo** for the viva/POC — it proves the whole pipeline
  (target → agent loop → analyzer → report) is correct, independent of the AI.

### MODEL mode: honest finding about the AI's reliability
- The 8B local model is **stochastic** (its output varies run to run, even at a low
  randomness setting). One run it produced a correct, working UNION payload; another
  run it wrote URLs with raw spaces/quotes (which curl silently rejects) and looped.
- Three harness fixes to help it: (1) the executor now returns a helpful error
  (e.g. "URL-encode the payload") instead of a silent "[no output]", so the model
  can self-correct; (2) the system prompt reminds it to URL-encode (%27, %20) and to
  claim success only when the Observation really shows proof; (3) a one-time retry if
  the local model server throws a transient 500 error.
- For the viva, this variability is itself a legitimate result: small local models
  can reason about SQL injection but are not yet reliable autonomous agents — which
  is exactly why the deterministic SCRIPT mode matters as the dependable baseline.

### Final model-mode run result (honest)
- The AI model FAILED this run, in two instructive ways:
  (1) it used the wrong HTTP method (`-X POST`) so the search page replied `405
      Method Not Allowed` every time — nothing reached the database;
  (2) it "degenerated" — got stuck repeating junk tokens (`!otionEvent!otionEvent...`).
- Across 3 model runs: once it wrote a correct working payload, once it hallucinated
  a table and looped, once it used the wrong method + degenerated.
- Honest conclusion (good viva material): an 8B local model on CPU can *reason* about
  SQL injection but is **not a reliable autonomous agent**. SCRIPT mode is the
  dependable demo; MODEL mode is the AI showcase with known limitations.

### Viva prep
- I asked for understanding (the project is AI-generated but I must explain it in my
  oral exam). We created `VIVA_STUDY_GUIDE.md` — plain-language explanations of SQL
  injection, the AI concepts (language model, tokens, fine-tuning/LoRA, quantization,
  chat template, degeneration), the architecture, the 3 bugs I debugged, and a viva
  Q&A cheat sheet.

### Published the whole project to GitHub (clone-and-run on other PCs)
- Pushed everything to my private repo `GeminiSupa/AI-Harness` (branch main).
- Added `requirements.txt` (Flask, requests) and a plain-English `SETUP.md` so I can
  clone on another PC and run it: install Git/Python, make a venv, `pip install -r
  requirements.txt`, build the DB, start the site, run the agent.
- Important: SCRIPT mode runs straight after cloning (no AI needed). MODEL mode needs
  the AI model, which is NOT in GitHub (about 8.5 GB, too big) — I must copy the model
  file over and `ollama create sqli-agent-v3 -f Modelfile`, or re-train on Kaggle.
- Caught a real security bug: `tools/remote-access/.gitignore` used inline comments
  (e.g. `password.txt   # secret`), which git does NOT support, so my `password.txt`
  and the 55 MB `cloudflared.exe` were NOT being ignored. Fixed it, and also blocked
  `password.txt` and `*.exe` in the root `.gitignore`. Confirmed nothing secret was
  ever committed (the tools/ folder had never been pushed before today).

### Next steps
- Study `VIVA_PREP_COMPLETE.docx` (the single complete viva guide) and
  `VIVA_STUDY_GUIDE.md` (Ctrl+Shift+V to read .md files formatted).
- Optional: write up the result for the lead POC.

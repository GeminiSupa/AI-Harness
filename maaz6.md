# Day 6 — 2026-12-12

## Honest status check (where we really are)

- **Full training run: FINISHED on Kaggle.** 2 full passes over the data (152 steps).
  The loss dropped from about **1.82 to about 0.60**, which means it learned. The
  trained model (the adapter) is downloaded to `model/adapter_weights/` (kept out of
  GitHub, it is too big). In the test it produced sensible step-by-step actions, for
  example starting with `curl` to inspect the site before attacking.
- **Done so far:**
  - Training data prepared and studied.
  - Model fine-tuned (validation run + full 2-pass run), results verified in the logs.
  - The agent framework runs end to end against the local test website (using a
    simple stand-in chooser, not the trained model yet).
  - Kali virtual machine set up; project copied in and run inside it.
- **NOT done yet (do not overclaim this):**
  - The trained model has **not** been put inside the agent as the decision-maker.
  - The trained model has **not** been tested driving a live attack.
  - Open question: this 8B model is big and needs a lot of memory, so WHERE it runs
    for a live demo still needs deciding (my PC's CPU vs a cloud GPU; the VM at 6 GB
    is too small to run it well).

## Other
- Made a short, plain-English one-page summary of the project to explain it to
  other people. Kept as a separate shareable page (NOT committed to this repo).

- **Completed the harness code so the AI model can drive it.** Added to `agent/`:
  - `config.py`: a `BRAIN` switch ("script" = fixed demo payloads, "model" = the
    fine-tuned AI), plus model server settings and a safe-command list.
  - `model_brain.py`: asks the fine-tuned model for the next Thought + Command
    (over a standard chat API, so the model can run on Ollama/llama.cpp locally or
    anywhere), and reads the command out of the reply.
  - `executor.py`: runs the model's shell commands SAFELY. It only runs programs on
    an allowed list (curl, sqlmap, nmap, ...) and only if any web address points at
    localhost. It blocked `curl evil.com` and `rm -rf /` in testing.
  - `agent_loop.py`: now supports both brains and writes the same report.
  - Tested: script mode still works end to end; the safety checks block bad
    commands; the model-reply parser works; the executor runs real commands.
- **Still to do to see the MODEL actually drive it:** the 8B model has to be
  "served" so the agent can call it. Best plan: export the trained model to a small
  GGUF file (do this on Kaggle's GPU), download it, and run it locally with Ollama.
  Then set `BRAIN = "model"`.

## Feedback from the lead (important turning point)
- I sent the one-page summary to the lead. His reply: he has already tried small
  models on small datasets and found them not good enough. He expected us to work
  on **30B+ models** (a model with 30 billion or more parameters; "parameter" = an
  internal number the model learns).
- What this means: the lead did not reject our *approach*. He rejected the *size*.
  Our harness, training pipeline, test website and report flow all stay the same.
  We just need a bigger model and more/better data flowing through the same pipeline.
- The honest hardware reality I learned today:
  - A 30B model can be *trained* on free Kaggle only just barely (2 x 16 GB GPUs),
    slowly. Bigger is not possible there.
  - A 30B model cannot *run* on my PC at all (no big GPU; CPU is far too slow). To
    demo a 30B model live we would need a rented cloud GPU (about $1.5-$2 per hour;
    a full fine-tune maybe $30-$80 total). That is normal for a funded project.
- Decision: **finish the small 8B demo first** (it is cheap and proves the whole
  pipeline runs end to end), then present a **scale roadmap** to the lead: bigger
  base model (~30B), bigger dataset, and RLVR (reward the model only when it really
  captures the flag) as the main selling point.
- Open question I asked Maaz: does the lead's project come with any cloud-GPU
  budget or account? That answer decides whether 30B is real or just a slide.

## Exporting the 8B model to a runnable file (GGUF) — what happened today
- Plan: turn the trained adapter into one small 4-bit file (a "GGUF") that the free
  local server **Ollama** can run on my PC's CPU. GGUF = the file format Ollama/llama.cpp
  read; "4-bit" = each number stored small, so the file is ~5 GB instead of ~16 GB.
- I did the conversion on Kaggle's **free CPU** (zero cost, no GPU hours used).
- **First attempt looked finished but had secretly failed.** The notebook printed
  "DONE" but no model file was actually made. When I went to download it, only the
  converter's own toolkit folder came down — no model.
- **Root cause (two bugs):**
  1. The newest `transformers` library writes a new field (`"backend": "tokenizers"`)
     into the tokenizer settings. The converter does not understand it and crashed
     ("TokenizersBackend does not exist"), so the model file was never built.
  2. The notebook never checked whether the file existed, so it falsely said "DONE".
- **Fix (version 3 of the notebook, pushed today):**
  - Pin an older, stable `transformers` (version 4), AND strip that bad field out of
    the tokenizer settings before converting — so it works no matter the version.
  - Build the converter toolkit in a temp folder, so only the final ~5 GB model file
    lands in the download (clean, fast).
  - Add a real success check: it now fails loudly if the file is missing or too small,
    instead of lying "DONE".
- Status: version 3 is running on Kaggle now. Next: download the one model file,
  import it into Ollama as `sqli-agent`, flip `BRAIN="model"`, run the live test.

## LIVE TEST DONE — the AI drove the agent end to end (big milestone)
- Imported the 4.92 GB model file into **Ollama** (a free local model server) as the
  model named `sqli-agent`. Ollama keeps its own copy, so I deleted the download.
- Switched the agent's "brain" to the model (`BRAIN="model"`) and ran it live against
  the local practice site (ShopSmart on 127.0.0.1:5000).
- **The whole pipeline worked:** fine-tuned model -> agent loop -> safety executor ->
  written report (`agent/reports/agent_report.md`).
- Problems found and fixed along the way:
  1. **Windows text crash:** the model once produced a non-English character and the
     Windows console could not print it, crashing the run. Fixed by forcing UTF-8
     output (`PYTHONUTF8=1`).
  2. **Garbled, repeating output:** the small 8B model spiralled into repeated words
     and junk characters. Fixed by rebuilding the Ollama model with a "repetition
     penalty" (1.3) and stop tokens. After that the output was clean.
- **Honest result of the live run:** the model reasoned *correctly* about SQL
  injection (its first idea was the textbook "try a single quote to trigger an
  error"), BUT it made a small shell-syntax mistake (an unclosed quote), so the
  safety executor refused the command, and then it stalled. No injection confirmed.
- **Why this is actually good for us:** it proves the entire system works on a free
  8B model. The only thing missing is the model's precision — which is exactly what
  a bigger (30B) model fixes. This is clean evidence for the scale pitch to the lead:
  "the pipeline works; it is model-size-limited; here is the proof."

## Lead has NO cloud-GPU budget — plan pivots to free levers
- The lead confirmed there is **no budget** for cloud GPUs. Combined with my own
  zero-cost rule, everything must stay on free tools (Kaggle). So renting a GPU for
  a true 30B model is off the table. The realistic free training ceiling is about a
  **14B model** (e.g. Qwen2.5-14B), not 30B.
- New plan (all free): better/more training data, a ~14B model, a retry loop in the
  agent, and RLVR later. The pitch to the lead becomes "better data + method on a
  14B model, for free" rather than "a bigger 30B model".

## Added a retry loop to the agent (free robustness improvement)
- Change 1: if the model replies with no Command, the agent now NUDGES it ("give a
  Thought and one Command") and tries again (up to 3 times) instead of giving up.
- Change 2: when a command cannot be parsed, the refusal message now explains why
  ("likely an unbalanced quote — rewrite as one clean command") so the model can fix
  itself. Nudge turns are hidden from the report.
- Result of the live run with these changes: the agent used the full budget (8 steps,
  310s) and the safety layer again blocked bad targets — but the 8B model still did
  not land an injection. It kept trying shell pipes (which our no-shell executor
  cannot run), wandered to wrong pages, and degenerated on longer turns.
- **Honest conclusion:** the retry loop keeps a weak model running but cannot make it
  smart. The free 8B is not reliable enough on its own. This is solid evidence that
  the method works and the model size/data is the real bottleneck.
- For a guaranteed live demo, use script mode (`BRAIN="script"`): it performs the
  real attack every time. Use model mode to show the AI-reasoning concept honestly.

## Built our OWN focused SQL-injection dataset and launched retraining
- The lead has no budget, so the plan is "better data", not "bigger paid model".
- Found the real problem: our old 535-example dataset is GENERAL pentesting (nmap,
  sqlmap, breaking into whole remote machines); only ~15% touches SQL injection, and
  never against a local web search box. That is WHY the model used nmap-style
  enumeration, shell pipes, and remote hostnames instead of attacking /search?q=.
- Built a generator (`model/generate_sqli_data.py`) that creates focused SQL-injection
  practice sessions tailored to our own app: single shell-free commands, localhost
  only, URL-encoded payloads, SQLite errors our analyzer detects, CTF{...} flags, and
  every session ends with `done`. Scenarios: error-based, UNION, login bypass, blind,
  numeric-id, sqlmap, and recovery-from-a-mistake.
- Generated 2000 SQLi sessions, mixed with the 535 general ones (shuffled) = **2535
  training sessions** in `data/sqli_finetune/train_combined.jsonl`.
- Uploaded that as a private Kaggle dataset, pointed `train_sft.ipynb` at it, and
  launched the training kernel (`maazakram76/sqli-agent-train`) on free Kaggle GPU.
  Status at launch: QUEUED (may wait for the weekly free-GPU quota to reset). Zero
  money either way.
- Next: when training finishes, reuse the export pipeline (adapter -> GGUF -> Ollama)
  and re-test the agent to see if the focused data fixed the command quality.

## Next steps
- Wait for training to finish, export the new adapter, re-test the agent live.
- Finish the demo: serve the trained 8B model (export to GGUF on Kaggle, run with
  Ollama locally), flip `BRAIN` to "model", watch the AI drive a real attack.
- Write the scale roadmap as a short plan to show the lead.

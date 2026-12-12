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

## Next steps
- Serve the trained model (export to GGUF on Kaggle, run with Ollama locally).
- Flip `BRAIN` to "model" and watch the AI drive a real attack on the test site.
- For the meeting: the safe demo is ready now (one-pager + training result + the
  agent running live in script mode). The model-driven run is a bonus if served in time.

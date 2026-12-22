# Day 7 — 2026-12-13

## Retraining: Kaggle queue + a path bug (fixed, still waiting for a GPU)
- The free Kaggle GPU was busy, so my training job sat QUEUED for hours.
- When my weekly GPU quota reset, re-submitting the job once nudged it onto a free
  GPU (QUEUED -> RUNNING).
- The first real run FAILED after ~5 minutes: the notebook could not find my data
  file (wrong path). It was NOT a GPU problem. I fixed the notebook so it now searches
  for the data file wherever Kaggle mounts it, and prints what it sees.
- Re-launched the fixed version. It is queued again (Kaggle is congested, and I am
  capped at 2 GPU jobs at once, so I can't keep nudging it). A watcher is running and
  will start it automatically when a GPU frees up. Still zero money.

## Set up free, password-protected remote access to the model (for uni)
- Goal: from my laptop at uni, safely reach the AI model running on my home PC.
- I own the domain ux4u.site, but it has a LIVE website AND live email (Namecheap
  Private Email). Moving it to Cloudflare could have broken my email, so I chose the
  SAFE path: leave the domain completely untouched.
- Built it from two free pieces, in `tools/remote-access/`:
  1. `gatekeeper.py` — a tiny password gate (username + password) placed in front of
     Ollama, because Ollama has no password of its own.
  2. Cloudflare "quick tunnel" (`cloudflared.exe`) — a free public https link to my PC.
- Tested the whole chain over the real internet: no password = blocked (401), wrong
  password = blocked (401), correct password = the model answered. It works.
- Helper files: `start-remote-model.bat` (double-click to start it), `README.md`
  (plain-language guide), `password.txt` (my secret, kept out of Git).
- Limitation to remember: this free link CHANGES every time the tunnel restarts, and
  the PC must stay ON. For a permanent address I would have to move a domain onto
  Cloudflare — a future choice, not now.

## Retrained model: finished, converted, imported, and re-tested
- Training COMPLETE (2535 focused examples). Converted adapter -> GGUF (4.92 GB) on
  free Kaggle CPU, downloaded, imported into Ollama as `sqli-agent-v2` (kept the old
  `sqli-agent` untouched as a fallback).
- Live re-test result (BIG improvement in reasoning): the retrained model now follows
  the CORRECT SQL-injection method against the right page: recon -> normal search ->
  single-quote `'` test -> `UNION SELECT` to read the users/flags tables -> done.
  The old model used to wander off with nmap, pipes, and wrong targets. The focused
  data clearly taught it WHAT to do.
- Remaining problem: a systematic token-DOUBLING defect corrupts the exact command
  text (e.g. `httphttp://`, `SELECTSELECT`, `CommandCommand`, port `5000`->`5005000`,
  `127.0.0..1`). It happens even at temperature 0, so it is NOT randomness - it looks
  like a chat-template mismatch (the format used in training vs what Ollama feeds) or
  a side effect of the heavy 4-bit shrink. Because of it, the commands fail to run.
- Tuning tried: repeat_penalty 1.3 -> 1.1 with repeat_last_n 64 (helped the earlier
  gibberish spiral), temperature 0.4 -> 0.2 -> 0.0. None removed the doubling.
- Honest conclusion for the viva/lead: the APPROACH works and focused fine-tuning
  clearly improved the model's reasoning; the free 8B at 4-bit has a precision ceiling
  on exact syntax. Next levers (all free): fix the Ollama chat TEMPLATE to match the
  training format; try a higher-precision quant (Q8); or move to a ~14B model.
- For a guaranteed live demo, BRAIN="script" still performs the real attack every time.

## Diagnosed the token-doubling (ruled template OUT)
- Checked the chat template Ollama uses vs the training chat_template: they are
  IDENTICAL. Checked our runtime message format vs the training examples: also
  IDENTICAL. So the template/format are NOT the cause.
- Added a history window (send only the last 3 steps) + tried temperature 0.0-0.4 and
  repeat_penalty 1.1-1.3: none removed the doubling.
- The doubling appears even on step 1 with almost no context, and the OLD model (also
  4-bit) did it too ("curl curl"). Conclusion: the 4-bit shrink (Q4_K_M) of this 8B
  model damages its ability to emit exact text, even though its REASONING is now good.
- One remaining free lever: rebuild at higher precision (Q8_0, ~8.5 GB) to test if
  lighter compression fixes the typing. Beyond that, a larger model.

## Next steps
- Decide: try the Q8 (8-bit) rebuild to test the quantization theory, OR accept the
  finding (reasoning fixed; 4-bit precision is the ceiling) and write the lead report.
- For any guaranteed live demo, BRAIN="script" performs the real attack reliably.
- When using the tunnel from the laptop, wire the agent's model URL + password into
  `agent/config.py`.
- Write the scale roadmap as a short plan to show the lead.

# Day 3 — 2026-12-07

Continuing the virtual machine (VM) setup.

## What I did / learned today

- **Checked CPU virtualization — it was Disabled.** The VM cannot run until this is
  on. On my AMD Ryzen processor the setting is called **SVM Mode** (Secure Virtual
  Machine). I need to turn it on in the BIOS:
  - Restart → press **Delete** (or **F2**) as the PC starts, to enter the BIOS.
  - Find **SVM Mode** (usually under Advanced → CPU Configuration) → set **Enabled**.
  - Save with **F10**, restart, then confirm in Task Manager → Performance → CPU
    that **Virtualization** now says **Enabled**.
- **Resumed the Kali download.** It had reached ~2.0 GB before the previous session
  closed; resumed it from that point (did not restart from zero).
- **Kali download finished and verified.** Full file is 3.7 GB. Checked its checksum
  (fingerprint) against the official one — they MATCH, so the file is genuine and
  not corrupted. Everything needed for the VM is now downloaded and ready.
- **Found my motherboard:** Gigabyte B550M K (desktop). The BIOS key is **Delete**,
  and SVM Mode is under **Settings → Miscellaneous** (or **Tweaker → Advanced CPU
  Settings**).

## Blockers / open questions
- Virtualization (SVM Mode) must be enabled in BIOS before the VM will start. This
  is on me to do at the keyboard; it happens outside Windows.

- **Built the harness skeleton while waiting to restart** (chose this as useful work
  that needs no VM). The harness is the program that runs the agent in a loop.
  Created three files in `agent/`:
  - `config.py` — settings + the safety allowlist (only 127.0.0.1 / localhost allowed).
  - `analyzer.py` — decides if a response proves SQL injection (checks for a
    database error, or the stolen flag). More detection types to add later.
  - `agent_loop.py` — the loop: ask the "brain" → send to the site → check the
    answer → stop on success / step limit / time limit → write a report.
  - Key idea: the "brain" is a **placeholder** (a fixed list of payloads) for now.
    Later we swap it for the fine-tuned AI model and everything else stays the same.
- **Ran it against my own practice website and it WORKED end-to-end.** It confirmed
  the injection (the `'` error) and stole the flag `CTF{sql_injection_confirmed}`,
  then wrote `reports/agent_report.md`. Installed the `requests` library for this.
- **Honest limitation I noticed:** in step 4 the agent actually dumped the whole
  users table, but my analyzer did not count it as "success" because it only looks
  for a database error or the flag. So the detector needs to get smarter later
  (notice unexpected extra data; add boolean-based and time-based detection).

- **Made the practice website look good.** Redesigned the pages into a proper little
  shop called "ShopSmart" — header with logo + nav, product cards in a grid, a clean
  search bar, and a tidy login panel (all with nice CSS). Only the *look* changed;
  the SQL injection weakness in search and login is kept exactly the same. Verified:
  home loads fine, the injection still triggers the database error, and the agent
  still succeeds (confirms injection + steals the flag).

## Next steps
- Enable SVM Mode in BIOS (needs a restart), confirm "Virtualization: Enabled".
- Then follow `docs/vm_setup_guide.md` (install VirtualBox → unpack Kali → add VM →
  boot → login kali/kali).
- Later: make the analyzer smarter, and swap the placeholder brain for the AI model.

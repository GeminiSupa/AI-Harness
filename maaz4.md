# Day 4 — 2026-12-09

## What I did today

- **Got the CORRECT BIOS steps** to enable virtualization. The earlier steps were
  wrong for my board and I wasted a restart. The right path for my **Gigabyte
  B550M K** is:
  - Restart → tap **Delete** at the Gigabyte logo to enter the BIOS.
  - If "Easy Mode", press **F2** for "Advanced Mode".
  - **Tweaker → Advanced CPU Settings → SVM Mode → Enabled**.
  - **F10** to Save & Exit.
  - (Fallback if not there: Settings → Miscellaneous → SVM Mode, or BIOS search "SVM".)
  - Note to self: I can't see the screen during the reboot (same machine), so keep
    these steps on my phone or on paper while doing it.
- Updated `docs/vm_setup_guide.md` with this corrected path.

## Blockers / open questions
- Still need to actually do the restart and enable SVM Mode, then confirm
  "Virtualization: Enabled" in Task Manager.

- **Virtualization confirmed ON** after the BIOS change (checked: enabled in firmware).
- **Installed VirtualBox 7.2.22.**
- **Unpacked and loaded Kali — the VM is running!** Claude did most of this from the
  command line so I didn't have to fiddle:
  - Unpacked the Kali `.7z` (used a tool called py7zr) into
    `D:\VM-Setup\kali-extracted\` → got a `.vbox` (settings) and a 16 GB `.vdi`
    (the virtual hard disk).
  - Registered the VM into VirtualBox and gave it 6 GB RAM + 3 CPUs.
  - Started it. A Kali window opened. Login is **kali / kali**.
  - Tip I learned: press **right Ctrl** to free the mouse from the VM window.

- **Logged into Kali** (kali/kali). Claude can also run commands *inside* Kali from
  the Windows side (a VirtualBox feature called guest control), so I won't have to
  type everything myself.
- **Put the project on GitHub.** Turned the folder into a git repository and pushed
  it to a **private** repo: https://github.com/GeminiSupa/AI-Harness
  - A `.gitignore` keeps big/regenerable things out (the `.venv` folder, the
    downloaded dataset, the database file).
  - Commits use my GitHub username + GitHub's private no-reply email, so my real
    email is not exposed in the history.

- **Set up and ran the whole project INSIDE Kali.** Claude did this from the Windows
  side using VirtualBox guest control:
  - Copied `agent/` and `targets/` into `/home/kali/AI-Harness/` in the VM.
  - Made a Python virtual environment inside Kali, installed Flask + requests,
    and built the database (Kali has Python 3.14).
  - Started the practice website inside Kali (got HTTP 200 on 127.0.0.1:5000).
  - Ran the agent inside Kali against it — it confirmed the injection and stole
    the flag `CTF{sql_injection_confirmed}`, same as on Windows but now fully
    sandboxed. Then stopped the website cleanly.
  - So the complete loop (target + agent) now runs inside the isolated VM. 🎉

- **Prepared the AI fine-tuning notebook for Kaggle.** The training itself can't run
  on my PC (GPU too small), so Claude built a ready-to-run Kaggle notebook,
  `model/train_sft.ipynb`, plus a beginner guide `docs/kaggle_training_guide.md`.
  What the notebook does, in order: install Unsloth → load Foundation-Sec-8B-Instruct
  in 4-bit → add a small LoRA adapter → load + format the pentest dataset → train for
  2 passes → save the adapter → a quick test → zip the adapter to download.
  - New words: fine-tuning (teaching a ready model new behaviour from examples),
    GPU (the chip that does AI maths), LoRA adapter (the small learned file we keep),
    QLoRA (same idea but the big model is shrunk to 4-bit to fit a small GPU),
    epoch (one full pass through all the training examples), loss (a number that
    should go down as it learns).
  - To run it: Kaggle account → verify phone (unlocks GPU+Internet) → import the
    notebook → set Accelerator=GPU and Internet=On → Run all → download the adapter.

## Next steps
- Run `model/train_sft.ipynb` on Kaggle and download the trained adapter.
- Plug the adapter into the agent to replace the placeholder "brain".
- Make the analyzer smarter (notice stolen data even without an error; add
  boolean-based and time-based detection).
- Keep pushing to GitHub as the project grows
  (`git add -A && git commit -m "..." && git push`).

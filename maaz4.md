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

## Next steps
- Log into Kali (kali/kali).
- Update Kali (`sudo apt update && sudo apt -y upgrade`).
- Copy the practice website + the agent into the VM and run everything inside it.

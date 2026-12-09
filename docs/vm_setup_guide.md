# Setting up the Kali Linux virtual machine — step by step

> **Tip:** In VS Code press **Ctrl+Shift+V** to read this as a clean page.

This guide sets up the isolated computer (the "virtual machine") where your AI
agent and the practice website will run, so they can never touch your real files.

**A few words first (plain meanings):**
- **Virtual machine (VM):** a whole separate computer that runs inside a window on
  your real computer. Its files are its own; it cannot see your real files.
- **Host:** your real computer. **Guest:** the VM.
- **VirtualBox:** free software (from Oracle) that runs virtual machines.
- **Kali Linux:** a version of Linux that comes with security tools (like `sqlmap`)
  already installed.
- **BIOS / UEFI:** a small settings screen built into your computer that you open
  just after turning it on (before Windows starts).

I am downloading two files for you into the folder **`D:\VM-Setup\`**:
1. `VirtualBox-7.2.22-Win.exe` — the VirtualBox installer.
2. `kali-linux-2026.3-virtualbox-amd64.7z` — a ready-made Kali VM (no long install).

I chose the `D:` drive because your `C:` drive only has about 25 GB free, and the
VM needs around 20 GB. **Keep the VM on `D:`.**

---

## Step 0 — Turn on CPU virtualization (do this FIRST)

A VM only works if your processor is allowed to run virtual machines. On your
computer this setting looked **OFF**, so check it:

1. Press **Ctrl+Shift+Esc** to open Task Manager.
2. Click the **Performance** tab, then click **CPU**.
3. Look for the word **Virtualization** on the right. It says **Enabled** or
   **Disabled**.

- If it says **Enabled** → great, skip to Step 1.
- If it says **Disabled** → you must turn it on in the BIOS.

> ⚠️ You cannot read this screen while in the BIOS (it's the same computer). So take
> a **photo of these steps on your phone**, or write them down, before restarting.

**Exact steps for this computer's board (Gigabyte B550M K):**
  1. Save your work and **restart** the computer.
  2. As the **Gigabyte logo** appears, tap **Delete** repeatedly to enter the BIOS.
  3. If it opens in **Easy Mode**, press **F2** to switch to **Advanced Mode**.
  4. Go to the **Tweaker** tab → **Advanced CPU Settings** → **SVM Mode** →
     set to **Enabled**.
     - If it isn't there, try **Settings → Miscellaneous → SVM Mode**, or use the
       BIOS **search** for "SVM". (It is also sometimes labelled "AMD-V".)
  5. Press **F10** to **Save & Exit**, confirm **Yes**. The computer restarts.
  6. Re-check with Task Manager — **Virtualization** should now say **Enabled**.

> Without this step, the VM will show an error and refuse to start. It is the most
> common beginner problem, so we do it first.

---

## Step 1 — Install VirtualBox

1. Open the folder **`D:\VM-Setup\`**.
2. Double-click **`VirtualBox-7.2.22-Win.exe`**.
3. Click **Next** through the screens and accept the defaults.
   - It may warn that your **network will briefly disconnect** — that is normal,
     click **Yes**.
   - Windows will ask "Do you want to allow this app to make changes?" — click
     **Yes**.
4. Finish. VirtualBox opens (a window called "Oracle VirtualBox Manager").

---

## Step 2 — Unpack the Kali file

The Kali download ends in **`.7z`**, which is a compressed archive (like a .zip).
You must unpack it first.

1. In `D:\VM-Setup\`, right-click **`kali-linux-2026.3-virtualbox-amd64.7z`**.
2. Choose **Extract All…** (Windows 11 can open .7z files directly). If you don't
   see that option, install the free tool **7-Zip** from 7-zip.org and use its
   "Extract Here".
3. Extract it **into `D:\VM-Setup\`** (so it stays on the D: drive).
4. When done you will have a folder containing two files:
   - a **`.vbox`** file (the VM's settings), and
   - a **`.vdi`** file (the VM's virtual hard disk — a big file, this is the
     "computer's" disk).

---

## Step 3 — Add the Kali VM to VirtualBox

1. In VirtualBox, click the menu **Machine → Add…**.
2. Browse into the extracted folder and select the **`.vbox`** file. Click **Open**.
3. A machine called something like **"Kali Linux"** now appears in the left list.

(We use **Add**, not "Import", because this ready-made image is already a VM, not a
package that needs importing.)

---

## Step 4 — Quick settings (recommended)

Click the Kali machine once, then click **Settings**:
- **System → Motherboard → Base Memory:** set to about **6144 MB** (6 GB). You have
  32 GB, so this is safe and leaves plenty for Windows.
- **System → Processor:** set to **2–4** CPUs.
- Click **OK**.

---

## Step 5 — Start Kali and log in

1. Select the Kali machine and click **Start** (the green arrow).
2. A window opens and Kali boots (starts up).
3. Log in with:
   - **Username:** `kali`
   - **Password:** `kali`

You are now inside your isolated Kali computer. 🎉

---

## Step 6 — First things inside Kali (we can do these together)

Open the **Terminal** (black icon in the top bar) and we will later run:
```
sudo apt update && sudo apt -y upgrade     # update the system (password: kali)
```
After that, I'll help you copy your practice website into the VM and start building
the agent.

---

## Safety reminder
- This VM is for **your own local testing only**. Do not expose it to the internet
  or point any tool at systems you do not own.
- Because it is isolated, anything the agent does stays inside the VM — your real
  computer and files are safe.

---

## Where things are
- Installer + Kali file: `D:\VM-Setup\`
- Keep the extracted VM folder on `D:` as well (the virtual disk is large).

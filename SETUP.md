# SETUP — clone and run this project on another PC

Plain, step-by-step. (In VS Code press **Ctrl+Shift+V** to read this formatted.)

This project has two "brains" (meaning: 'who chooses each attack'):
- **Script mode** — a fixed list of known-good attacks. **Works right after cloning**,
  no AI model needed.
- **Model mode** — the fine-tuned AI chooses each attack. Needs the AI model, which is
  **not** in GitHub (it is about 8.5 GB — far too big). See the last section.

---

## 1. Install the prerequisites (once per PC)
- **Git** (meaning: 'the tool that clones the code') — https://git-scm.com
- **Python 3.11 or newer** — https://www.python.org (tick "Add Python to PATH" on Windows)
- **(Only for model mode) Ollama** — https://ollama.com (runs the AI model locally)

## 2. Clone the repository
```
git clone https://github.com/GeminiSupa/AI-Harness.git
cd AI-Harness
```

## 3. Make a virtual environment and install the packages
A **virtual environment** (meaning: 'a private folder of this project's Python packages')
keeps the system Python clean.

**Windows (PowerShell):**
```
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```
**Linux / macOS:**
```
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## 4. Build the practice database
This creates `targets/vuln_app/database.db` (it is **not** in GitHub; you build it fresh):
```
python targets/vuln_app/init_db.py
```

## 5. Start the practice website (leave this terminal running)
```
python targets/vuln_app/app.py
```
Then open **http://127.0.0.1:5000** in a browser. (127.0.0.1 = 'this same computer'.)

## 6. Run the agent (in a SECOND terminal, venv activated)
Open `agent/config.py` and set the brain:
```
BRAIN = "script"     # reliable demo, no AI model needed
```
Then run it:
```
python agent/agent_loop.py
```
On Windows, if you see a text/encoding error, run it like this instead:
```
set PYTHONUTF8=1
python agent/agent_loop.py
```
The result is written to `reports/agent_report.md`.

> Note: the diaries show commands like `./.venv/Scripts/python.exe ...`. That is just
> the Windows path to the venv's Python. Activating the venv (step 3) lets you type
> plain `python` instead.

---

## 7. (Optional) Model mode — running the AI brain on the new PC
The trained model is **not** in GitHub (too big). After cloning, do this to use it:

1. Install **Ollama** (step 1) and make sure it is running.
2. Get the model onto this PC. GitHub cannot hold it, so move it one of these ways:
   - **Copy the model file.** From the original PC, copy the GGUF model file (about
     8.5 GB) and its small `Modelfile` to the new PC (USB stick or cloud drive), then:
     ```
     ollama create sqli-agent-v3 -f Modelfile
     ```
   - **Or re-create it from Kaggle** using `model/train_sft.ipynb` (train → export to
     GGUF → import into Ollama). This is the long route.
3. Confirm the model is there:
   ```
   ollama list        # should show sqli-agent-v3
   ```
4. In `agent/config.py` set:
   ```
   BRAIN = "model"
   MODEL_NAME = "sqli-agent-v3"
   ```
5. Run the agent as in step 6. (Honest note: model mode is inconsistent — see
   `PROJECT_MASTER_REFERENCE.md` and `VIVA_PREP_COMPLETE.docx`.)

> Tip: Ollama stores its models wherever the `OLLAMA_MODELS` setting points. On the
> original PC that was moved to `D:\OllamaModels` because the C: drive filled up. On a
> new PC you can leave the default unless its main drive is short on space.

---

## What is NOT in GitHub (and why) — you re-create each one
| Thing | Why it is excluded | How to get it back |
|---|---|---|
| `.venv/` | big, machine-specific | `python -m venv .venv` + `pip install -r requirements.txt` |
| `targets/vuln_app/database.db` | generated | `python targets/vuln_app/init_db.py` |
| `data/` (training data) | large | re-download from Hugging Face (see README) |
| `model/adapter_weights/`, the GGUF, the Ollama model | far too big (GBs) | copy the file over, or re-train (step 7) |
| `password.txt`, `kaggle.json`, `cloudflared.exe` | secrets / big binary | re-create your own; download cloudflared again |

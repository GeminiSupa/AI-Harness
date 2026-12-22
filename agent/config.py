"""
config.py
---------
All settings for the SQL-injection assessment agent, in one place.
"""

import os

# --- SAFETY: the ONLY hosts the agent may ever touch -------------------------
ALLOWED_HOSTS = {"127.0.0.1", "localhost"}

# --- The target practice website ---------------------------------------------
TARGET_URL = "http://127.0.0.1:5000"
SEARCH_PATH = "/search"     # the vulnerable product-search page
SEARCH_PARAM = "q"          # the input we inject into

# --- Limits that stop the agent from running forever -------------------------
MAX_STEPS = 20              # give up after this many attempts
TIME_LIMIT_SECONDS = 1800   # give up after this much time, no matter what
                            # (8-bit model on CPU is slow; allow a full run)

# --- Where to write the report -----------------------------------------------
REPORT_PATH = "reports/agent_report.md"

# =============================================================================
#  THE BRAIN: who chooses each action?
#   "script" = a fixed list of demo payloads (no AI needed; always works)
#   "model"  = the fine-tuned AI model decides each step itself
#
# The web dashboard sets the environment variable AGENT_BRAIN to pick the brain
# for one run without editing this file. If that variable is not set, we use the
# value written here. (os.environ.get returns the variable, or the default.)
# =============================================================================
BRAIN = os.environ.get("AGENT_BRAIN", "model")

# --- When BRAIN == "model": where the model is served ------------------------
# The agent talks to the model over a normal "OpenAI-compatible" chat API.
# That lets us point it at a local server (Ollama / llama.cpp) or a remote one,
# without changing the agent. Ollama's default address is shown below.
MODEL_API_URL = "http://127.0.0.1:11434/v1/chat/completions"
MODEL_NAME = "sqli-agent-v3"  # the name the server knows the model by
MODEL_API_KEY = ""             # usually blank for a local server
MODEL_TEMPERATURE = 0.2
MODEL_MAX_TOKENS = 300
# Only send the model the most recent N steps of history. A small model stays
# coherent with a short context; feeding the whole growing (and sometimes
# self-corrupted) history makes it "snowball" small typos into junk.
MODEL_HISTORY_WINDOW = 3

# --- Safety for running the model's shell commands ---------------------------
# The model outputs real shell commands. We only ever run ones whose program is
# in this list, and only if any web address inside points at a local host.
ALLOWED_COMMANDS = {
    "curl", "wget", "sqlmap", "nmap", "nc", "ncat",
    "cat", "ls", "id", "whoami", "echo", "head", "tail", "grep",
    "dirb", "gobuster",
}
COMMAND_TIMEOUT = 60           # seconds allowed per command
MAX_OBSERVATION_CHARS = 2000   # trim tool output before feeding it back to the MODEL
MAX_CAPTURE_CHARS = 100000     # how much the executor keeps for the ANALYZER to scan
                               # (must exceed a page's CSS header so the flag/error,
                               # which sit lower in the page, are not cut off)

"""
executor.py
-----------
Runs the shell commands the AI model asks for, but SAFELY.

Because the model now writes real commands, we must not run just anything. Two
rules, both from config.py:
  1. The program must be in the allowed list (curl, sqlmap, nmap, ...).
  2. Any web address in the command must point at a local host (127.0.0.1).

We also run the command without a shell, so it cannot be chained into other
commands, and we give it a time limit.
"""

import os
import re
import shlex
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import config

_URL_HOST = re.compile(r"https?://([^/\s:]+)", re.I)


def is_safe(command):
    """Return (ok, reason). ok is True only if the command is allowed to run."""
    try:
        parts = shlex.split(command)
    except ValueError:
        return False, "the command could not be parsed"
    if not parts:
        return False, "the command was empty"

    program = os.path.basename(parts[0]).lower()
    if program not in config.ALLOWED_COMMANDS:
        return False, f"'{program}' is not in the allowed command list"

    for host in _URL_HOST.findall(command):
        if host not in config.ALLOWED_HOSTS:
            return False, f"target host '{host}' is not local (only {sorted(config.ALLOWED_HOSTS)} allowed)"

    return True, "ok"


def run_command(command):
    """Run one allowed command and return its output text (trimmed)."""
    ok, reason = is_safe(command)
    if not ok:
        return f"[refused: {reason}]"
    try:
        parts = shlex.split(command)
        proc = subprocess.run(
            parts, capture_output=True, text=True, timeout=config.COMMAND_TIMEOUT
        )
        output = (proc.stdout or "") + (proc.stderr or "")
    except subprocess.TimeoutExpired:
        return f"[the command timed out after {config.COMMAND_TIMEOUT}s]"
    except FileNotFoundError:
        return f"[that tool is not installed here: {parts[0]}]"
    except Exception as e:  # noqa: BLE001 - surface any run error as an observation
        return f"[error while running the command: {e}]"

    output = output.strip()
    if not output:
        output = "[the command produced no output]"
    return output[: config.MAX_OBSERVATION_CHARS]

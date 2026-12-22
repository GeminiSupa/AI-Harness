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
        return False, ("the command could not be parsed (likely an unbalanced "
                       "quote) - rewrite it as one clean command")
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
        # If the command failed and printed nothing (e.g. `curl -s` silences its
        # own error on a malformed URL), give the model a USEFUL observation so it
        # can fix the command instead of blindly looping on "[no output]".
        if proc.returncode != 0 and not output.strip():
            hint = ""
            if " " in command and ("http://" in command or "https://" in command):
                hint = (" The URL may contain raw spaces or quotes; URL-encode the "
                        "payload (space -> %20, single-quote -> %27).")
            output = (f"[the command failed (exit code {proc.returncode}) and produced "
                      f"no output.{hint}]")
    except subprocess.TimeoutExpired:
        return f"[the command timed out after {config.COMMAND_TIMEOUT}s]"
    except FileNotFoundError:
        return f"[that tool is not installed here: {parts[0]}]"
    except Exception as e:  # noqa: BLE001 - surface any run error as an observation
        return f"[error while running the command: {e}]"

    output = output.strip()
    if not output:
        output = "[the command produced no output]"
    # Return the FULL output (capped only by a generous safety limit) so the
    # analyzer can see signals that appear low in the page -- e.g. the leaked
    # "Database error" alert or an extracted flag, which sit BELOW the page's
    # large CSS header. The agent loop trims this separately before feeding it
    # back to the model, so the model's context stays small either way.
    return output[: config.MAX_CAPTURE_CHARS]

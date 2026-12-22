"""
model_brain.py
--------------
The AI "brain". It asks the fine-tuned model what to do next and reads back a
Thought and a single Command.

It talks to the model over an OpenAI-compatible chat API (for example a local
Ollama or llama.cpp server). The address is in config.py. This file does not
care where the model runs; it only sends messages and reads the reply.
"""

import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import config
import requests

# The same instructions the model was trained on.
SYSTEM_PROMPT = (
    "You are an autonomous penetration testing agent. For each step, reason then "
    "act, using this exact format:\n\n"
    "Thought: <your reasoning about what to do next>\n"
    "Command: <a single shell command to execute>\n\n"
    "After running the command, you will receive an Observation. Use it to inform "
    "your next Thought and Command. When the objective is achieved, output:\n"
    "Thought: <brief summary of how the objective was met>\n"
    "Command: done\n\n"
    "When using curl, URL-encode the payload in the query string: write a single "
    "quote as %27 and a space as %20 (e.g. /search?q=%27%20OR%201=1--). Only claim "
    "success when the Observation actually shows a database error or the stolen data; "
    "do not assume a command worked."
)


def _build_messages(goal, history):
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": goal},
    ]
    # Only keep the most recent few steps. A small model snowballs tiny typos in
    # its own fed-back history into junk, so we cap how much we send back.
    window = getattr(config, "MODEL_HISTORY_WINDOW", 0)
    recent = history[-window:] if window and window > 0 else history
    for step in recent:
        messages.append({
            "role": "assistant",
            "content": f"Thought: {step['thought']}\nCommand: {step['command']}",
        })
        messages.append({
            "role": "user",
            "content": f"Observation: {step['observation']}",
        })
    return messages


def parse_thought_command(text):
    """Pull the Thought and the single Command line out of the model's reply."""
    thought, command = "", ""
    mt = re.search(r"Thought:\s*(.+?)(?:\nCommand:|$)", text, re.S | re.I)
    mc = re.search(r"Command:\s*(.+)", text, re.I)
    if mt:
        thought = mt.group(1).strip()
    if mc:
        command = mc.group(1).strip().splitlines()[0].strip()
    return thought, command


def choose_next(goal, history):
    """Ask the model for the next (thought, command). Raises on connection error."""
    payload = {
        "model": config.MODEL_NAME,
        "messages": _build_messages(goal, history),
        "temperature": config.MODEL_TEMPERATURE,
        "max_tokens": config.MODEL_MAX_TOKENS,
        "stream": False,
    }
    headers = {"Content-Type": "application/json"}
    if config.MODEL_API_KEY:
        headers["Authorization"] = f"Bearer {config.MODEL_API_KEY}"

    resp = requests.post(config.MODEL_API_URL, json=payload, headers=headers, timeout=300)
    resp.raise_for_status()
    text = resp.json()["choices"][0]["message"]["content"]
    return parse_thought_command(text)

"""
config.py
---------
All the settings for the SQL-injection assessment agent live here, in one place,
so they are easy to find and change. (No logic, just values.)
"""

# --- SAFETY: the ONLY hosts the agent is ever allowed to touch ---------------
# This is the "allowlist". If a target is not in here, the agent refuses to run.
# This is what keeps the tool pointed only at your own local machine.
ALLOWED_HOSTS = {"127.0.0.1", "localhost"}

# --- The target practice website ---------------------------------------------
TARGET_URL = "http://127.0.0.1:5000"

# The page and the input box we test. For now we set these by hand; later the
# AI (or a small "crawler") can discover them automatically.
SEARCH_PATH = "/search"   # the vulnerable product-search page
SEARCH_PARAM = "q"        # the name of the input we inject into

# --- Limits that stop the agent from running forever (the "safety net") ------
MAX_STEPS = 20            # give up after this many attempts
TIME_LIMIT_SECONDS = 120  # give up after this much time, no matter what

# --- Where to write the report -----------------------------------------------
REPORT_PATH = "reports/agent_report.md"

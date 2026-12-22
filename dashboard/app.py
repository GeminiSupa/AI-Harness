"""
dashboard/app.py
----------------
A small WEB FRONT-END for the SQL-injection assessment agent.

What it does, in plain words:
  - It shows a web page in your browser (at http://127.0.0.1:8000).
  - On that page you pick a "brain" (script or model) and press RUN.
  - The dashboard then runs the real agent (agent/agent_loop.py) in the
    background and streams every line the agent prints, live, onto the page.
  - When the agent finishes, the dashboard shows the final report.

How it streams live:
  - A browser feature called "Server-Sent Events" (SSE = a one-way channel from
    the server to the browser that stays open) lets us push each new line to the
    page the moment the agent prints it, instead of waiting for the end.

This front-end does NOT contain any attack logic of its own. It only runs the
existing agent and displays its output. All the real work still lives in agent/.

Run it:
    python dashboard/app.py
    then open http://127.0.0.1:8000
"""

import os
import sys
import json
import time
import socket
import subprocess
import threading

from flask import Flask, Response, request, render_template_string

# The project's top folder (one level up from this "dashboard" folder). We run
# the agent from here so its file paths (reports/, agent/) resolve correctly.
HERE = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(HERE)

AGENT_SCRIPT = os.path.join(PROJECT_ROOT, "agent", "agent_loop.py")
REPORT_PATH = os.path.join(PROJECT_ROOT, "reports", "agent_report.md")

# Where the practice website and the model server live. We only CHECK these; we
# never change them. (The agent itself reads its real targets from agent/config.)
WEBSITE_HOST, WEBSITE_PORT = "127.0.0.1", 5000      # the vulnerable site
MODEL_HOST, MODEL_PORT = "127.0.0.1", 11434          # the Ollama model server

app = Flask(__name__)

# Only let one assessment run at a time (two agents at once would be confusing).
_run_lock = threading.Lock()


def _port_is_open(host, port):
    """Return True if something is listening on host:port (a quick 1s check)."""
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.settimeout(1.0)
        return s.connect_ex((host, port)) == 0


# ---------------------------------------------------------------------------
# The web page (HTML + styling + a little JavaScript), kept in one string so the
# whole front-end is a single file that is easy to read.
# ---------------------------------------------------------------------------
PAGE = """
<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>SQLi Agent · Dashboard</title>
<style>
  :root{ --bg:#0b1020; --panel:#141b2d; --line:#263149; --muted:#93a4c3;
         --brand:#6366f1; --ok:#22c55e; --bad:#ef4444; --warn:#f59e0b; --text:#e5ecff; }
  *{box-sizing:border-box}
  body{margin:0;font-family:system-ui,Segoe UI,Roboto,Arial,sans-serif;
       background:var(--bg);color:var(--text)}
  header{padding:18px 22px;border-bottom:1px solid var(--line);
         background:linear-gradient(90deg,#0b1020,#141b2d)}
  h1{margin:0;font-size:20px;letter-spacing:.3px}
  .sub{color:var(--muted);font-size:13px;margin-top:4px}
  main{max-width:1000px;margin:0 auto;padding:22px}
  .row{display:flex;gap:18px;flex-wrap:wrap}
  .panel{background:var(--panel);border:1px solid var(--line);border-radius:14px;
         padding:18px;margin-bottom:18px}
  .controls{display:flex;align-items:center;gap:18px;flex-wrap:wrap}
  label.opt{display:flex;align-items:center;gap:8px;cursor:pointer;font-size:15px}
  button{background:var(--brand);color:#fff;border:0;padding:11px 22px;
         border-radius:10px;font-weight:700;font-size:15px;cursor:pointer}
  button:disabled{opacity:.5;cursor:not-allowed}
  .status{display:flex;gap:22px;font-size:13px;color:var(--muted);margin-top:4px}
  .dot{display:inline-block;width:9px;height:9px;border-radius:50%;
       background:var(--muted);margin-right:6px;vertical-align:middle}
  .dot.up{background:var(--ok)} .dot.down{background:var(--bad)}
  #log{background:#070b16;border:1px solid var(--line);border-radius:12px;
       padding:16px;height:46vh;overflow:auto;font-family:Consolas,monospace;
       font-size:13px;line-height:1.5;white-space:pre-wrap}
  .l-step{color:#8ab4ff;font-weight:700;margin-top:8px}
  .l-ok{color:var(--ok)} .l-bad{color:var(--warn)} .l-flag{color:#f0abfc;font-weight:700}
  .l-dim{color:var(--muted)}
  .result{font-size:16px;font-weight:800;margin:0 0 10px}
  .result.win{color:var(--ok)} .result.none{color:var(--warn)}
  #report{background:#070b16;border:1px solid var(--line);border-radius:12px;
          padding:16px;font-family:Consolas,monospace;font-size:13px;
          white-space:pre-wrap;display:none}
  .pill{font-size:12px;padding:3px 10px;border-radius:999px;background:#1e2740;color:var(--muted)}
</style>
</head>
<body>
<header>
  <h1>🛡️ SQL-Injection Assessment Agent</h1>
  <div class="sub">Local demo dashboard · authorized testing on your own machine only</div>
</header>

<main>
  <div class="panel">
    <div class="controls">
      <strong>Brain:</strong>
      <label class="opt"><input type="radio" name="brain" value="script" checked>
        Script <span class="pill">fixed payloads · always works</span></label>
      <label class="opt"><input type="radio" name="brain" value="model">
        AI model <span class="pill">the fine-tuned model decides</span></label>
      <button id="run">▶ Run assessment</button>
    </div>
    <div class="status">
      <span><span id="webdot" class="dot"></span>Target website (:5000)</span>
      <span><span id="modeldot" class="dot"></span>Model server (:11434)</span>
    </div>
  </div>

  <div class="panel">
    <div style="display:flex;justify-content:space-between;align-items:center">
      <strong>Live activity</strong>
      <span id="state" class="pill">idle</span>
    </div>
    <div id="log"></div>
  </div>

  <div class="panel" id="reportPanel" style="display:none">
    <p id="result" class="result"></p>
    <div id="report"></div>
  </div>
</main>

<script>
  const logEl = document.getElementById('log');
  const runBtn = document.getElementById('run');
  const stateEl = document.getElementById('state');

  // Add one coloured line to the live log.
  function addLine(text){
    const div = document.createElement('div');
    const t = text || '';
    if (/^--- Step/.test(t))              div.className = 'l-step';
    else if (/INJECTABLE|Extracted|Goal reached/i.test(t)) div.className = 'l-ok';
    else if (/CTF\\{/.test(t))             div.className = 'l-flag';
    else if (/error|REFUSED|Stopping|failed/i.test(t))     div.className = 'l-bad';
    else if (/no obvious sign|Observation/i.test(t))       div.className = 'l-dim';
    div.textContent = t;
    logEl.appendChild(div);
    logEl.scrollTop = logEl.scrollHeight;
  }

  // Check whether the website and model server are running, and colour the dots.
  async function refreshStatus(){
    try{
      const r = await fetch('/health'); const s = await r.json();
      document.getElementById('webdot').className   = 'dot ' + (s.website ? 'up':'down');
      document.getElementById('modeldot').className = 'dot ' + (s.model ? 'up':'down');
    }catch(e){}
  }
  refreshStatus(); setInterval(refreshStatus, 4000);

  runBtn.addEventListener('click', () => {
    const brain = document.querySelector('input[name=brain]:checked').value;
    logEl.innerHTML = '';
    document.getElementById('reportPanel').style.display = 'none';
    runBtn.disabled = true;
    stateEl.textContent = 'running…';

    // Open a live one-way channel to the server; each message is one output line.
    const es = new EventSource('/stream?brain=' + brain);

    es.onmessage = (ev) => addLine(JSON.parse(ev.data));

    es.addEventListener('report', (ev) => {
      const data = JSON.parse(ev.data);
      const panel = document.getElementById('reportPanel');
      const res = document.getElementById('result');
      panel.style.display = 'block';
      if (data.vulnerable){ res.textContent = '✅ RESULT: Target is VULNERABLE to SQL injection'; res.className = 'result win'; }
      else { res.textContent = '⚠️ RESULT: No SQL injection confirmed in this run'; res.className = 'result none'; }
      document.getElementById('report').style.display = 'block';
      document.getElementById('report').textContent = data.report;
    });

    es.addEventListener('done', () => {
      es.close(); runBtn.disabled = false; stateEl.textContent = 'finished';
    });

    es.onerror = () => { es.close(); runBtn.disabled = false; stateEl.textContent = 'stopped'; };
  });
</script>
</body>
</html>
"""


@app.route("/")
def index():
    return render_template_string(PAGE)


@app.route("/health")
def health():
    """Tell the page whether the website and the model server are reachable."""
    return {
        "website": _port_is_open(WEBSITE_HOST, WEBSITE_PORT),
        "model": _port_is_open(MODEL_HOST, MODEL_PORT),
    }


def _sse(data, event=None):
    """Format one Server-Sent Event message. json.dumps keeps newlines/quotes safe."""
    prefix = f"event: {event}\n" if event else ""
    return f"{prefix}data: {json.dumps(data)}\n\n"


@app.route("/stream")
def stream():
    """Run the agent and stream its output to the browser, line by line."""
    brain = request.args.get("brain", "script")
    if brain not in ("script", "model"):
        brain = "script"

    def generate():
        # Refuse to start a second run while one is already going.
        if not _run_lock.acquire(blocking=False):
            yield _sse("An assessment is already running. Please wait for it to finish.")
            yield _sse("", event="done")
            return
        try:
            yield _sse(f"Starting assessment (brain = {brain}) …")
            if not _port_is_open(WEBSITE_HOST, WEBSITE_PORT):
                yield _sse("WARNING: the target website (http://127.0.0.1:5000) is not "
                           "running. Start it first (run start_website.bat or run_demo.bat).")
            if brain == "model" and not _port_is_open(MODEL_HOST, MODEL_PORT):
                yield _sse("WARNING: the model server (Ollama, :11434) is not running. "
                           "Start Ollama, or switch to Script brain.")

            # Run the real agent as a separate program. We pass AGENT_BRAIN so the
            # agent's config picks the brain the user chose on the page.
            # PYTHONUNBUFFERED=1 makes Python flush each line immediately, so the
            # output arrives live instead of in one big block at the end.
            env = dict(os.environ, AGENT_BRAIN=brain, PYTHONUNBUFFERED="1")

            # Remember how old the existing report is. We only trust a report whose
            # file was written AFTER we started, so a crash that leaves the old
            # report untouched never gets shown as if it were this run's result.
            before = os.path.getmtime(REPORT_PATH) if os.path.exists(REPORT_PATH) else 0

            proc = subprocess.Popen(
                [sys.executable, AGENT_SCRIPT],
                stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                text=True, bufsize=1, env=env, cwd=PROJECT_ROOT,
            )
            for line in proc.stdout:          # arrives one line at a time
                yield _sse(line.rstrip("\n"))
            proc.wait()

            # Send the final report so the page can show it -- but only if THIS run
            # produced a fresh one.
            fresh = os.path.exists(REPORT_PATH) and os.path.getmtime(REPORT_PATH) > before
            if fresh:
                with open(REPORT_PATH, "r", encoding="utf-8") as f:
                    report_text = f.read()
                vulnerable = "VULNERABLE to SQL injection" in report_text
            else:
                report_text = ("This run did not finish, so no new report was produced. "
                               "The agent stopped early -- check the live log above "
                               "(usually the website or the model server was not running).")
                vulnerable = False
            yield _sse({"report": report_text, "vulnerable": vulnerable}, event="report")
            yield _sse("", event="done")
        finally:
            _run_lock.release()

    # text/event-stream is the content type that turns this into a live SSE channel.
    return Response(generate(), mimetype="text/event-stream")


if __name__ == "__main__":
    print("SQLi Agent dashboard on http://127.0.0.1:8000  (press CTRL+C to stop)")
    # threaded=True so the live stream and the status checks can run at the same time.
    app.run(host="127.0.0.1", port=8000, debug=False, threaded=True)

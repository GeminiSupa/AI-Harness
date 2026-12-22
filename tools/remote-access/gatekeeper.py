#!/usr/bin/env python3
"""
gatekeeper.py - a tiny password gate in front of the local Ollama model.

Why this exists:
  Ollama (the program that runs our AI model) has NO password of its own.
  If we exposed it to the internet directly, anyone who found the link could
  use it. This little program sits IN FRONT of Ollama. It demands a username
  and password (HTTP Basic Auth) before it passes any request through to
  Ollama. Everything without the correct password is rejected.

How it fits together:
  laptop  --->  Cloudflare tunnel (public link)  --->  gatekeeper.py (this)  --->  Ollama
                                                        (checks password)       (runs model)

Plain-word glossary:
  - proxy        = a middleman program that forwards requests from A to B.
  - Basic Auth   = the simplest web login: the client sends "username:password".
  - 401          = the web code for "you are not allowed in / wrong password".

Config comes from environment variables so the password is never written in code:
  GATE_USER      (default "maaz")
  GATE_PASS      (REQUIRED - no default, so it can't run unprotected by accident)
  GATE_PORT      (default 8080)       - the local port this gate listens on
  OLLAMA_URL     (default http://127.0.0.1:11434) - where Ollama really is
"""

import base64
import os
import sys
import urllib.request
import urllib.error
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

GATE_USER = os.environ.get("GATE_USER", "maaz")
GATE_PASS = os.environ.get("GATE_PASS")  # required
GATE_PORT = int(os.environ.get("GATE_PORT", "8080"))
OLLAMA_URL = os.environ.get("OLLAMA_URL", "http://127.0.0.1:11434").rstrip("/")

if not GATE_PASS:
    print("ERROR: GATE_PASS environment variable is not set. Refusing to run "
          "without a password.", file=sys.stderr)
    sys.exit(1)

# Pre-compute the expected "Basic ..." header value once.
_expected = "Basic " + base64.b64encode(
    f"{GATE_USER}:{GATE_PASS}".encode("utf-8")
).decode("ascii")


class Gate(BaseHTTPRequestHandler):
    # Quieter, cleaner log line.
    def log_message(self, fmt, *args):
        sys.stderr.write("[gate] %s - %s\n" % (self.address_string(), fmt % args))

    def _unauthorized(self):
        self.send_response(401)
        self.send_header("WWW-Authenticate", 'Basic realm="sqli-agent model"')
        self.send_header("Content-Length", "0")
        self.end_headers()

    def _authed(self) -> bool:
        # constant-ish comparison; header must match exactly.
        got = self.headers.get("Authorization", "")
        if not got:
            return False
        # length-safe compare
        if len(got) != len(_expected):
            return False
        result = 0
        for a, b in zip(got, _expected):
            result |= ord(a) ^ ord(b)
        return result == 0

    def _forward(self, method: str):
        if not self._authed():
            self._unauthorized()
            return

        # Read request body (for POST). Content-Length tells us how much.
        length = int(self.headers.get("Content-Length", "0") or "0")
        body = self.rfile.read(length) if length > 0 else None

        target = OLLAMA_URL + self.path
        req = urllib.request.Request(target, data=body, method=method)
        # Copy through the content-type so Ollama parses JSON correctly.
        ctype = self.headers.get("Content-Type")
        if ctype:
            req.add_header("Content-Type", ctype)

        try:
            with urllib.request.urlopen(req, timeout=600) as resp:
                data = resp.read()
                self.send_response(resp.status)
                ct = resp.headers.get("Content-Type", "application/json")
                self.send_header("Content-Type", ct)
                self.send_header("Content-Length", str(len(data)))
                self.end_headers()
                self.wfile.write(data)
        except urllib.error.HTTPError as e:
            data = e.read()
            self.send_response(e.code)
            self.send_header("Content-Type",
                             e.headers.get("Content-Type", "application/json"))
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)
        except Exception as e:
            msg = ("gatekeeper could not reach Ollama: %s" % e).encode("utf-8")
            self.send_response(502)
            self.send_header("Content-Type", "text/plain")
            self.send_header("Content-Length", str(len(msg)))
            self.end_headers()
            self.wfile.write(msg)

    def do_GET(self):
        self._forward("GET")

    def do_POST(self):
        self._forward("POST")


def main():
    server = ThreadingHTTPServer(("127.0.0.1", GATE_PORT), Gate)
    print(f"[gate] password gate listening on http://127.0.0.1:{GATE_PORT}")
    print(f"[gate] forwarding authorized requests to {OLLAMA_URL}")
    print(f"[gate] username = {GATE_USER}  (password supplied via GATE_PASS)")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n[gate] stopping.")
        server.shutdown()


if __name__ == "__main__":
    main()

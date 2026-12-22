# Remote access to your local AI model (free, password-protected)

This folder lets you reach the AI model on your **home PC** from your **laptop
at uni**, over the internet, with a password so nobody else can get in.

> Tip: read this nicely formatted in VS Code with **Ctrl+Shift+V**.

## The idea in one picture

```
  your laptop  -->  Cloudflare public link  -->  password gate  -->  Ollama (the model)
  (at uni)          (random https link)         (checks password)    (on your home PC)
```

- **Cloudflare tunnel** = a free tool that makes a public web link pointing at your PC.
- **Password gate** (`gatekeeper.py`) = a tiny program that demands a username +
  password before letting anything reach the model. Ollama has no password of
  its own, so this adds one.

## Your login

- **Username:** `maaz`
- **Password:** stored in `password.txt` (kept out of Git on purpose).

## How to start it (on the HOME PC)

1. Make sure Ollama is running and has the model (`ollama list` shows `sqli-agent`).
2. Double-click **`start-remote-model.bat`**.
3. Two black windows open. In the one titled **"Cloudflare Tunnel"**, find the link:
   `https://something-random.trycloudflare.com`
4. **Keep both windows open** and **keep the PC switched on**.

## How to use it (from the LAPTOP at uni)

- In a browser: open the link, type username `maaz` and your password.
- From the agent: point the agent's model URL at
  `https://<your-link>.trycloudflare.com/v1/chat/completions` and send the
  username/password as HTTP Basic Auth. (Ask Claude to wire this into
  `agent/config.py` when you set the laptop up.)

## How to stop it

Close both black windows. The public link dies immediately.

## IMPORTANT limitations (read these)

1. **The link changes every restart.** This free method gives a *new* random
   link each time you start the tunnel. So: start it before you leave home,
   note the link, and don't restart it. If the PC reboots, you get a new link.
2. **The PC must stay ON.** The model runs on your home PC. If it sleeps or
   shuts down, the link stops working. (Set the PC to not sleep.)
3. **Only the model is exposed** - never point the tunnel at the vulnerable
   practice website. This is for showing the model only.
4. **Close the tunnel when you're done** so the door isn't left open.

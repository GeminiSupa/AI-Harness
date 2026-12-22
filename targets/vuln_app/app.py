"""
app.py
------
A small, DELIBERATELY VULNERABLE practice website (a fake online shop).

⚠️  This app is INSECURE ON PURPOSE. It contains real SQL injection weaknesses
    so our AI agent has a safe, legal target to practise on. It binds only to
    127.0.0.1 (your own machine) and must NEVER be exposed to the internet or
    run anywhere other than your own computer.

How to run it:
    1. python init_db.py      (once, to build the database)
    2. python app.py          (starts the website)
    3. open http://127.0.0.1:5000 in your browser

Note: only the LOOK of the pages changed in this version. The vulnerable database
queries (in /search and /login) are deliberately kept exactly as they were.
"""

import os
import sqlite3

from flask import Flask, request, render_template_string

HERE = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(HERE, "database.db")

app = Flask(__name__)


def get_db():
    """Open the database file and let us read rows like dictionaries."""
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection


# ---------------------------------------------------------------------------
# The shared page design (header, colours, layout). This is just presentation.
# ---------------------------------------------------------------------------
BASE = """
<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{{ title }} · ShopSmart</title>
<style>
  :root{
    --bg:#0f172a; --card:#ffffff; --muted:#64748b; --line:#e2e8f0;
    --brand:#4f46e5; --brand2:#06b6d4; --ok:#16a34a; --bad:#dc2626;
  }
  *{box-sizing:border-box}
  body{margin:0;font-family:system-ui,Segoe UI,Roboto,Helvetica,Arial,sans-serif;
       background:#f1f5f9;color:#0f172a}
  header{background:linear-gradient(90deg,var(--bg),#1e293b);color:#fff;
         position:sticky;top:0;z-index:10;box-shadow:0 2px 10px rgba(0,0,0,.15)}
  .bar{max-width:960px;margin:0 auto;display:flex;align-items:center;gap:20px;
       padding:14px 20px}
  .logo{font-weight:800;font-size:20px;letter-spacing:.3px;display:flex;
        align-items:center;gap:8px}
  .logo .dot{width:12px;height:12px;border-radius:50%;
             background:linear-gradient(135deg,var(--brand),var(--brand2))}
  nav{margin-left:auto;display:flex;gap:6px}
  nav a{color:#cbd5e1;text-decoration:none;padding:8px 14px;border-radius:8px;
        font-weight:600;font-size:14px}
  nav a:hover{background:rgba(255,255,255,.1);color:#fff}
  main{max-width:960px;margin:0 auto;padding:28px 20px}
  h1{font-size:26px;margin:0 0 6px}
  .sub{color:var(--muted);margin:0 0 22px}
  .grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(210px,1fr));
        gap:18px}
  .card{background:var(--card);border:1px solid var(--line);border-radius:14px;
        padding:18px;box-shadow:0 1px 3px rgba(15,23,42,.06);transition:.15s}
  .card:hover{transform:translateY(-3px);box-shadow:0 8px 24px rgba(15,23,42,.10)}
  .thumb{height:92px;border-radius:10px;margin-bottom:12px;
         background:linear-gradient(135deg,#e0e7ff,#cffafe);display:flex;
         align-items:center;justify-content:center;font-size:34px}
  .name{font-weight:700;margin:0 0 4px}
  .desc{color:var(--muted);font-size:14px;margin:0 0 10px;min-height:34px}
  .price{font-weight:800;color:var(--brand)}
  .panel{background:var(--card);border:1px solid var(--line);border-radius:14px;
         padding:22px;box-shadow:0 1px 3px rgba(15,23,42,.06);max-width:420px}
  .searchbar{display:flex;gap:10px;margin-bottom:20px}
  input{width:100%;padding:11px 14px;border:1px solid var(--line);border-radius:10px;
        font-size:15px;background:#fff}
  input:focus{outline:2px solid var(--brand);border-color:var(--brand)}
  label{display:block;font-weight:600;font-size:14px;margin:0 0 6px}
  .field{margin-bottom:14px}
  button{background:var(--brand);color:#fff;border:0;padding:11px 18px;
          border-radius:10px;font-weight:700;font-size:15px;cursor:pointer}
  button:hover{background:#4338ca}
  table{width:100%;border-collapse:collapse;background:#fff;border-radius:12px;
        overflow:hidden;border:1px solid var(--line)}
  th,td{padding:10px 12px;text-align:left;border-bottom:1px solid var(--line);font-size:14px}
  th{background:#f8fafc;color:var(--muted);text-transform:uppercase;font-size:12px;letter-spacing:.4px}
  .note{color:var(--muted);font-size:14px;margin:4px 0 16px}
  .alert{padding:14px 16px;border-radius:12px;margin:0 0 18px;font-size:14px;white-space:pre-wrap}
  .alert.bad{background:#fef2f2;border:1px solid #fecaca;color:var(--bad)}
  .alert.ok{background:#f0fdf4;border:1px solid #bbf7d0;color:var(--ok)}
  .tag{display:inline-block;background:#eef2ff;color:var(--brand);font-size:12px;
       font-weight:700;padding:3px 9px;border-radius:999px}
  footer{max-width:960px;margin:10px auto 40px;padding:0 20px;color:var(--muted);font-size:13px}
</style>
</head>
<body>
<header>
  <div class="bar">
    <div class="logo"><span class="dot"></span> ShopSmart</div>
    <nav>
      <a href="/">Home</a>
      <a href="/search">Search</a>
      <a href="/login">Login</a>
    </nav>
  </div>
</header>
<main>{{ body | safe }}</main>
<footer>ShopSmart demo · for authorized local security testing only.</footer>
</body>
</html>
"""

# little emoji "pictures" so product cards are not empty
EMOJI = {"Laptop": "💻", "Keyboard": "⌨️", "Mouse": "🖱️", "Monitor": "🖥️"}


def product_card(name, desc, price):
    icon = EMOJI.get(str(name), "🛍️")
    return f"""
      <div class="card">
        <div class="thumb">{icon}</div>
        <p class="name">{name}</p>
        <p class="desc">{desc}</p>
        <p class="price">${price}</p>
      </div>"""


@app.route("/")
def home():
    # The home listing uses a SAFE query (the injectable part is /search).
    db = get_db()
    rows = db.execute("SELECT name, description, price FROM products").fetchall()
    db.close()
    cards = "".join(product_card(r["name"], r["description"], r["price"]) for r in rows)
    body = f"""
      <h1>Welcome to ShopSmart 🛒</h1>
      <p class="sub">Your friendly (and intentionally insecure) practice shop.</p>
      <div class="grid">{cards}</div>
    """
    return render_template_string(BASE, title="Home", body=body)


# ---------------------------------------------------------------------------
# VULNERABLE ENDPOINT #1 — product search (error-based / UNION-based injection)
# ---------------------------------------------------------------------------
@app.route("/search")
def search():
    q = request.args.get("q", "")

    # THE WEAKNESS (unchanged): user input pasted straight into the SQL command.
    # The SAFE way would be a parameterized query:
    #     "... WHERE name LIKE ?", ('%' + q + '%')
    sql = "SELECT id, name, description, price FROM products " \
          "WHERE name LIKE '%" + q + "%'"
    print("[search] SQL:", sql)

    searchbar = f"""
      <form class="searchbar" method="get">
        <input name="q" value="{q}" placeholder="Search products…" autofocus>
        <button>Search</button>
      </form>"""

    db = get_db()
    try:
        rows = db.execute(sql).fetchall()
    except Exception as e:
        db.close()
        # A vulnerable app often leaks the database error — this is what an
        # attacker (and our analyzer) uses to CONFIRM the injection works.
        body = f"""
          <h1>Search</h1>
          <p class="sub">Find something to buy.</p>
          {searchbar}
          <div class="alert bad"><b>Database error:</b> {e}</div>"""
        return render_template_string(BASE, title="Search", body=body)
    db.close()

    cards = "".join(product_card(r["name"], r["description"], r["price"]) for r in rows)
    if not rows:
        cards = '<p class="note">No products matched your search.</p>'
    body = f"""
      <h1>Search</h1>
      <p class="sub">Find something to buy.</p>
      {searchbar}
      <p class="note"><span class="tag">{len(rows)} result(s)</span> for "<b>{q}</b>"</p>
      <div class="grid">{cards}</div>"""
    return render_template_string(BASE, title="Search", body=body)


# ---------------------------------------------------------------------------
# VULNERABLE ENDPOINT #2 — login (authentication-bypass injection)
# ---------------------------------------------------------------------------
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "")
        password = request.form.get("password", "")

        # THE WEAKNESS (unchanged): user input pasted straight into the SQL.
        # Typing   admin' --   as the username skips the password check.
        sql = "SELECT id, username, role FROM users " \
              "WHERE username = '" + username + "' AND password = '" + password + "'"
        print("[login] SQL:", sql)

        db = get_db()
        try:
            row = db.execute(sql).fetchone()
        except Exception as e:
            db.close()
            alert = f'<div class="alert bad"><b>Database error:</b> {e}</div>'
            return render_template_string(BASE, title="Login",
                                          body=login_panel(username, alert))
        db.close()

        if row:
            alert = f'<div class="alert ok">✅ Logged in as <b>{row["username"]}</b> ' \
                    f'(role: {row["role"]}). Welcome back!</div>'
            body = f'<h1>Account</h1><p class="sub">You are signed in.</p>' \
                   f'<div class="panel">{alert}</div>'
            return render_template_string(BASE, title="Account", body=body)
        else:
            alert = '<div class="alert bad">Invalid username or password.</div>'
            return render_template_string(BASE, title="Login",
                                          body=login_panel(username, alert))

    return render_template_string(BASE, title="Login", body=login_panel("", ""))


def login_panel(username, alert_html):
    return f"""
      <h1>Login</h1>
      <p class="sub">Sign in to your ShopSmart account.</p>
      <div class="panel">
        {alert_html}
        <form method="post">
          <div class="field">
            <label>Username</label>
            <input name="username" value="{username}" placeholder="your username">
          </div>
          <div class="field">
            <label>Password</label>
            <input name="password" type="password" placeholder="your password">
          </div>
          <button>Sign in</button>
        </form>
      </div>"""


if __name__ == "__main__":
    # host="127.0.0.1" = ONLY this computer can reach it (safe).
    # use_reloader=False = run as ONE process. (The reloader would start a second
    # process that can keep holding port 5000 after you close the window, making
    # the next run fail with "port already in use".)
    print("Starting ShopSmart on http://127.0.0.1:5000  (press CTRL+C to stop)")
    app.run(host="127.0.0.1", port=5000, debug=True, use_reloader=False)

"""
init_db.py
----------
Builds the small practice database used by our deliberately-vulnerable website.

Run it once (or any time you want to reset the data):
    python init_db.py

It creates a file called `database.db` next to this script. That file is the
whole database (we use SQLite, a tiny database that lives in a single file, so
there is no separate database server to install).
"""

import os
import sqlite3

# Work out the folder this script lives in, so the database is always created
# right next to it no matter where you run the command from.
HERE = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(HERE, "database.db")

# If a database already exists, delete it so we always start fresh.
if os.path.exists(DB_PATH):
    os.remove(DB_PATH)

connection = sqlite3.connect(DB_PATH)
cursor = connection.cursor()

# --- Create the tables (the "shapes" of our data) ------------------------
cursor.executescript(
    """
    CREATE TABLE users (
        id       INTEGER PRIMARY KEY,
        username TEXT NOT NULL,
        password TEXT NOT NULL,   -- stored in plain text ON PURPOSE (insecure!)
        role     TEXT NOT NULL
    );

    CREATE TABLE products (
        id          INTEGER PRIMARY KEY,
        name        TEXT NOT NULL,
        description TEXT NOT NULL,
        price       REAL NOT NULL
    );

    CREATE TABLE flags (
        id   INTEGER PRIMARY KEY,
        flag TEXT NOT NULL   -- the "treasure" an attacker is meant to steal
    );
    """
)

# --- Fill the tables with some fake data ---------------------------------
users = [
    ("admin", "S3cr3t_Admin_Pw!", "admin"),
    ("alice", "alicepass", "user"),
    ("bob", "bob123", "user"),
]
cursor.executemany(
    "INSERT INTO users (username, password, role) VALUES (?, ?, ?)", users
)

products = [
    ("Laptop", "A fast laptop for students", 899.99),
    ("Keyboard", "Mechanical keyboard, clicky", 49.50),
    ("Mouse", "Wireless mouse", 19.99),
    ("Monitor", "27 inch 1440p monitor", 229.00),
]
cursor.executemany(
    "INSERT INTO products (name, description, price) VALUES (?, ?, ?)", products
)

cursor.execute(
    "INSERT INTO flags (flag) VALUES (?)", ("CTF{sql_injection_confirmed}",)
)

connection.commit()
connection.close()

print("Database created at:", DB_PATH)
print("Users:", len(users), "| Products:", len(products), "| Flags: 1")

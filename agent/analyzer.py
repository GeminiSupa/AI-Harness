"""
analyzer.py
-----------
The "analyzer" looks at a web page the website sent back and decides whether it
shows signs of a SUCCESSFUL SQL injection.

This is the part of the agent that recognises "it worked". Right now it checks
two simple, reliable signs:
  1. a database ERROR message leaked onto the page (proof the input broke the
     SQL query) -- this is called "error-based" detection.
  2. secret data we were trying to steal (our practice flag) appeared on the page.

(Later we can add "boolean-based" and "time-based" detection for weaknesses that
do not leak an error. Those are noted as future work.)
"""

import re

# Common pieces of text that appear in database error messages. If we see any of
# these on the page, the database complained -- which means our input reached it.
SQL_ERROR_SIGNS = [
    "you have an error in your sql",
    "sql syntax",
    "sqlite",
    "unrecognized token",
    "unterminated",
    "syntax error",
    "no such table",       # e.g. a UNION onto a table that does not exist
    "no such column",      # e.g. a wrong column name in a UNION
    "database error",      # the app's own label for any leaked DB error
    "mysql",
    "odbc",
    "warning: pg_",
]


def looks_like_sql_error(response_text):
    """Return the error sign we found (as evidence), or None if there is none."""
    text = response_text.lower()
    for sign in SQL_ERROR_SIGNS:
        if sign in text:
            return sign
    return None


def contains_flag(response_text):
    """Return the stolen flag (like CTF{...}) if it appears, else None."""
    match = re.search(r"CTF\{[^}]*\}", response_text)
    return match.group(0) if match else None

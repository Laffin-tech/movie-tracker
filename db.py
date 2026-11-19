"""
db.py: every SQL query in the app lives here.

main.py never writes SQL itself. It calls one of these functions and
gets back plain dicts, which keeps the routes short and makes the
queries easy to test on their own.

All queries use ? placeholders. Never build SQL with f-strings: user
input inside an f-string is how SQL injection happens.

You will add one function per query here from P5 onward.
"""

import os
import sqlite3
from pathlib import Path

# schema.sql sits next to this file, so find it relative to here rather
# than relative to wherever the app happened to be started from.
SCHEMA_PATH = Path(__file__).parent / "schema.sql"


def get_connection():
    """Open the SQLite database named by DATABASE_PATH (default tracker.db).

    row_factory = sqlite3.Row lets us read columns by name, and the
    foreign_keys pragma makes ON DELETE CASCADE actually work.
    """
    path = os.environ.get("DATABASE_PATH", "tracker.db")
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    """Create the tables if they do not exist yet. Safe to run every start."""
    with get_connection() as conn:
        conn.executescript(SCHEMA_PATH.read_text(encoding="utf-8"))

def save_movie(movie):
    with get_connection() as conn:
        conn.execute(
            """
            INSERT INTO movies (tmdb_id, title, year, overview, poster_url)
            VALUES (?, ?, ?, ?, ?)
            ON CONFLICT(tmdb_id) DO NOTHING
            """,
            (
                movie["tmdb_id"],
                movie["title"],
                movie["year"],
                movie["overview"],
                movie["poster_url"],
            ),
        )

def list_saved():
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT tmdb_id, title, year, status "
            "FROM movies ORDER BY title ASC, tmdb_id ASC"
        ).fetchall()
    return [dict(row) for row in rows]

def list_with_ratings():
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT m.tmdb_id, m.title, m.year, r.stars "
            "FROM movies AS m LEFT JOIN ratings AS r"
            "ON m.tmdb_id = r.tmdb_id ASC"
            "ORDER BY m.title ASC, tmdb_id ASC"
        ).fetchall()
    return [dict(row) for row in rows]

def rating_summmary():
    with get_connection() as conn:
        row = conn.execute(
            "SELECT COUNT(m.tmdb_id) AS saved, "
            "COUNT (r.stars) AS rated, "
            "ROUND(AVG(r.stars), 2) AS average "
            "FROM movies AS m LEFT JOIN ratings AS r "
            "ON m.tmdb_id = r.tmdb_id"
        ).fetchone()
    return dict(row)
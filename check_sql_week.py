"""Copy beside db.py. Uses a temporary database, never tracker.db."""
from pathlib import Path
from tempfile import TemporaryDirectory
import os
import sqlite3

with TemporaryDirectory(prefix="sql-week-") as folder:
    os.environ["DATABASE_PATH"] = str(Path(folder) / "test.db")
    os.environ["TMDB_MODE"] = "demo"
    import db
    db.init_db()
    # These are explicit local test records, independent of the API.
    alien = dict(tmdb_id=348, title="Alien", year="1979",
                 overview="Test record", poster_url=None)
    moon = dict(tmdb_id=573, title="Moon", year="2009",
                overview="Test record", poster_url=None)
    db.save_movie(alien)
    db.save_movie(alien)
    assert len(db.list_saved()) == 1, "Saving twice created a duplicate."
    db.save_movie(moon)
    assert [r["title"] for r in db.list_saved()] == ["Alien", "Moon"]
    # A fresh independent connection proves the writes were committed.
    conn = sqlite3.connect(os.environ["DATABASE_PATH"])
    try:
        assert conn.execute("SELECT COUNT(*) FROM movies").fetchone()[0] == 2
    finally:
        conn.close()
    print("P5 PASS: two distinct rows, ordered, committed to the database.")
    if not all(hasattr(db, n) for n in ("list_with_ratings", "rating_summary")):
        print("P6 pending: add list_with_ratings and rating_summary next.")
    else:
        assert db.rating_summary() == {"saved": 2, "rated": 0, "average": None}
        with db.connection() as conn:
            conn.execute("INSERT INTO ratings(tmdb_id, stars) VALUES (?, ?)", (348, 5))
        rows = db.list_with_ratings()
        assert [(r["title"], r["stars"]) for r in rows] == [("Alien", 5), ("Moon", None)]
        assert db.rating_summary() == {"saved": 2, "rated": 1, "average": 5.0}
        print("P6 PASS: unrated movie retained; average uses the one actual rating.")
print("Temporary test database removed. Your tracker data was not changed.")

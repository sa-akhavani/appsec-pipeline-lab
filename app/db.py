"""Data access for the leaderboard. Deliberately mixes safe and unsafe patterns.

`run_raw` is the "internal wrapper" every real codebase has: a helper that hides the database
call. Semgrep's open-source taint engine works inside one function at a time, so it can't follow
request data into `run_raw` unless you declare `run_raw` a sink. CodeQL follows it on its own.
"""
import os
import sqlite3
from pathlib import Path

# DB_PATH is configurable so a hardened container can keep its root filesystem read-only.
DB_PATH = Path(os.environ.get("DB_PATH", Path(__file__).with_name("leaderboard.db")))

SEED = [
    ("alice", "alice@example.invalid", 9100, "plays support"),
    ("bob", "bob@example.invalid", 8800, "<b>bold</b> bio, stored as HTML"),
    ("carol", "carol@example.invalid", 7300, "speedrunner"),
    ("admin", "admin@example.invalid", 0, "do not show on the board"),
]


def connect() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init() -> None:
    with connect() as conn:
        conn.execute("DROP TABLE IF EXISTS players")
        conn.execute(
            "CREATE TABLE players (id INTEGER PRIMARY KEY, name TEXT, email TEXT, score INTEGER, bio TEXT)"
        )
        conn.executemany("INSERT INTO players (name, email, score, bio) VALUES (?, ?, ?, ?)", SEED)


def run_raw(sql: str):
    """Run a SQL string as-is. Callers are supposed to build it safely. Many don't."""
    with connect() as conn:
        return [dict(r) for r in conn.execute(sql).fetchall()]


def get_player(player_id: int):
    # SAFE: parameterized query.
    with connect() as conn:
        row = conn.execute("SELECT id, name, score, bio FROM players WHERE id = ?", (player_id,)).fetchone()
        return dict(row) if row else None


def top_players(limit: int):
    # SAFE: int() before formatting. A taint rule must treat int() as a sanitizer or it flags this.
    with connect() as conn:
        rows = conn.execute(f"SELECT name, score FROM players WHERE name != 'admin' ORDER BY score DESC LIMIT {int(limit)}")
        return [dict(r) for r in rows.fetchall()]


def update_bio(player_id: int, bio: str) -> None:
    with connect() as conn:
        conn.execute("UPDATE players SET bio = ? WHERE id = ?", (bio, player_id))

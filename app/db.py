import sqlite3

from .config import DB_PATH

SCHEMA = """
CREATE TABLE IF NOT EXISTS incidents (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    ticket_no   TEXT UNIQUE NOT NULL,
    type        TEXT NOT NULL,
    description TEXT NOT NULL,
    location    TEXT NOT NULL,
    urgency     TEXT NOT NULL CHECK (urgency IN ('niski', 'sredni', 'wysoki', 'krytyczny')),
    photo_path  TEXT,
    status      TEXT NOT NULL DEFAULT 'nowe',
    reporter    TEXT,
    created_at  TEXT NOT NULL DEFAULT (datetime('now'))
);
"""


def get_conn() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH, timeout=10)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db() -> None:
    conn = sqlite3.connect(DB_PATH)
    try:
        conn.executescript(SCHEMA)
        conn.commit()
    finally:
        conn.close()


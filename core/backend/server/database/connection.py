"""SQLite database connection for the Toolkit."""

import sqlite3
from pathlib import Path

from server.settings.paths import DB_PATH, DATABASE_DIR


def get_connection():
    """Open and return a SQLite connection to the toolkit database."""
    DATABASE_DIR.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    return conn

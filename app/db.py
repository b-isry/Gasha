"""SQLite helper and schema init."""

import sqlite3
from contextlib import contextmanager
from pathlib import Path

from app.config import settings


def connect(db_path: str | None = None) -> sqlite3.Connection:
    conn = sqlite3.connect(db_path or settings.db_path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    conn.execute("PRAGMA secure_delete = ON")
    return conn


@contextmanager
def session(db_path: str | None = None):
    conn = connect(db_path)
    try:
        yield conn
    finally:
        conn.close()


def wipe_user(conn: sqlite3.Connection, user_id: str) -> None:
    """Delete a user; FKs cascade to proof_items, friends_circle, case_shares, recipes,
    meta_connections. Then checkpoint + vacuum so deleted pages leave the files."""
    conn.execute("DELETE FROM users WHERE id = ?", (user_id,))
    conn.commit()
    conn.execute("PRAGMA wal_checkpoint(TRUNCATE)")
    conn.execute("VACUUM")
    conn.execute("PRAGMA wal_checkpoint(TRUNCATE)")


def init_db(db_path: str | None = None) -> None:
    schema = Path(settings.schema_path).read_text(encoding="utf-8")
    conn = connect(db_path)
    try:
        conn.executescript(schema)
        conn.commit()
    finally:
        conn.close()

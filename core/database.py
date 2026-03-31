"""
RZ Upscaller - SQLite Database Module
Handles settings persistence. Separate from RZ Studio & RZ Autometadata.
"""

import sqlite3
import os

_APP_DIR = os.path.join(os.environ.get("APPDATA", os.path.expanduser("~")), "RZUpscaller")
os.makedirs(_APP_DIR, exist_ok=True)
DB_PATH = os.path.join(_APP_DIR, "rz_upscaller.db")


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS settings (
            key TEXT PRIMARY KEY,
            value TEXT DEFAULT ''
        )
    """)
    conn.commit()
    conn.close()


def save_setting(key, value):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO settings (key, value) VALUES (?, ?)
        ON CONFLICT(key) DO UPDATE SET value = excluded.value
    """, (key, str(value)))
    conn.commit()
    conn.close()


def get_setting(key, default=""):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT value FROM settings WHERE key = ?", (key,))
    row = cursor.fetchone()
    conn.close()
    return row["value"] if row else default


def clear_all():
    """Clear all data (unused but kept for compatibility)."""
    pass


init_db()

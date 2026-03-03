import sqlite3
import os

# Absolute DB path (safer)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_NAME = os.path.join(BASE_DIR, "users.db")


def get_db():
    conn = sqlite3.connect(DB_NAME, timeout=10)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    conn = get_db()
    try:
        cur = conn.cursor()

        # ---------------- USERS TABLE ----------------
        cur.execute("""
        CREATE TABLE IF NOT EXISTS users(
            email TEXT PRIMARY KEY,
            password TEXT NOT NULL,
            role TEXT DEFAULT 'user',
            created_at TEXT NOT NULL
        )
        """)

        # ---------------- MEETINGS TABLE ----------------
        cur.execute("""
        CREATE TABLE IF NOT EXISTS meetings(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_email TEXT NOT NULL,
            transcript TEXT,
            summary TEXT,
            language TEXT,
            created_at TEXT NOT NULL,
            FOREIGN KEY (user_email)
            REFERENCES users(email)
            ON DELETE CASCADE
        )
        """)

        # ---------------- INDEX FOR PERFORMANCE ----------------
        cur.execute("""
        CREATE INDEX IF NOT EXISTS idx_user_email
        ON meetings(user_email)
        """)

        conn.commit()

    finally:
        conn.close()
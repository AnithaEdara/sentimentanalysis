import sqlite3
import os
from contextlib import closing


DB_PATH = os.path.join(os.path.dirname(__file__), "history.db")


def init_db():
    with closing(sqlite3.connect(DB_PATH)) as conn:
        cur = conn.cursor()
        cur.execute(
            """
        CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            message TEXT NOT NULL,
            sentiment TEXT NOT NULL,
            timestamp TEXT NOT NULL
        )
        """
        )
        conn.commit()


def add_message(message: str, sentiment: str, timestamp: str):
    with closing(sqlite3.connect(DB_PATH)) as conn:
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO messages (message, sentiment, timestamp) VALUES (?, ?, ?)",
            (message, sentiment, timestamp),
        )
        conn.commit()


def get_history():
    with closing(sqlite3.connect(DB_PATH)) as conn:
        cur = conn.cursor()
        cur.execute("SELECT id, message, sentiment, timestamp FROM messages ORDER BY id DESC")
        rows = cur.fetchall()
    return [dict(id=r[0], message=r[1], sentiment=r[2], timestamp=r[3]) for r in rows]


def clear_history():
    with closing(sqlite3.connect(DB_PATH)) as conn:
        cur = conn.cursor()
        cur.execute("DELETE FROM messages")
        conn.commit()


def get_stats():
    with closing(sqlite3.connect(DB_PATH)) as conn:
        cur = conn.cursor()
        cur.execute(
            "SELECT sentiment, COUNT(1) FROM messages GROUP BY sentiment"
        )
        rows = cur.fetchall()
    counts = {r[0]: r[1] for r in rows}
    return {
        "Positive": counts.get("Positive", 0),
        "Negative": counts.get("Negative", 0),
        "Neutral": counts.get("Neutral", 0),
    }

import sqlite3
import os
from contextlib import closing
from typing import Optional


DB_PATH = os.path.join(os.path.dirname(__file__), "history.db")


def _connect():
    return sqlite3.connect(DB_PATH)


def init_db():
    with closing(_connect()) as conn:
        cur = conn.cursor()

        cur.execute(
            """
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL UNIQUE,
            password_hash TEXT NOT NULL,
            role TEXT NOT NULL DEFAULT 'customer'
        )
        """
        )

        # Messages table with optional user_id and status
        cur.execute(
            """
        CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            message TEXT NOT NULL,
            sentiment TEXT NOT NULL,
            timestamp TEXT NOT NULL,
            user_id INTEGER,
            status TEXT NOT NULL DEFAULT 'Pending'
        )
        """
        )

        # Ensure columns exist if upgrading from older schema
        cur.execute("PRAGMA table_info(messages)")
        cols = [r[1] for r in cur.fetchall()]
        if 'user_id' not in cols:
            cur.execute("ALTER TABLE messages ADD COLUMN user_id INTEGER")
        if 'status' not in cols:
            cur.execute("ALTER TABLE messages ADD COLUMN status TEXT DEFAULT 'Pending'")
        if 'admin_reply' not in cols:
            cur.execute("ALTER TABLE messages ADD COLUMN admin_reply TEXT")
        if 'reply_timestamp' not in cols:
            cur.execute("ALTER TABLE messages ADD COLUMN reply_timestamp TEXT")

        conn.commit()


def create_user(username: str, password_hash: str, role: str = 'customer') -> int:
    with closing(_connect()) as conn:
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)",
            (username, password_hash, role),
        )
        conn.commit()
        return cur.lastrowid


def get_user_by_username(username: str) -> Optional[dict]:
    with closing(_connect()) as conn:
        cur = conn.cursor()
        cur.execute("SELECT id, username, password_hash, role FROM users WHERE username = ?", (username,))
        r = cur.fetchone()
        if not r:
            return None
        return dict(id=r[0], username=r[1], password_hash=r[2], role=r[3])


def add_message(message: str, sentiment: str, timestamp: str, user_id: Optional[int] = None):
    with closing(_connect()) as conn:
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO messages (message, sentiment, timestamp, user_id, status) VALUES (?, ?, ?, ?, ?)",
            (message, sentiment, timestamp, user_id, 'Pending'),
        )
        conn.commit()
        return cur.lastrowid


def get_history():
    with closing(_connect()) as conn:
        cur = conn.cursor()
        cur.execute("SELECT id, message, sentiment, timestamp, user_id, status, admin_reply, reply_timestamp FROM messages ORDER BY id DESC")
        rows = cur.fetchall()
    return [dict(id=r[0], message=r[1], sentiment=r[2], timestamp=r[3], user_id=r[4], status=r[5], admin_reply=r[6], reply_timestamp=r[7]) for r in rows]


def get_message_by_id(message_id: int):
    with closing(_connect()) as conn:
        cur = conn.cursor()
        cur.execute("SELECT id, message, sentiment, timestamp, user_id, status, admin_reply, reply_timestamp FROM messages WHERE id = ?", (message_id,))
        r = cur.fetchone()
        if not r:
            return None
        return dict(id=r[0], message=r[1], sentiment=r[2], timestamp=r[3], user_id=r[4], status=r[5], admin_reply=r[6], reply_timestamp=r[7])


def get_history_by_user(user_id: int):
    with closing(_connect()) as conn:
        cur = conn.cursor()
        cur.execute("SELECT id, message, sentiment, timestamp, status, admin_reply, reply_timestamp FROM messages WHERE user_id = ? ORDER BY id DESC", (user_id,))
        rows = cur.fetchall()
    return [dict(id=r[0], message=r[1], sentiment=r[2], timestamp=r[3], status=r[4], admin_reply=r[5], reply_timestamp=r[6]) for r in rows]


def clear_history():
    with closing(_connect()) as conn:
        cur = conn.cursor()
        cur.execute("DELETE FROM messages")
        conn.commit()


def get_stats():
    with closing(_connect()) as conn:
        cur = conn.cursor()
        cur.execute("SELECT sentiment, COUNT(1) FROM messages GROUP BY sentiment")
        rows = cur.fetchall()
    counts = {r[0]: r[1] for r in rows}
    return {
        "Positive": counts.get("Positive", 0),
        "Negative": counts.get("Negative", 0),
        "Neutral": counts.get("Neutral", 0),
    }


def get_stats_by_user(user_id: int):
    with closing(_connect()) as conn:
        cur = conn.cursor()
        cur.execute("SELECT COUNT(1) FROM messages WHERE user_id = ?", (user_id,))
        r = cur.fetchone()
    return {"total_messages": r[0] if r else 0}


def get_all_messages_count():
    with closing(_connect()) as conn:
        cur = conn.cursor()
        cur.execute("SELECT COUNT(1) FROM messages")
        r = cur.fetchone()
    return r[0] if r else 0


def get_resolved_pending_counts():
    with closing(_connect()) as conn:
        cur = conn.cursor()
        cur.execute("SELECT status, COUNT(1) FROM messages GROUP BY status")
        rows = cur.fetchall()
    counts = {r[0]: r[1] for r in rows}
    return {"Resolved": counts.get("Resolved", 0), "Pending": counts.get("Pending", 0)}


def get_sentiment_distribution_all():
    return get_stats()


def update_message_status(message_id: int, status: str) -> bool:
    with closing(_connect()) as conn:
        cur = conn.cursor()
        cur.execute("UPDATE messages SET status = ? WHERE id = ?", (status, message_id))
        conn.commit()
        return cur.rowcount > 0


def save_reply(message_id: int, admin_reply: str, reply_timestamp: str) -> bool:
    with closing(_connect()) as conn:
        cur = conn.cursor()
        cur.execute(
            "UPDATE messages SET admin_reply = ?, reply_timestamp = ?, status = ? WHERE id = ?",
            (admin_reply, reply_timestamp, 'Resolved', message_id)
        )
        conn.commit()
        return cur.rowcount > 0


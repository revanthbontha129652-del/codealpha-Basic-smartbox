"""
SQLite database operations for SmartBot – Customer Support Assistant.

Manages initialization, saving chat messages, fetching conversation history,
and clearing stored conversations using parameterized SQL queries.
"""

from contextlib import closing
from datetime import datetime
import os
import sqlite3
from typing import Dict, List, Optional


BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DEFAULT_DB_PATH = os.path.join(BASE_DIR, "smartbot.db")


def get_connection(db_path: str = DEFAULT_DB_PATH) -> sqlite3.Connection:
    """Create and return a SQLite connection configured with row dicts."""
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn


def init_db(db_path: str = DEFAULT_DB_PATH) -> None:
    """Create the chat_history table if it does not already exist."""
    try:
        with closing(get_connection(db_path)) as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS chat_history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_message TEXT NOT NULL,
                    bot_response TEXT NOT NULL,
                    timestamp TEXT NOT NULL
                )
                """
            )
            conn.commit()
    except sqlite3.Error as exc:
        raise RuntimeError(f"Failed to initialize database: {exc}") from exc


def save_message(
    user_message: str,
    bot_response: str,
    timestamp: Optional[str] = None,
    db_path: str = DEFAULT_DB_PATH,
) -> Dict[str, object]:
    """Insert a user message and bot response pair into chat_history."""
    created_at = timestamp or datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    try:
        with closing(get_connection(db_path)) as conn:
            cursor = conn.execute(
                """
                INSERT INTO chat_history (user_message, bot_response, timestamp)
                VALUES (?, ?, ?)
                """,
                (user_message, bot_response, created_at),
            )
            conn.commit()
            return {
                "id": cursor.lastrowid,
                "user_message": user_message,
                "bot_response": bot_response,
                "timestamp": created_at,
            }
    except sqlite3.Error as exc:
        raise RuntimeError(f"Failed to save chat message: {exc}") from exc


def get_chat_history(db_path: str = DEFAULT_DB_PATH) -> List[Dict[str, object]]:
    """Fetch all saved conversations ordered chronologically."""
    try:
        with closing(get_connection(db_path)) as conn:
            rows = conn.execute(
                """
                SELECT id, user_message, bot_response, timestamp
                FROM chat_history
                ORDER BY id ASC
                """
            ).fetchall()
            return [
                {
                    "id": row["id"],
                    "user_message": row["user_message"],
                    "bot_response": row["bot_response"],
                    "timestamp": row["timestamp"],
                }
                for row in rows
            ]
    except sqlite3.Error as exc:
        raise RuntimeError(f"Failed to load chat history: {exc}") from exc


def clear_chat_history(db_path: str = DEFAULT_DB_PATH) -> int:
    """Delete all rows from chat_history and return the number removed."""
    try:
        with closing(get_connection(db_path)) as conn:
            cursor = conn.execute("DELETE FROM chat_history")
            conn.commit()
            return cursor.rowcount
    except sqlite3.Error as exc:
        raise RuntimeError(f"Failed to clear chat history: {exc}") from exc

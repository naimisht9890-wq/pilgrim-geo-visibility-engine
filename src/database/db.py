
import sqlite3
from pathlib import Path

DB_PATH = Path("data/geo_engine.db")


def get_connection():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(DB_PATH)

    connection.execute("""
        CREATE TABLE IF NOT EXISTS discussions (
            source_id TEXT PRIMARY KEY,
            source TEXT NOT NULL,
            title TEXT,
            text TEXT,
            url TEXT NOT NULL,
            created_at TEXT,
            community TEXT,
            collected_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)

    connection.commit()

    return connection


def save_discussion(discussion):
    connection = get_connection()

    try:
        connection.execute("""
            INSERT OR IGNORE INTO discussions
            (source_id, source, title, text, url, created_at, community)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            discussion["source_id"],
            discussion["source"],
            discussion["title"],
            discussion["text"],
            discussion["url"],
            discussion["created_at"],
            discussion.get("community")
        ))

        connection.commit()

    finally:
        connection.close()


if __name__ == "__main__":
    connection = get_connection()
    print("Database initialized successfully!")
    connection.close()


import sqlite3
from pathlib import Path

# Locate the project root
BASE_DIR = Path(__file__).resolve().parents[2]

# Database location
DB_PATH = BASE_DIR / "data" / "geo_engine.db"


def get_connection():
    """Create database and discussions table if they don't exist."""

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
    """Save a discussion without inserting duplicates."""

    connection = get_connection()

    try:
        connection.execute("""
            INSERT OR IGNORE INTO discussions
            (source_id, source, title, text, url, created_at, community)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            discussion["source_id"],
            discussion["source"],
            discussion.get("title"),
            discussion.get("text"),
            discussion["url"],
            discussion.get("created_at"),
            discussion.get("community")
        ))

        connection.commit()

    finally:
        connection.close()

def get_all_discussions():
    """Retrieve all stored discussions."""

    connection = get_connection()

    try:
        cursor = connection.execute("""
            SELECT
                source_id,
                source,
                title,
                text,
                url,
                created_at,
                community,
                collected_at
            FROM discussions
            ORDER BY collected_at DESC
        """)

        columns = [column[0] for column in cursor.description]

        return [
            dict(zip(columns, row))
            for row in cursor.fetchall()
        ]

    finally:
        connection.close()



if __name__ == "__main__":
    connection = get_connection()
    print("Database initialized successfully!")
    print(f"Database location: {DB_PATH}")
    connection.close()

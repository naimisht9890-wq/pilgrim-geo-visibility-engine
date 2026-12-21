
import os
import requests
from dotenv import load_dotenv

from src.database.db import get_all_discussions

load_dotenv()

SUPABASE_URL = os.getenv("SUPABASE_URL", "").rstrip("/")
SUPABASE_SECRET_KEY = os.getenv("SUPABASE_SECRET_KEY")

TABLE_URL = f"{SUPABASE_URL}/rest/v1/discussions"

HEADERS = {
    "apikey": SUPABASE_SECRET_KEY,
    "Content-Type": "application/json",
    "Prefer": "resolution=merge-duplicates,return=minimal"
}


def migrate():
    if not SUPABASE_URL or not SUPABASE_SECRET_KEY:
        raise ValueError("Supabase credentials are missing.")

    records = get_all_discussions()

    print("SQLite records found:", len(records))

    if not records:
        print("No records to migrate.")
        return

    for start in range(0, len(records), 100):
        batch = records[start:start + 100]

        response = requests.post(
            TABLE_URL,
            params={"on_conflict": "source_id"},
            headers=HEADERS,
            json=batch,
            timeout=30
        )

        response.raise_for_status()

        print(
            f"Uploaded batch: "
            f"{start + 1}-{start + len(batch)}"
        )

    # Verify the migrated source IDs.
    verify_response = requests.get(
        TABLE_URL,
        params={"select": "source_id"},
        headers={"apikey": SUPABASE_SECRET_KEY},
        timeout=30
    )

    verify_response.raise_for_status()

    supabase_ids = {
        item["source_id"]
        for item in verify_response.json()
    }

    sqlite_ids = {
        item["source_id"]
        for item in records
    }

    missing_ids = sqlite_ids - supabase_ids

    print("\nMigration verification:")
    print("SQLite unique IDs:", len(sqlite_ids))
    print("Supabase unique IDs:", len(supabase_ids))
    print("Missing IDs:", len(missing_ids))

    if missing_ids:
        raise RuntimeError("Migration verification failed.")

    print("\nMigration completed successfully!")


if __name__ == "__main__":
    migrate()

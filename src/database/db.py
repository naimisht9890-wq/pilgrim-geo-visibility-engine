
import os
import time
import requests
from dotenv import load_dotenv

load_dotenv()

SUPABASE_URL = os.getenv("SUPABASE_URL", "").rstrip("/")
SUPABASE_SECRET_KEY = os.getenv("SUPABASE_SECRET_KEY")

TABLE_URL = f"{SUPABASE_URL}/rest/v1/discussions"

HEADERS = {
    "apikey": SUPABASE_SECRET_KEY or "",
    "Content-Type": "application/json",
    "Prefer": "resolution=merge-duplicates,return=minimal"
}


def check_configuration():
    if not SUPABASE_URL or not SUPABASE_SECRET_KEY:
        raise ValueError("Supabase credentials are missing from .env")


def request_with_retry(method, url, **kwargs):
    max_attempts = 3

    for attempt in range(1, max_attempts + 1):
        try:
            response = requests.request(
                method,
                url,
                **kwargs
            )
            response.raise_for_status()
            return response

        except (
            requests.exceptions.SSLError,
            requests.exceptions.ConnectionError,
            requests.exceptions.Timeout
        ):
            if attempt == max_attempts:
                raise

            wait_seconds = attempt * 2
            print(
                f"Supabase connection interrupted. "
                f"Retrying in {wait_seconds} seconds "
                f"({attempt}/{max_attempts - 1})..."
            )
            time.sleep(wait_seconds)


def save_discussion(discussion):
    check_configuration()

    request_with_retry(
        "POST",
        TABLE_URL,
        params={"on_conflict": "source_id"},
        headers=HEADERS,
        json=discussion,
        timeout=30
    )


def get_all_discussions():
    check_configuration()

    records = []
    start = 0
    page_size = 1000

    while True:
        headers = {
            "apikey": SUPABASE_SECRET_KEY,
            "Range-Unit": "items",
            "Range": f"{start}-{start + page_size - 1}"
        }

        response = request_with_retry(
            "GET",
            TABLE_URL,
            params={
                "select": "*",
                "order": "collected_at.desc"
            },
            headers=headers,
            timeout=30
        )

        batch = response.json()
        records.extend(batch)

        if len(batch) < page_size:
            break

        start += page_size

    return records


import os
import hashlib
import requests
from dotenv import load_dotenv

from src.processing.ingest import ingest_discussion
from src.database.db import get_all_discussions

load_dotenv()

API_KEY = os.getenv("TAVILY_API_KEY")
API_URL = "https://api.tavily.com/search"

SEARCH_QUERIES = [
    "hair fall personal experiences questions India",
    "sudden hair fall causes personal experiences India",
    "hair growth routine product experiences India"
]


def search_discussions(query):
    if not API_KEY:
        raise ValueError("TAVILY_API_KEY is missing. Check your .env file.")

    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }

    payload = {
        "query": query,
        "search_depth": "advanced",
        "max_results": 20,
        "include_domains": ["quora.com"]
    }

    response = requests.post(
        API_URL,
        headers=headers,
        json=payload,
        timeout=30
    )

    response.raise_for_status()
    return response.json()


def collect_discussions():
    existing = {
        item["source_id"] for item in get_all_discussions()
    }

    for query in SEARCH_QUERIES:
        print(f"\nSearching: {query}")

        data = search_discussions(query)
        results = data.get("results", [])

        print(f"Results found: {len(results)}")

        for result in results:
            url = result.get("url", "").strip()
            title = result.get("title", "").strip()
            content = result.get("content", "").strip()

            if not url or not title:
                continue

            source_id = hashlib.sha256(
                url.encode("utf-8")
            ).hexdigest()

            if source_id in existing:
                continue

            raw_discussion = {
                "source_id": source_id,
                "title": title,
                "text": content,
                "url": url,
                "created_at": result.get("published_date"),
                "community": "Quora"
            }

            if ingest_discussion(raw_discussion, source="quora"):
                existing.add(source_id)

    print("\nCollection completed.")

    final_records = get_all_discussions()
    print(f"Total records in database: {len(final_records)}")


if __name__ == "__main__":
    collect_discussions()

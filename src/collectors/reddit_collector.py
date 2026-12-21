import hashlib
import os
from datetime import datetime, timezone

import praw
from dotenv import load_dotenv

from src.database.db import get_all_discussions
from src.processing.ingest import ingest_discussion
from src.config.search_terms import TARGET_COMMUNITIES

load_dotenv()


def collect_reddit_discussions():
    client_id = os.getenv("REDDIT_CLIENT_ID")
    client_secret = os.getenv("REDDIT_CLIENT_SECRET")
    user_agent = os.getenv(
        "REDDIT_USER_AGENT",
        "pilgrim-geo-visibility-engine/1.0",
    )

    if not client_id or not client_secret:
        print("\nReddit collection skipped: Reddit API credentials are not configured.")
        return

    reddit = praw.Reddit(
        client_id=client_id,
        client_secret=client_secret,
        user_agent=user_agent,
    )

    existing = {item["source_id"] for item in get_all_discussions()}
    queries = [
        "hair fall India",
        "hair growth serum India",
        "hair loss routine",
    ]
    new_count = 0

    for community in TARGET_COMMUNITIES:
        for query in queries:
            try:
                subreddit = reddit.subreddit(community)
                for submission in subreddit.search(query, sort="new", time_filter="year", limit=20):
                    url = f"https://www.reddit.com{submission.permalink}"
                    source_id = hashlib.sha256(url.encode("utf-8")).hexdigest()
                    if source_id in existing:
                        continue

                    text = submission.selftext.strip()
                    title = submission.title.strip()
                    if not title and not text:
                        continue

                    created_at = datetime.fromtimestamp(
                        submission.created_utc,
                        tz=timezone.utc,
                    ).isoformat()

                    raw = {
                        "source_id": source_id,
                        "title": title,
                        "text": text,
                        "url": url,
                        "created_at": created_at,
                        "community": community,
                    }
                    if ingest_discussion(raw, source="reddit"):
                        existing.add(source_id)
                        new_count += 1
            except Exception as exc:
                print(f"Reddit collection issue for r/{community}: {exc}")

    print(f"\nReddit collection completed. New records: {new_count}")

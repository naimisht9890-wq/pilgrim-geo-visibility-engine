
import csv
from pathlib import Path

from src.database.db import get_all_discussions

BASE_DIR = Path(__file__).resolve().parents[2]
OUTPUT_FILE = BASE_DIR / "output" / "discussion_review.csv"

RELEVANCE_TERMS = [
    "hair fall",
    "hairfall",
    "hair loss",
    "hair growth",
    "hair regrowth",
    "hair shedding",
    "hair thinning",
    "hair density",
    "hair care",
    "haircare",
    "hair routine",
    "hair breakage",
    "balding",
    "bald",
    "receding hairline",
]

REVIEW_TERMS = [
    "psoriasis",
    "arata",
    "hair loss & treatments",
]


def audit_discussions():
    records = get_all_discussions()

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

    audited = []

    for record in records:
        title = record.get("title") or ""
        content = record.get("text") or ""

        combined = f"{title} {content}".lower()

        if any(term in combined for term in REVIEW_TERMS):
            status = "manual_review"
            reason = "Potentially off-topic, brand-only or broad category result"

        elif any(term in combined for term in RELEVANCE_TERMS):
            status = "candidate"
            reason = "Contains hair fall or hair growth topic keywords"

        else:
            status = "likely_irrelevant"
            reason = "No target hair fall or hair growth keywords found"

        audited.append({
            "source_id": record["source_id"],
            "title": title,
            "url": record["url"],
            "created_at": record.get("created_at"),
            "status": status,
            "reason": reason
        })

    fields = [
        "source_id",
        "title",
        "url",
        "created_at",
        "status",
        "reason"
    ]

    with OUTPUT_FILE.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=fields)
        writer.writeheader()
        writer.writerows(audited)

    from collections import Counter

    counts = Counter(item["status"] for item in audited)

    print("Audit completed.")
    print("Total records:", len(audited))
    print("Candidates:", counts["candidate"])
    print("Manual review:", counts["manual_review"])
    print("Likely irrelevant:", counts["likely_irrelevant"])
    print("Saved to:", OUTPUT_FILE)


if __name__ == "__main__":
    audit_discussions()

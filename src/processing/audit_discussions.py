
import csv
from pathlib import Path

from src.database.db import get_all_discussions

BASE_DIR = Path(__file__).resolve().parents[2]
OUTPUT_FILE = BASE_DIR / "output" / "discussion_review.csv"

RELEVANCE_TERMS = [
    "hair fall", "hairfall", "hair loss", "hair growth",
    "hair regrowth", "hair shedding", "hair thinning",
    "hair density", "hair care", "haircare", "hair routine",
    "hair breakage", "balding", "bald", "receding hairline",
]

REVIEW_TERMS = [
    "psoriasis", "arata", "hair loss & treatments",
]


def classify_discussion(record):
    title = record.get("title") or ""
    content = record.get("text") or ""
    combined = f"{title} {content}".lower()

    if any(term in combined for term in REVIEW_TERMS):
        return "manual_review", "Potentially off-topic or broad result"

    if any(term in combined for term in RELEVANCE_TERMS):
        return "candidate", "Contains target topic keywords"

    return "likely_irrelevant", "No target topic keywords found"


def audit_discussions():
    records = get_all_discussions()

    existing_reviews = {}

    if OUTPUT_FILE.exists():
        with OUTPUT_FILE.open(encoding="utf-8") as file:
            for row in csv.DictReader(file):
                existing_reviews[row["source_id"]] = row

    audited = []
    new_count = 0

    for record in records:
        source_id = record["source_id"]

        if source_id in existing_reviews:
            # Preserve previous human review decisions.
            audited.append(existing_reviews[source_id])
            continue

        status, reason = classify_discussion(record)
        new_count += 1

        audited.append({
            "source_id": source_id,
            "title": record.get("title") or "",
            "url": record["url"],
            "created_at": record.get("created_at") or "",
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

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

    with OUTPUT_FILE.open(
        "w", newline="", encoding="utf-8"
    ) as file:
        writer = csv.DictWriter(file, fieldnames=fields)
        writer.writeheader()
        writer.writerows(audited)

    print("Incremental audit completed.")
    print("Total records:", len(audited))
    print("New records classified:", new_count)
    print("Existing review decisions preserved:", len(audited) - new_count)
    print("Saved to:", OUTPUT_FILE)


if __name__ == "__main__":
    audit_discussions()

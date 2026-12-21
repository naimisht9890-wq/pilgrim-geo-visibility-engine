
import csv
from pathlib import Path

from src.database.db import get_all_discussions
from src.processing.group_questions import group_questions

BASE_DIR = Path(__file__).resolve().parents[2]

REVIEW_FILE = BASE_DIR / "output" / "discussion_review.csv"
OUTPUT_FILE = BASE_DIR / "output" / "questions.csv"


def export_questions():
    # Load human-reviewed candidate IDs
    with REVIEW_FILE.open(encoding="utf-8") as file:
        review_rows = list(csv.DictReader(file))

    approved_ids = {
        row["source_id"]
        for row in review_rows
        if row["status"] == "candidate"
    }

    # Load original database records
    discussions = get_all_discussions()

    # Keep only reviewed candidates
    approved_discussions = [
        item for item in discussions
        if item["source_id"] in approved_ids
    ]

    # Group similar questions
    groups = group_questions(approved_discussions)

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

    fields = [
        "group_id",
        "question",
        "mentions",
        "latest_date",
        "example_urls"
    ]

    with OUTPUT_FILE.open(
        "w", newline="", encoding="utf-8"
    ) as file:
        writer = csv.DictWriter(file, fieldnames=fields)
        writer.writeheader()
        writer.writerows(groups[:30])

    print("Question export completed.")
    print("Reviewed candidates:", len(approved_discussions))
    print("Question groups generated:", len(groups))
    print("Groups exported:", min(len(groups), 30))
    print("Saved to:", OUTPUT_FILE)
    return groups[:30]


if __name__ == "__main__":
    export_questions()

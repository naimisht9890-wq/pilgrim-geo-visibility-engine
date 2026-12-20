
import csv
from pathlib import Path

from src.database.db import get_all_discussions
from src.processing.group_questions import group_questions


BASE_DIR = Path(__file__).resolve().parents[2]
OUTPUT_FILE = BASE_DIR / "output" / "questions.csv"


def export_questions():
    discussions = get_all_discussions()

    groups = group_questions(discussions)

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

    fieldnames = [
        "group_id",
        "question",
        "mentions",
        "latest_date",
        "example_urls"
    ]

    with OUTPUT_FILE.open(
        "w",
        newline="",
        encoding="utf-8"
    ) as file:

        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(groups[:30])

    print(f"Exported {min(len(groups), 30)} question groups.")
    print(f"File saved at: {OUTPUT_FILE}")


if __name__ == "__main__":
    export_questions()


import csv
import re
from datetime import date
from pathlib import Path

from src.ai.gemini_client import ask_gemini, MODEL_NAME

BASE_DIR = Path(__file__).resolve().parents[2]
OUTPUT_FILE = BASE_DIR / "output" / "share_of_voice.csv"

BRANDS = [
    "Pilgrim",
    "Minimalist",
    "Mamaearth",
    "The Derma Co",
    "Plum",
    "WOW Skin Science"
]

QUESTIONS = [
    "What should someone in India consider when choosing a shampoo for hair fall?",
    "What ingredients should people look for in a hair growth serum?",
    "How can someone build a simple hair care routine for thinning hair?",
    "What should consumers compare before buying hair growth products?",
    "What are some popular hair care brands available in India?"
]

FIELDS = [
    "run_date",
    "model",
    "brand",
    "answers_mentioning",
    "total_questions"
]


def mentions_brand(answer, brand):
    pattern = r"\b" + re.escape(brand) + r"\b"
    return bool(re.search(pattern, answer, re.IGNORECASE))


def run_share_of_voice():
    results = []

    for index, question in enumerate(QUESTIONS, start=1):
        print(f"\nQuestion {index}/{len(QUESTIONS)}")
        print(question)

        try:
            answer = ask_gemini(question)
            if not answer:
                continue

            results.append(answer)
            print("Answer received.")

        except Exception as error:
            print("Question failed:", error)

    if not results:
        raise RuntimeError("No Gemini answers were collected.")

    rows = []

    for brand in BRANDS:
        count = sum(
            mentions_brand(answer, brand)
            for answer in results
        )

        rows.append({
            "run_date": date.today().isoformat(),
            "model": MODEL_NAME,
            "brand": brand,
            "answers_mentioning": count,
            "total_questions": len(results)
        })

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

    file_exists = OUTPUT_FILE.exists()

    with OUTPUT_FILE.open(
        "a", newline="", encoding="utf-8"
    ) as file:
        writer = csv.DictWriter(file, fieldnames=FIELDS)

        if not file_exists:
            writer.writeheader()

        writer.writerows(rows)

    print("\nShare of Voice results saved.")
    print("Successful answers:", len(results))
    print("Saved to:", OUTPUT_FILE)

    for row in rows:
        print(
            row["brand"],
            row["answers_mentioning"],
            "/",
            row["total_questions"]
        )


if __name__ == "__main__":
    run_share_of_voice()

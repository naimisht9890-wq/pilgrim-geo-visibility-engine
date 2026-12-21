
import csv
import re
from datetime import date
from pathlib import Path

from src.ai.gemini_client import ask_gemini, MODEL_NAME

BASE_DIR = Path(__file__).resolve().parents[1].parent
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

    question_list = "\n".join(
        f"{index}. {question}"
        for index, question in enumerate(QUESTIONS, start=1)
    )

    prompt = f"""
Answer each of the following five questions independently.

Questions:
{question_list}

Instructions:
- Give a concise, natural answer to each question.
- Mention relevant Indian hair care brands when appropriate.
- Do not force brand mentions.
- Do not invent product claims.
- Clearly label each answer as ANSWER 1, ANSWER 2, etc.
"""

    print("Sending five questions in one Gemini request...")

    answer = ask_gemini(prompt)

    if not answer:
        raise RuntimeError("Gemini returned an empty response.")

    answer_sections = re.split(
        r"ANSWER\s*[1-5]\s*[:.)-]?",
        answer,
        flags=re.IGNORECASE
    )

    answer_sections = [
        section.strip()
        for section in answer_sections
        if section.strip()
    ]

    if len(answer_sections) != 5:
        raise RuntimeError(
            f"Expected 5 answer sections, received {len(answer_sections)}. "
            "No SOV data was saved."
        )

    rows = []

    for brand in BRANDS:
        count = sum(
            mentions_brand(section, brand)
            for section in answer_sections
        )

        rows.append({
            "run_date": date.today().isoformat(),
            "model": MODEL_NAME,
            "brand": brand,
            "answers_mentioning": count,
            "total_questions": len(answer_sections)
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

    for row in rows:
        print(
            row["brand"],
            row["answers_mentioning"],
            "/",
            row["total_questions"]
        )

    print("Saved to:", OUTPUT_FILE)


if __name__ == "__main__":
    run_share_of_voice()

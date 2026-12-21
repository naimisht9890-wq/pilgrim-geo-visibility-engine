import re
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parents[2]
OUTPUT_DIR = BASE_DIR / "output" / "content"


def _slug(text):
    slug = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return slug[:55] or "hair-care-topic"


def _source_links(group):
    urls = [
        url.strip()
        for url in (group.get("example_urls") or "").split(";")
        if url.strip()
    ]
    if not urls:
        return "- No source URLs were available for this group."
    return "\n".join(f"- [{url}]({url})" for url in urls)


def _draft_for(group, index):
    question = group["question"]
    lower = question.lower()

    if "move" in lower or "relocat" in lower or "moved" in lower:
        title = "Why Does Hair Fall Increase After Moving to a New Place?"
        sections = """## What readers are asking

People may notice more shedding after relocating to another city or country. Changes in environment, water, climate, routines and stress can overlap, so a single cause should not be assumed.

## Practical factors to consider

- **Water and washing:** Product buildup or a change in water feel can affect scalp comfort.
- **Climate:** Humidity and temperature changes can alter hair and scalp care needs.
- **Daily routines:** Sleep, nutrition and stress patterns may change during a move.
- **Hair care habits:** A new routine or more frequent washing may need adjustment.

## A safe first step

Use a gentle routine, avoid adding several new products at once, and track when shedding began and whether it improves over several weeks. Persistent, sudden or patchy loss should be discussed with a qualified dermatologist.

## Final takeaway

Relocation can coincide with multiple hair-shedding triggers. Observe the pattern, adjust basic care and seek professional advice when changes are persistent or concerning."""
    elif "growth" in lower or "serum" in lower or "product" in lower:
        title = "How to Compare Hair Growth Products"
        sections = """## What readers are asking

Consumers often want to know which hair growth products are useful and how to compare serum, shampoo and supplement claims.

## How to compare options

- **Define the goal:** Separate scalp-care, cleansing and cosmetic benefits from medical hair-loss treatment.
- **Read the full ingredient list:** Check concentrations, known irritants and directions for use.
- **Check evidence:** Prefer clear evidence for the specific outcome, rather than testimonials or guaranteed results.
- **Review suitability:** Consider scalp sensitivity, allergies and existing medical or prescription treatments.
- **Introduce products gradually:** Add one product at a time so reactions can be identified.

## Important caution

Cosmetic products cannot guarantee regrowth and are not substitutes for diagnosis. Sudden, severe or patchy hair loss may require medical evaluation.

## Final takeaway

Choose products by intended use, ingredient fit and credible evidence, not by popularity or promises of instant results."""
    else:
        title = "Understanding Hair Fall: Causes and Next Steps"
        sections = """## What readers are asking

People experiencing increased shedding want to understand why it is happening and what a sensible next step looks like.

## Factors that may contribute

- Temporary shedding linked to illness, stress or major life changes
- Genetics and pattern hair loss
- Nutritional gaps
- Hormonal or medical conditions
- Scalp irritation or harsh hair-care practices

## A practical approach

Keep a simple timeline of changes, review recent illness or medication changes, avoid repeated harsh treatments, and maintain a balanced diet. Persistent, sudden, patchy or painful hair loss should be evaluated by a qualified dermatologist.

## Important caution

No single product fits every form of hair loss. Be cautious with claims that promise guaranteed cures or regrowth."""

    sources = _source_links(group)
    return f"""# {title}

{sections}

## Source discussions

This draft is informed by recurring public discussions in the audience-signal dataset:

{sources}

> Editorial note: Review claims and product details before publication. This draft is informational and is not a substitute for medical advice.
"""


def generate_content_drafts(groups):
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    selected = (groups or [])[:3]
    if not selected:
        print("Content generation skipped: no reviewed question groups.")
        return

    for existing_draft in OUTPUT_DIR.glob("*.md"):
        existing_draft.unlink()

    for index, group in enumerate(selected, start=1):
        filename = f"{index:02d}-{_slug(group['question'])}.md"
        (OUTPUT_DIR / filename).write_text(
            _draft_for(group, index),
            encoding="utf-8",
        )

    print("Generated content drafts:", len(selected))
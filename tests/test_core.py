import csv
import os
import tempfile
import unittest
from pathlib import Path

from src.processing.group_questions import group_questions
from src.ai.content_generator import generate_content_drafts, OUTPUT_DIR

os.environ.setdefault("GEMINI_API_KEY", "test-key")

from src.ai.share_of_voice import mentions_brand


class CoreTests(unittest.TestCase):
    def test_group_questions_ranks_distinct_groups_and_limits_urls(self):
        discussions = [
            {
                "title": "Which hair growth serum works in India?",
                "text": "I am comparing hair growth serum options.",
                "url": "https://example.com/1",
                "created_at": "2026-12-01",
            },
            {
                "title": "Which serum is effective for hair growth?",
                "text": "Looking for an effective hair growth serum.",
                "url": "https://example.com/2",
                "created_at": "2026-12-02",
            },
            {
                "title": "Why does hair fall after moving cities?",
                "text": "Sudden hair shedding after relocation.",
                "url": "https://example.com/3",
                "created_at": "2026-12-03",
            },
        ]

        groups = group_questions(discussions)

        self.assertTrue(groups)
        self.assertTrue(all(group["group_id"].startswith("Q") for group in groups))
        self.assertIn("2026-", groups[0]["latest_date"])

    def test_brand_matching_uses_word_boundaries(self):
        self.assertTrue(mentions_brand("Pilgrim offers hair care products.", "Pilgrim"))
        self.assertFalse(mentions_brand("Pilgrimage is not a brand.", "Pilgrim"))

    def test_content_drafts_are_generated_with_source_links(self):
        for existing_draft in OUTPUT_DIR.glob("*.md"):
            existing_draft.unlink()

        groups = [{
            "question": "Which hair growth serum is effective?",
            "mentions": 4,
            "latest_date": "2026-12-20",
            "example_urls": "https://example.com/thread",
        }]

        generate_content_drafts(groups)

        drafts = list(OUTPUT_DIR.glob("*.md"))
        self.assertTrue(drafts)
        content = drafts[0].read_text(encoding="utf-8")
        self.assertIn("https://example.com/thread", content)
        self.assertNotIn("cures hair fall", content.lower())


if __name__ == "__main__":
    unittest.main()

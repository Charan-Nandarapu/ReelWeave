import tempfile
import unittest
from pathlib import Path

from src.queue.csv_queue import load_pending_items, validate_content_id


class QueueTests(unittest.TestCase):
    def test_content_ids_are_generic_not_numbering_scheme_specific(self):
        self.assertEqual(validate_content_id("sample-ai-explainer-001"), "sample-ai-explainer-001")
        self.assertEqual(validate_content_id("my_story_v2"), "my_story_v2")

    def test_rejects_invalid_id(self):
        with self.assertRaises(ValueError):
            validate_content_id("../secret")

    def test_loads_pending_item_from_csv(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "queue.csv"
            path.write_text(
                "content_id,topic,verified_facts,status\n"
                "story-01,Sample topic,First reviewed fact;Second reviewed fact,PENDING\n",
                encoding="utf-8",
            )
            items = load_pending_items(path)
            self.assertEqual(items[0]["content_id"], "story-01")
            self.assertEqual(len(items[0]["facts"]), 2)


if __name__ == "__main__":
    unittest.main()

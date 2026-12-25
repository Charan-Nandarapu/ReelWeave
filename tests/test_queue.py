import tempfile,unittest
from pathlib import Path
from src.queue.csv_queue import load_pending_items,validate_content_id
class QueueTests(unittest.TestCase):
    def test_ids_are_not_format_locked(self):
        self.assertEqual(validate_content_id("sample-ai-001"),"sample-ai-001"); self.assertEqual(validate_content_id("story_v2"),"story_v2")
    def test_rejects_path_traversal(self):
        with self.assertRaises(ValueError): validate_content_id("../private")
    def test_loads_csv(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"queue.csv"; p.write_text("content_id,topic,verified_facts,status\nstory-01,Sample,First fact;Second fact,PENDING\n",encoding="utf-8")
            item=load_pending_items(p)[0]; self.assertEqual(item["content_id"],"story-01"); self.assertEqual(len(item["facts"]),2)
if __name__=="__main__": unittest.main()

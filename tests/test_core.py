import unittest
from src.video.storyboard import normalize_storyboard, allocate_scene_durations
from src.queue.csv_queue import validate_content_id

class ReelWeaveCoreTests(unittest.TestCase):
    def test_content_ids_are_user_defined(self):
        self.assertEqual(validate_content_id("sample-ai-001"), "sample-ai-001")
        self.assertEqual(validate_content_id("story_v2"), "story_v2")

    def test_invalid_content_id_rejected(self):
        with self.assertRaises(ValueError):
            validate_content_id("../private")

    def test_storyboard_preserves_ordered_exact_excerpt(self):
        narration = "First scene describes the launch. Second scene explains the impact."
        scenes = normalize_storyboard(narration, [
            {"narration": "First scene describes the launch.", "visual_query": "rocket launch"},
            {"narration": "Second scene explains the impact.", "visual_query": "technology users"}
        ])
        self.assertEqual(" ".join(scene["narration"] for scene in scenes), narration)

    def test_storyboard_falls_back_for_invalid_excerpts(self):
        scenes = normalize_storyboard("One sentence. Another sentence.", [
            {"narration": "not found in voiceover", "visual_query": "unrelated"}
        ])
        self.assertEqual(len(scenes), 2)

    def test_scene_timing_sums_to_duration(self):
        scenes = [{"narration": "one two"}, {"narration": "one two three four"}]
        durations = allocate_scene_durations(scenes, 30)
        self.assertAlmostEqual(sum(durations), 30)
        self.assertGreater(durations[1], durations[0])

if __name__ == "__main__":
    unittest.main()

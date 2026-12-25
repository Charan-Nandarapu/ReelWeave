import unittest
from src.video.storyboard import allocate_scene_durations, normalize_storyboard


class StoryboardTests(unittest.TestCase):
    def test_exact_ordered_scenes_are_preserved(self):
        text = "First sentence explains the launch. Second sentence describes impact."
        scenes = normalize_storyboard(text, [
            {"narration": "First sentence explains the launch.", "visual_query": "rocket launch"},
            {"narration": "Second sentence describes impact.", "visual_query": "people using technology"},
        ])
        self.assertEqual(len(scenes), 2)
        self.assertEqual(" ".join(item["narration"] for item in scenes), text)

    def test_invalid_scenes_fall_back_to_narration_chunks(self):
        scenes = normalize_storyboard("One sentence. Another sentence.", [
            {"narration": "not in script", "visual_query": "unrelated"},
        ])
        self.assertEqual(len(scenes), 2)

    def test_scene_durations_sum_to_total(self):
        scenes = [{"narration": "one two"}, {"narration": "one two three four"}]
        durations = allocate_scene_durations(scenes, 30)
        self.assertAlmostEqual(sum(durations), 30)
        self.assertGreater(durations[1], durations[0])


if __name__ == "__main__":
    unittest.main()

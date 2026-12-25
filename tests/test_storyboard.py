import unittest
from src.video.storyboard import allocate_scene_durations,normalize_storyboard
class StoryboardTests(unittest.TestCase):
    def test_ordered_exact_scenes(self):
        text="First sentence explains the launch. Second sentence describes impact."
        scenes=normalize_storyboard(text,[{"narration":"First sentence explains the launch.","visual_query":"launch"},{"narration":"Second sentence describes impact.","visual_query":"people"}])
        self.assertEqual(" ".join(s["narration"] for s in scenes),text)
    def test_invalid_scenes_fall_back(self):
        self.assertEqual(len(normalize_storyboard("One sentence. Another sentence.",[{"narration":"not present","visual_query":"unrelated"}])),2)
    def test_durations_sum_to_total(self):
        values=allocate_scene_durations([{"narration":"one two"},{"narration":"one two three four"}],30)
        self.assertAlmostEqual(sum(values),30); self.assertGreater(values[1],values[0])
if __name__=="__main__": unittest.main()

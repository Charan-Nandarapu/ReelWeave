import re
import unittest

from src.audio.voice_selection import APPROVED_VOICES, choose_voice
from src.sheets.google_sheets import _is_retryable_error
from src.trends.discover_topics import TextExtractor, sentence_candidates
from src.video.pixabay_media import normalize_search_query
from src.video.storyboard import allocate_scene_durations, normalize_storyboard


class CorePipelineTests(unittest.TestCase):
    def test_voice_selection_uses_only_approved_voices(self):
        class FirstVoice:
            @staticmethod
            def choice(voices):
                return voices[0]

        class LastVoice:
            @staticmethod
            def choice(voices):
                return voices[-1]

        self.assertEqual(APPROVED_VOICES, ("af_bella", "af_heart", "am_michael"))
        self.assertEqual(choose_voice(FirstVoice), "af_bella")
        self.assertEqual(choose_voice(LastVoice), "am_michael")
        self.assertNotIn("af_nicole", APPROVED_VOICES)

    def test_pixabay_query_is_limited_to_100_characters(self):
        query = normalize_search_query("AI technology " * 20)
        self.assertTrue(query)
        self.assertLessEqual(len(query), 100)

    def test_pixabay_query_truncates_a_single_long_token(self):
        query = normalize_search_query("x" * 160)
        self.assertEqual(len(query), 100)
        self.assertTrue(query)

    def test_pixabay_query_rejects_empty_input(self):
        with self.assertRaises(ValueError):
            normalize_search_query(" !!! ")

    def test_storyboard_accepts_ordered_exact_narration_segments(self):
        voiceover = 'First sentence explains the launch. Second sentence describes the impact.'
        scenes = normalize_storyboard(voiceover, [
            {'narration': 'First sentence explains the launch.', 'visual_query': 'rocket launch video'},
            {'narration': 'Second sentence describes the impact.', 'visual_query': 'technology users video'},
        ])
        self.assertEqual(len(scenes), 2)
        self.assertEqual(' '.join(s['narration'] for s in scenes), voiceover)

    def test_storyboard_falls_back_when_model_segments_are_invalid(self):
        scenes = normalize_storyboard('One sentence. Another sentence.', [{'narration': 'not in script', 'visual_query': 'random'}])
        self.assertEqual(len(scenes), 2)
        self.assertTrue(all(scene['visual_query'] for scene in scenes))

    def test_scene_durations_follow_narration_length_and_sum_to_total(self):
        scenes = [{'narration': 'one two'}, {'narration': 'one two three four'}]
        durations = allocate_scene_durations(scenes, 30)
        self.assertAlmostEqual(sum(durations), 30)
        self.assertGreater(durations[1], durations[0])

    def test_article_extractor_skips_page_chrome_but_keeps_article(self):
        html = """
        <html><body>
          <header><p>Navigation text should never appear in facts.</p></header>
          <div class="newsletter"><p>Subscribe to our newsletter now.</p></div>
          <article>
            <p>Researchers announced a new AI system that can analyze complex scientific data more efficiently.</p>
            <p>The team evaluated the system across several independent research tasks and published its findings.</p>
          </article>
          <footer><p>Footer boilerplate should not be included.</p></footer>
        </body></html>
        """
        parser = TextExtractor()
        parser.feed(html)
        extracted = " ".join(parser.paragraphs)
        self.assertIn("Researchers announced", extracted)
        self.assertIn("published its findings", extracted)
        self.assertNotIn("Navigation text", extracted)
        self.assertNotIn("Subscribe to our newsletter", extracted)
        self.assertNotIn("Footer boilerplate", extracted)

    def test_sentence_candidates_filters_newsletter_boilerplate(self):
        text = (
            "A new AI model improved performance on multiple benchmark tasks. "
            "Posts from this topic will be added to your daily email digest. "
            "Researchers released a technical report describing the evaluation."
        )
        facts = sentence_candidates(text)
        self.assertEqual(len(facts), 2)
        self.assertFalse(any("daily email digest" in fact for fact in facts))

    def test_only_transient_provider_errors_are_retryable(self):
        self.assertTrue(_is_retryable_error("Media download failed: HTTP 429"))
        self.assertTrue(_is_retryable_error("Read timed out"))
        self.assertFalse(_is_retryable_error("Invalid Content ID"))
        self.assertFalse(_is_retryable_error("No verified facts supplied."))

    def test_http_server_error_wording_is_retryable(self):
        self.assertTrue(_is_retryable_error(
            "500 Server Error: Internal Server Error for url: http://localhost:11434/api/chat"
        ))
        self.assertTrue(_is_retryable_error(
            "502 Server Error: Bad Gateway"
        ))

    def test_known_fixed_dependency_and_query_errors_are_retryable(self):
        self.assertTrue(_is_retryable_error("module 'torch.jit' has no attribute 'script'"))
        self.assertTrue(_is_retryable_error("Search query must contain 1-100 characters."))

    def test_ffmpeg_render_failures_are_retryable(self):
        self.assertTrue(_is_retryable_error(
            "Command ['ffmpeg', '-f', 'concat'] returned non-zero exit status 254"
        ))
        self.assertTrue(_is_retryable_error(
            "Error opening input file data/temp/scene_concat.txt"
        ))

    def test_queue_fact_split_uses_newlines_not_letter_n(self):
        raw = "First verified fact\nSecond verified fact;Third verified fact"
        facts = [part.strip() for part in re.split(r"[\n;]+", raw) if part.strip()]
        self.assertEqual(facts, [
            "First verified fact", "Second verified fact", "Third verified fact"
        ])


if __name__ == "__main__":
    unittest.main()

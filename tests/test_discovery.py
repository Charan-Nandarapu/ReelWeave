import unittest
from src.discovery.rss_discovery import _date


class DiscoveryTests(unittest.TestCase):
    def test_invalid_date_is_rejected(self):
        self.assertIsNone(_date("not a date"))

    def test_iso_date_is_parsed(self):
        value = _date("2026-01-01T12:00:00Z")
        self.assertTrue(value.isoformat().startswith("2026-01-01T12:00:00"))


if __name__ == "__main__":
    unittest.main()

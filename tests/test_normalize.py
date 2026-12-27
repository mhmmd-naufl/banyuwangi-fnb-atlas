import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from datafnb.normalize import make_poi_id, make_review_id, normalize_name  # noqa: E402


class TestNormalizeName(unittest.TestCase):
    def test_lowercase_and_punctuation(self):
        self.assertEqual(normalize_name("Kopi Kita - Banyuwangi"), "kopi kita banyuwangi")

    def test_accent_and_ampersand(self):
        self.assertEqual(normalize_name("Café & Resto"), "cafe dan resto")

    def test_none_and_extra_spaces(self):
        self.assertEqual(normalize_name(None), "")
        self.assertEqual(normalize_name("  Kedai   Kopi  "), "kedai kopi")


class TestIds(unittest.TestCase):
    def test_poi_id_stable_and_prefixed(self):
        a = make_poi_id("Kopi Kita", -8.2192, 114.3692)
        b = make_poi_id("  kopi   kita ", -8.2192, 114.3692)
        self.assertTrue(a.startswith("bwi-"))
        self.assertEqual(len(a), 14)
        self.assertEqual(a, b)

    def test_poi_id_differs_by_location(self):
        a = make_poi_id("Kopi Kita", -8.2192, 114.3692)
        b = make_poi_id("Kopi Kita", -8.2292, 114.3692)
        self.assertNotEqual(a, b)

    def test_review_id_stable(self):
        a = make_review_id("bwi-abc", "2026-12-01", "Kopinya enak!", 5)
        b = make_review_id("bwi-abc", "2026-12-01", "kopinya enak", 5)
        self.assertTrue(a.startswith("rev-"))
        self.assertEqual(a, b)
        c = make_review_id("bwi-abc", "2026-12-02", "Kopinya enak!", 5)
        self.assertNotEqual(a, c)


if __name__ == "__main__":
    unittest.main()

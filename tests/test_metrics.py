import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from datafnb.metrics import (  # noqa: E402
    median,
    price_segment,
    review_velocity_per_30d,
)


class TestMedian(unittest.TestCase):
    def test_abaikan_none(self):
        self.assertEqual(median([1, 2, 3, None]), 2.0)

    def test_kosong(self):
        self.assertIsNone(median([]))
        self.assertIsNone(median([None, None]))

    def test_genap(self):
        self.assertEqual(median([10, 20]), 15.0)


class TestReviewVelocity(unittest.TestCase):
    def test_30_hari(self):
        self.assertEqual(
            review_velocity_per_30d(100, "2026-12-01", 130, "2026-12-31"), 30.0
        )

    def test_rentang_14_hari(self):
        # +7 ulasan dalam 14 hari -> 15 per 30 hari
        self.assertEqual(
            review_velocity_per_30d(50, "2026-12-01", 57, "2026-12-15"), 15.0
        )

    def test_data_tidak_cukup(self):
        self.assertIsNone(review_velocity_per_30d(None, "2026-12-01", 10, "2026-12-31"))
        self.assertIsNone(review_velocity_per_30d(10, "2026-12-31", 12, "2026-12-31"))
        self.assertIsNone(review_velocity_per_30d(10, "2026-12-31", 12, "2026-12-01"))


class TestPriceSegment(unittest.TestCase):
    def test_batas(self):
        self.assertEqual(price_segment(15000), "ekonomis")
        self.assertEqual(price_segment(15001), "menengah")
        self.assertEqual(price_segment(30000), "menengah")
        self.assertEqual(price_segment(30001), "premium")
        self.assertIsNone(price_segment(None))


if __name__ == "__main__":
    unittest.main()

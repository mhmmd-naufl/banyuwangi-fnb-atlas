import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from datafnb.config import (  # noqa: E402
    bbox,
    kategori_fokus,
    load_area,
    load_kategori,
)


class TestConfig(unittest.TestCase):
    def test_bbox_valid(self):
        south, west, north, east = bbox()
        self.assertLess(south, north)
        self.assertLess(west, east)
        # Banyuwangi Kota ada di sekitar -8.2, 114.37
        self.assertTrue(south < -8.22 < north)
        self.assertTrue(west < 114.37 < east)

    def test_lima_kecamatan_dan_tier(self):
        area = load_area()
        nama = [k["nama"] for k in area["kecamatan"]]
        self.assertEqual(
            nama, ["Banyuwangi", "Giri", "Glagah", "Kalipuro", "Kabat"]
        )
        tiers = {k["tier"] for k in area["kecamatan"]}
        self.assertEqual(tiers, {"inti", "penyangga"})

    def test_kecamatan_banyuwangi_18_kelurahan(self):
        area = load_area()
        inti = next(k for k in area["kecamatan"] if k["tier"] == "inti")
        self.assertEqual(len(inti["fokus"]), 18)

    def test_kategori_fokus_ada_di_config(self):
        kategori = load_kategori()
        semua = set(kategori["kategori"])
        fokus = kategori_fokus()
        self.assertEqual(fokus, ["coffee_shop", "cafe"])
        for nama in fokus:
            self.assertIn(nama, semua)
            self.assertTrue(kategori["kategori"][nama]["sinyal"])


if __name__ == "__main__":
    unittest.main()

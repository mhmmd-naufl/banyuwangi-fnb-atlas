import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from datafnb.collect.gmaps_details import parse_detail_snapshot  # noqa: E402


class TestParseDetailSnapshot(unittest.TestCase):
    def test_detail_bisnis_terstruktur(self):
        parsed = parse_detail_snapshot(
            {
                "title": "Kedai Contoh - Google Maps",
                "labels": [
                    "Alamat: Jl. Contoh No. 1, Banyuwangi",
                    "Minggu,06.30 hingga 22.00, Salin jam buka",
                    "Senin,06.30 hingga 22.00, Salin jam buka",
                    "Situs Web: contoh.id",
                    "Menu",
                    "Menu of coffee and snacks",
                    "Harga untuk Kedai Contoh: Rp 20.000-40.000",
                    "Makan di tempat",
                    "wifi, disebutkan dalam 3 ulasan",
                    "Selasa,29 Desember hingga Rabu, 30 Desember, Salin jam buka",
                    "Jumat,14.00 hingga 23.00,Jam buka dapat berbeda, Salin jam buka",
                ],
                "links": [
                    {"label": "Situs Web: contoh.id", "href": "https://contoh.id"},
                    {"label": "Menu: contoh.id", "href": "https://contoh.id/menu"},
                ],
                "services": ["Bawa pulang"],
            }
        )
        self.assertEqual(parsed["alamat_detail"], "Jl. Contoh No. 1, Banyuwangi")
        self.assertEqual(parsed["opening_hours"]["sunday"], "06.30 hingga 22.00")
        self.assertEqual(parsed["opening_hours"]["monday"], "06.30 hingga 22.00")
        self.assertNotIn("tuesday", parsed["opening_hours"])
        self.assertEqual(parsed["opening_hours"]["friday"], "14.00 hingga 23.00")
        self.assertEqual(parsed["price_labels"], ["Harga untuk Kedai Contoh: Rp 20.000-40.000"])
        self.assertFalse(any("ulasan" in x.lower() for x in parsed["business_attributes"]))
        self.assertIn("Makan di tempat", parsed["service_options"])
        self.assertIn("Bawa pulang", parsed["service_options"])
        self.assertIn("Menu of coffee and snacks", parsed["menu_labels"])
        self.assertNotIn("Menu", parsed["menu_labels"])
        self.assertEqual(parsed["menu_links"][0]["url"], "https://contoh.id/menu")
        self.assertEqual(len(parsed["business_links"]), 2)

    def test_reviewer_dan_nomor_telepon_tidak_dimasukkan(self):
        parsed = parse_detail_snapshot(
            {
                "labels": [
                    "Foto pengulas yang menulis ulasan contoh",
                    "Telepon: 08xxxxxxxxxx",
                    "Nama pengulas: Pengguna Contoh",
                    "Alamat: Jl. Contoh 2",
                ],
                "links": [
                    {"label": "Foto pengulas", "href": "https://www.google.com/maps/contrib/123"},
                    {"label": "Telepon: 08xxxxxxxxxx", "href": "tel:+628123456789"},
                ],
            }
        )
        self.assertEqual(parsed["alamat_detail"], "Jl. Contoh 2")
        self.assertEqual(parsed["business_links"], [])
        self.assertEqual(parsed["business_attributes"], [])
        self.assertEqual(parsed["service_options"], [])

    def test_bendera_captcha(self):
        parsed = parse_detail_snapshot({"captcha": True, "unavailable": False})
        self.assertTrue(parsed["captcha"])
        self.assertFalse(parsed["unavailable"])

    def test_unavailable_page(self):
        parsed = parse_detail_snapshot({"unavailable": True})
        self.assertTrue(parsed["unavailable"])
        self.assertIsNone(parsed["alamat_detail"])


if __name__ == "__main__":
    unittest.main()

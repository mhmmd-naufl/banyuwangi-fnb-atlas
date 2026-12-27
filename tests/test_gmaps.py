import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from datafnb.collect import gmaps  # noqa: E402

SAMPLE_HREF = (
    "https://www.google.com/maps/place/Albirru+Coffee+and+Eatery/data="
    "!4m7!3m6!1s0x2dd1450a93378bb7:0xe407efcb4c85fd3b!8m2!3d-8.2129285!4d114.3480762"
    "!16s%2Fg%2F11mk70_2bs?authuser=0&hl=id"
)


class TestParsingAngka(unittest.TestCase):
    def test_rating(self):
        self.assertEqual(gmaps.parse_rating("4,6 bintang"), 4.6)
        self.assertEqual(gmaps.parse_rating("4.5"), 4.5)
        self.assertIsNone(gmaps.parse_rating("bukan angka"))
        self.assertIsNone(gmaps.parse_rating(None))

    def test_review_count(self):
        self.assertEqual(gmaps.parse_review_count("(643)"), 643)
        self.assertEqual(gmaps.parse_review_count("1.234"), 1234)
        self.assertEqual(gmaps.parse_review_count("1,2 rb"), 1200)
        self.assertEqual(gmaps.parse_review_count("2,3 jt"), 2_300_000)
        self.assertEqual(gmaps.parse_review_count("(58)"), 58)
        self.assertIsNone(gmaps.parse_review_count(""))

    def test_rating_aria(self):
        self.assertEqual(gmaps.parse_rating_aria("4,6 bintang 643 Ulasan"), (4.6, 643))
        self.assertEqual(gmaps.parse_rating_aria("5,0 bintang 1,2 rb Ulasan"), (5.0, 1200))
        self.assertEqual(gmaps.parse_rating_aria("5,0 bintang"), (5.0, None))
        self.assertEqual(gmaps.parse_rating_aria("4.6 stars 1,234 reviews"), (4.6, 1234))
        self.assertEqual(gmaps.parse_rating_aria(None), (None, None))


class TestHref(unittest.TestCase):
    def test_parse_href(self):
        key, lat, lon, url = gmaps.parse_place_href(SAMPLE_HREF)
        self.assertEqual(key, "0x2dd1450a93378bb7:0xe407efcb4c85fd3b")
        self.assertAlmostEqual(lat, -8.2129285)
        self.assertAlmostEqual(lon, 114.3480762)
        self.assertTrue(url.endswith("/data=!4m7!3m6!1s0x2dd1450a93378bb7:0xe407efcb4c85fd3b!8m2!3d-8.2129285!4d114.3480762!16s%2Fg%2F11mk70_2bs"))
        self.assertNotIn("?", url)

    def test_href_tanpa_key(self):
        key, lat, lon, _ = gmaps.parse_place_href("https://www.google.com/maps/place/Tempat/data=!4m2")
        self.assertTrue(key.startswith("url-"))
        self.assertIsNone(lat)
        self.assertIsNone(lon)
        self.assertEqual(gmaps.parse_place_href(None), (None, None, None, None))


class TestParseCardText(unittest.TestCase):
    def test_kartu_lengkap(self):
        raw = (
            "Jalur Langit Coffee\n"
            "Jalur Langit Coffee\n"
            "5,0(58)\n"
            "Kedai Kopi · Jl. Jaksa Agung Suprapto Gg. An Nur\n"
            "Buka · Tutup pukul 00.00\n"
        )
        parsed = gmaps.parse_card_text(raw, "Jalur Langit Coffee")
        self.assertEqual(parsed["kategori"], "Kedai Kopi")
        self.assertEqual(parsed["alamat"], "Jl. Jaksa Agung Suprapto Gg. An Nur")
        self.assertEqual(parsed["rating"], 5.0)
        self.assertEqual(parsed["review_count"], 58)
        self.assertEqual(parsed["status"], "Buka · Tutup pukul 00.00")

    def test_ikon_dan_segmen_kosong(self):
        raw = (
            "RIHAT Toko Kopi\n"
            "RIHAT Toko Kopi\n"
            "4,4(383)\n"
            "Kedai Kopi · \uf54a · Q9PG+M7V, Jl. Dr. Sutomo\n"
            "Buka · Tutup pukul 00.00\n"
            "\n"
            "\uea74\n"
            "Pesan online\n"
        )
        parsed = gmaps.parse_card_text(raw, "RIHAT Toko Kopi")
        self.assertEqual(parsed["kategori"], "Kedai Kopi")
        self.assertEqual(parsed["alamat"], "Q9PG+M7V, Jl. Dr. Sutomo")
        self.assertEqual(parsed["status"], "Buka · Tutup pukul 00.00")

    def test_tanpa_rating(self):
        raw = "Angkringan Baru\nAngkringan Baru\nAngkringan · Jl. Contoh 1\nBuka 24 jam\n"
        parsed = gmaps.parse_card_text(raw, "Angkringan Baru")
        self.assertEqual(parsed["kategori"], "Angkringan")
        self.assertEqual(parsed["alamat"], "Jl. Contoh 1")
        self.assertIsNone(parsed["rating"])
        self.assertIsNone(parsed["review_count"])
        self.assertEqual(parsed["status"], "Buka 24 jam")

    def test_kategori_tanpa_alamat(self):
        raw = "Kopi X\nKopi X\n4,6(643)\nKedai Kopi\nBuka · Tutup pukul 23.30\n"
        parsed = gmaps.parse_card_text(raw, "Kopi X")
        self.assertEqual(parsed["kategori"], "Kedai Kopi")
        self.assertIsNone(parsed["alamat"])

    def test_tanpa_ulasan_bukan_kategori(self):
        raw = (
            "Warung Baru\nWarung Baru\nTidak ada ulasan\n"
            "Angkringan · Jl. Contoh 2\nBuka 24 jam\n"
        )
        parsed = gmaps.parse_card_text(raw, "Warung Baru")
        self.assertEqual(parsed["kategori"], "Angkringan")
        self.assertEqual(parsed["alamat"], "Jl. Contoh 2")
        self.assertIsNone(parsed["rating"])
        self.assertIsNone(parsed["review_count"])


class TestParseCard(unittest.TestCase):
    def test_record_lengkap(self):
        card = {
            "href": SAMPLE_HREF,
            "name": "Albirru Coffee and Eatery",
            "rating_aria": "4,6 bintang 643 Ulasan",
            "raw": "Albirru Coffee and Eatery\nAlbirru Coffee and Eatery\n4,6(643)\nKedai Kopi\nBuka · Tutup pukul 23.30\n",
        }
        record = gmaps.parse_card(card, "coffee shop", "2026-12-27T15:00:00+00:00")
        self.assertEqual(record["source"], "gmaps")
        self.assertEqual(record["source_id"], "gmaps:0x2dd1450a93378bb7:0xe407efcb4c85fd3b")
        self.assertEqual(record["name"], "Albirru Coffee and Eatery")
        self.assertEqual(record["kategori_sumber"], "Kedai Kopi")
        self.assertEqual(record["rating"], 4.6)
        self.assertEqual(record["review_count"], 643)
        self.assertEqual(record["queries"], ["coffee shop"])
        self.assertAlmostEqual(record["lat"], -8.2129285)
        self.assertEqual(record["collected_at"], "2026-12-27T15:00:00+00:00")

    def test_card_tidak_valid(self):
        self.assertIsNone(gmaps.parse_card({"href": SAMPLE_HREF, "name": ""}))


class TestHelpers(unittest.TestCase):
    def test_limited_view(self):
        self.assertTrue(
            gmaps.is_limited_view("... Anda melihat tampilan terbatas dari Google Maps. Lihat lainnya")
        )
        self.assertFalse(gmaps.is_limited_view("You've reached the end of the list"))
        self.assertFalse(gmaps.is_limited_view("Syla.Co Kopi, Banyuwangi Kota"))

    def test_end_of_results(self):
        self.assertTrue(gmaps.is_end_of_results("Anda telah mencapai akhir daftar"))
        self.assertTrue(gmaps.is_end_of_results("You've reached the end of the list"))
        # pemberitahuan "tampilan terbatas" selalu ada walau hasil belum habis
        self.assertFalse(
            gmaps.is_end_of_results("Anda melihat tampilan terbatas dari Google Maps. Lihat lainnya")
        )
        self.assertFalse(gmaps.is_end_of_results("Syla.Co Kopi, Banyuwangi Kota"))

    def test_build_search_url(self):
        url = gmaps.build_search_url("coffee shop", -8.21, 114.35)
        self.assertIn("coffee+shop", url)
        self.assertIn("@-8.21,114.35,13z", url)
        self.assertIn("hl=id", url)


if __name__ == "__main__":
    unittest.main()

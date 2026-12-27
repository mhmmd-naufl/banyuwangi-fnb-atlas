import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from datafnb.classify import OTHER, classify  # noqa: E402


class TestClassify(unittest.TestCase):
    def test_nama_lebih_kuat_dari_tag_umum(self):
        self.assertEqual(classify("Kopi Kenangan", {"amenity": "cafe"}), "coffee_shop")

    def test_kopi_dengan_banyak_sinyal(self):
        self.assertEqual(
            classify(
                "Kedai Kopi Kita",
                {"amenity": "cafe", "cuisine": "coffee_shop"},
                ["cafe"],
            ),
            "coffee_shop",
        )

    def test_google_type_coffee_shop_menang_seri(self):
        self.assertEqual(
            classify("Starbucks", {"amenity": "cafe"}, ["coffee_shop"]), "coffee_shop"
        )

    def test_cafe_biasa(self):
        self.assertEqual(classify("Starbucks", {"amenity": "cafe"}), "cafe")

    def test_warung_kopi_jadi_coffee_shop(self):
        # sinyal nama seri (2 vs 2) -> kategori yang ditulis lebih dulu menang
        self.assertEqual(classify("Warung Kopi Mantap"), "coffee_shop")

    def test_angkringan(self):
        self.assertEqual(classify("Angkringan Pak Kumis"), "angkringan")
        # seri nama (angkringan vs warung) -> kategori yang ditulis lebih dulu menang
        self.assertEqual(classify("Warung Angkringan Mbah Joyo"), "angkringan")

    def test_warkop_tetap_warung(self):
        self.assertEqual(classify("Warkop Sahabat"), "warung")

    def test_warung_makan(self):
        self.assertEqual(
            classify("Warung Makan Bu Sri", {"amenity": "restaurant"}), "warung"
        )

    def test_restaurant_suffix_dari_google(self):
        self.assertEqual(
            classify("Ayam Geprek Bu Rini", None, ["indonesian_restaurant"]),
            "fast_food",
        )

    def test_minuman(self):
        self.assertEqual(classify("Boba Time"), "beverages")

    def test_dessert(self):
        self.assertEqual(classify("Es Krim Campina", {"amenity": "ice_cream"}), "dessert")

    def test_bakery(self):
        self.assertEqual(classify("Bakery Ananda", {"shop": "bakery"}), "bakery")

    def test_tidak_dikenal(self):
        self.assertEqual(classify("Toko Baju", {"shop": "clothes"}), OTHER)
        self.assertEqual(classify(""), OTHER)


if __name__ == "__main__":
    unittest.main()

import importlib.util
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

try:
    from openpyxl import Workbook
    from update_gmaps_workbook import _add_input_validations
except ImportError:  # pragma: no cover - optional dependency
    Workbook = None
    _add_input_validations = None


@unittest.skipUnless(importlib.util.find_spec("openpyxl"), "butuh openpyxl")
class TestSurveyInputValidations(unittest.TestCase):
    def setUp(self):
        self.ws = Workbook().active
        self.headers = {
            "tanggal_kunjungan": 2,
            "harga_americano": 7,
            "harga_kopi_susu": 8,
            "harga_latte": 9,
            "harga_menu_min": 10,
            "harga_menu_max": 11,
            "kapasitas_kursi": 13,
            "jumlah_staf": 24,
            "keramaian_30menit": 29,
            "gmaps_rating": 38,
            "gmaps_review_count": 39,
            "gmaps_status_buka": 40,
        }

    def test_tanggal_dan_angka_divalidasi(self):
        count = _add_input_validations(self.ws, self.headers)
        self.assertEqual(count, 12)
        by_range = {str(dv.sqref): dv for dv in self.ws.data_validations.dataValidation}
        self.assertEqual(by_range["B2:B717"].type, "date")
        self.assertEqual(by_range["G2:G717"].type, "whole")
        self.assertEqual(by_range["AC2:AC717"].type, "whole")
        self.assertEqual(by_range["AL2:AL717"].type, "decimal")
        self.assertEqual(by_range["AM2:AM717"].type, "whole")
        self.assertEqual(by_range["AN2:AN717"].type, "list")

    def test_idempotent_tidak_menggandakan_validasi(self):
        first = _add_input_validations(self.ws, self.headers)
        second = _add_input_validations(self.ws, self.headers)
        self.assertEqual(first, second)


if __name__ == "__main__":
    unittest.main()

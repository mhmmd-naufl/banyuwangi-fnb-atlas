import importlib.util
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

try:
    from openpyxl import Workbook
    from update_gmaps_workbook import _add_input_validations, _add_suggested_dropdowns
except ImportError:  # pragma: no cover - optional dependency
    Workbook = None
    _add_input_validations = None
    _add_suggested_dropdowns = None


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
            "indoor": 14,
            "outdoor": 15,
            "wifi": 17,
            "colokan_listrik": 18,
            "mushola": 19,
            "toilet": 20,
            "smoking_area": 21,
            "ruang_meeting": 22,
            "mesin_espresso": 25,
            "gmaps_rating": 38,
            "gmaps_review_count": 39,
            "gmaps_status_buka": 40,
        }

    def test_tanggal_dan_angka_divalidasi(self):
        count = _add_input_validations(self.ws, self.headers)
        self.assertEqual(count, 21)
        by_range = {str(dv.sqref): dv for dv in self.ws.data_validations.dataValidation}
        self.assertEqual(by_range["B2:B717"].type, "date")
        self.assertEqual(by_range["G2:G717"].type, "whole")
        self.assertEqual(by_range["AC2:AC717"].type, "whole")
        self.assertEqual(by_range["AL2:AL717"].type, "decimal")
        self.assertEqual(by_range["AM2:AM717"].type, "whole")
        self.assertEqual(by_range["AN2:AN717"].type, "list")
        self.assertEqual(by_range["N2:N717"].formula1, '"ada,tidak ada"')
        self.assertEqual(by_range["Q2:Q717"].formula1, '"punya,tidak punya"')
        self.assertEqual(by_range["Y2:Y717"].formula1, '"punya,tidak punya"')

    def test_idempotent_tidak_menggandakan_validasi(self):
        first = _add_input_validations(self.ws, self.headers)
        second = _add_input_validations(self.ws, self.headers)
        self.assertEqual(first, second)

    def test_dropdown_saran_multinilai(self):
        wb = Workbook()
        ws = wb.active
        ws.title = "Survei"
        daftar = wb.create_sheet("Daftar")
        daftar.append(["Jenis", "Nilai", "Keterangan"])
        daftar.append(["speciality_tags", "specialty_coffee", "Tag kopi spesial"])
        daftar.append(["speciality_tags", "wifi_kerja", "Wi-Fi untuk kerja"])
        headers = {
            "metode_seduh": 26,
            "biji_kopi": 27,
            "segmen_pengunjung": 30,
            "speciality_tags": 33,
        }

        _add_suggested_dropdowns(wb, ws, headers)
        self.assertEqual(len(ws.data_validations.dataValidation), 4)
        by_range = {str(dv.sqref): dv for dv in ws.data_validations.dataValidation}
        self.assertEqual(by_range["Z2:Z717"].formula1, "=DataFnBMetodeSeduh")
        self.assertEqual(by_range["AA2:AA717"].formula1, "=DataFnBBijiKopi")
        self.assertEqual(by_range["AD2:AD717"].formula1, "=DataFnBSegmen")
        self.assertEqual(by_range["AG2:AG717"].formula1, "=DataFnBSpecialityTags")
        self.assertFalse(by_range["AG2:AG717"].showErrorMessage)

        before_rows = daftar.max_row
        _add_suggested_dropdowns(wb, ws, headers)
        self.assertEqual(len(ws.data_validations.dataValidation), 4)
        self.assertEqual(daftar.max_row, before_rows)


if __name__ == "__main__":
    unittest.main()

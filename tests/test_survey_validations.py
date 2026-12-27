import importlib.util
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

try:
    from openpyxl import Workbook
    from openpyxl.worksheet.datavalidation import DataValidation
    from update_gmaps_workbook import (
        _add_input_validations,
        _add_suggested_dropdowns,
        _assign_candidate_poi_ids,
        _ensure_survey_poi_id_column,
        _format_weekly_hours,
    )
except ImportError:  # pragma: no cover - optional dependency
    Workbook = None
    _add_input_validations = None
    _add_suggested_dropdowns = None
    _assign_candidate_poi_ids = None
    _ensure_survey_poi_id_column = None
    _format_weekly_hours = None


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

    def test_jam_maps_mudah_dibaca(self):
        schedule = _format_weekly_hours(
            {"monday": "06.30 hingga 22.00", "friday": "14.00 hingga 23.00"}
        )
        self.assertEqual(schedule, "Senin 06.30-22.00 | Jumat 14.00-23.00")
        self.assertIsNone(_format_weekly_hours({}))
        self.assertIsNone(_format_weekly_hours(None))

    def test_poi_id_dibuat_stabil_dan_id_lama_dipertahankan(self):
        ws = Workbook().active
        ws.append(["ID internal", "Nama kandidat", "Latitude", "Longitude"])
        ws.append(["src-1", "Kopi Contoh", -8.2192, 114.3692])
        headers = {cell.value: cell.column for cell in ws[1]}

        poi_col, created = _assign_candidate_poi_ids(ws, headers)
        first_id = ws.cell(2, poi_col).value
        self.assertEqual(created, 1)
        self.assertTrue(first_id.startswith("bwi-"))

        ws.cell(2, headers["Nama kandidat"], "Nama yang dikoreksi")
        _, created_again = _assign_candidate_poi_ids(ws, headers)
        self.assertEqual(created_again, 0)
        self.assertEqual(ws.cell(2, poi_col).value, first_id)

    def test_kolom_poi_id_survei_dan_validasi_digeser(self):
        ws = Workbook().active
        ws.append(["survei_id", "tanggal_kunjungan", "nama_tempat"])
        ws.append(["SRV-001", "2026-12-20", "Kopi Contoh"])
        validation = DataValidation(type="date")
        ws.add_data_validation(validation)
        validation.add("B2:B10")

        inserted = _ensure_survey_poi_id_column(ws)

        self.assertTrue(inserted)
        self.assertEqual([ws.cell(1, col).value for col in range(1, 5)],
                         ["survei_id", "poi_id", "tanggal_kunjungan", "nama_tempat"])
        self.assertEqual(ws.cell(2, 3).value, "2026-12-20")
        self.assertEqual(str(validation.sqref), "C2:C10")
        self.assertEqual(ws.freeze_panes, "D2")
        self.assertFalse(_ensure_survey_poi_id_column(ws))


if __name__ == "__main__":
    unittest.main()

import importlib.util
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

try:
    from openpyxl import Workbook, load_workbook
    from buat_template_survei import KOLOM
    from import_survei_google_sheets import import_export
except ImportError:  # pragma: no cover - optional dependency
    Workbook = None
    load_workbook = None
    KOLOM = []
    import_export = None


@unittest.skipUnless(importlib.util.find_spec("openpyxl"), "butuh openpyxl")
class TestImportGoogleSheetsSurvey(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.local_path = self.root / "local.xlsx"
        self.export_path = self.root / "export.xlsx"
        self.output_path = self.root / "hasil.xlsx"
        self.survey_headers = ["survei_id", "poi_id"] + [
            name for name, *_ in KOLOM if name != "survei_id"
        ] + ["gmaps_rating"]
        self._make_local_workbook()

    def tearDown(self):
        self.temp.cleanup()

    def _make_local_workbook(self):
        wb = Workbook()
        candidates = wb.active
        candidates.title = "Daftar_CoffeeShop"
        candidates.append(["ID internal", "Nama kandidat", "poi_id"])
        candidates.append(["src-a", "Kopi A", "bwi-a"])
        candidates.append(["src-b", "Kopi B", "bwi-b"])

        survey = wb.create_sheet("Survei")
        survey.append(self.survey_headers)
        row_a = {"poi_id": "bwi-a", "nama_tempat": "Kopi A", "gmaps_rating": 4.7}
        row_b = {"poi_id": "bwi-b", "nama_tempat": "Kopi B"}
        survey.append([row_a.get(field) for field in self.survey_headers])
        survey.append([row_b.get(field) for field in self.survey_headers])
        wb.save(self.local_path)
        wb.close()

    def _make_export(self, rows):
        wb = Workbook()
        ws = wb.active
        ws.title = "Survei"
        ws.append(self.survey_headers)
        for row in rows:
            ws.append([row.get(field) for field in self.survey_headers])
        wb.save(self.export_path)
        wb.close()

    def test_import_pakai_id_abaikan_gmaps_dan_idempoten(self):
        self._make_export([
            {"poi_id": "bwi-a", "nama_tempat": "Kopi A"},
            {
                "survei_id": "SRV-001",
                "poi_id": "bwi-a",
                "tanggal_kunjungan": "2026-12-28",
                "rating_rasa_1_5": 5,
                "gmaps_rating": 1,
            },
        ])

        first = import_export(self.export_path, self.local_path, self.output_path)
        self.assertEqual(first["imported"], 1)
        self.assertEqual(first["skipped"], 1)

        wb = load_workbook(self.output_path, data_only=True)
        ws = wb["Survei"]
        headers = {cell.value: cell.column for cell in ws[1] if cell.value}
        self.assertEqual(ws.cell(2, headers["survei_id"]).value, "SRV-001")
        self.assertEqual(ws.cell(2, headers["poi_id"]).value, "bwi-a")
        self.assertEqual(ws.cell(2, headers["rating_rasa_1_5"]).value, 5)
        self.assertEqual(ws.cell(2, headers["gmaps_rating"]).value, 4.7)
        candidates = wb["Daftar_CoffeeShop"]
        candidate_headers = {cell.value: cell.column for cell in candidates[1] if cell.value}
        self.assertEqual(candidates.cell(2, candidate_headers["status_survei"]).value, "sudah dikunjungi")
        self.assertEqual(candidates.cell(2, candidate_headers["jumlah_kunjungan"]).value, 1)
        self.assertEqual(candidates.cell(2, candidate_headers["kunjungan_terakhir"]).value.year, 2026)
        wb.close()

        second_path = self.root / "hasil-kedua.xlsx"
        second = import_export(self.export_path, self.output_path, second_path)
        self.assertEqual(second["imported"], 0)
        self.assertEqual(second["updated"], 1)

        wb = load_workbook(second_path, data_only=True)
        ws = wb["Survei"]
        headers = {cell.value: cell.column for cell in ws[1] if cell.value}
        ids = [
            ws.cell(row, headers["survei_id"]).value
            for row in range(2, ws.max_row + 1)
            if ws.cell(row, headers["survei_id"]).value
        ]
        self.assertEqual(ids.count("SRV-001"), 1)
        wb.close()

    def test_kunjungan_kedua_tempat_sama_menjadi_baris_baru(self):
        self._make_export([
            {"survei_id": "SRV-001", "poi_id": "bwi-a", "rating_rasa_1_5": 4},
            {"survei_id": "SRV-002", "poi_id": "bwi-a", "rating_rasa_1_5": 5},
        ])

        result = import_export(self.export_path, self.local_path, self.output_path)
        self.assertEqual(result["imported"], 2)

        wb = load_workbook(self.output_path, data_only=True)
        ws = wb["Survei"]
        headers = {cell.value: cell.column for cell in ws[1] if cell.value}
        visits = [
            (ws.cell(row, headers["survei_id"]).value, ws.cell(row, headers["poi_id"]).value)
            for row in range(2, ws.max_row + 1)
            if ws.cell(row, headers["survei_id"]).value
        ]
        self.assertIn(("SRV-001", "bwi-a"), visits)
        self.assertIn(("SRV-002", "bwi-a"), visits)
        self.assertEqual(len(visits), 2)
        candidates = wb["Daftar_CoffeeShop"]
        candidate_headers = {cell.value: cell.column for cell in candidates[1] if cell.value}
        self.assertEqual(candidates.cell(2, candidate_headers["jumlah_kunjungan"]).value, 2)
        wb.close()

    def test_poi_id_tidak_dikenal_ditolak(self):
        self._make_export([
            {"survei_id": "SRV-001", "poi_id": "bwi-unknown", "rating_rasa_1_5": 4}
        ])
        with self.assertRaisesRegex(ValueError, "tidak ada di daftar kandidat lokal"):
            import_export(self.export_path, self.local_path, self.output_path)
        self.assertFalse(self.output_path.exists())

    def test_isian_tanpa_survei_id_ditolak(self):
        self._make_export([{"poi_id": "bwi-a", "rating_rasa_1_5": 4}])
        with self.assertRaisesRegex(ValueError, "survei_id kosong"):
            import_export(self.export_path, self.local_path, self.output_path)
        self.assertFalse(self.output_path.exists())

    def test_master_tetap_dengan_satu_backup_bergilir(self):
        self._make_export([
            {"survei_id": "SRV-001", "poi_id": "bwi-a", "rating_rasa_1_5": 4}
        ])
        first = import_export(self.export_path, self.local_path, self.output_path)
        self.assertIsNone(first["backup_path"])

        self._make_export([
            {"survei_id": "SRV-001", "poi_id": "bwi-a", "rating_rasa_1_5": 4},
            {"survei_id": "SRV-002", "poi_id": "bwi-a", "rating_rasa_1_5": 5},
        ])
        second = import_export(self.export_path, self.output_path, self.output_path)
        backup_path = self.root / "hasil_backup.xlsx"
        self.assertEqual(second["backup_path"], backup_path.resolve())
        self.assertTrue(backup_path.is_file())

        backup = load_workbook(backup_path, data_only=True)
        backup_ws = backup["Survei"]
        backup_headers = {cell.value: cell.column for cell in backup_ws[1] if cell.value}
        self.assertEqual(
            sum(1 for row in range(2, backup_ws.max_row + 1)
                if backup_ws.cell(row, backup_headers["survei_id"]).value),
            1,
        )
        backup.close()

        master = load_workbook(self.output_path, data_only=True)
        master_ws = master["Survei"]
        master_headers = {cell.value: cell.column for cell in master_ws[1] if cell.value}
        ids = [
            master_ws.cell(row, master_headers["survei_id"]).value
            for row in range(2, master_ws.max_row + 1)
            if master_ws.cell(row, master_headers["survei_id"]).value
        ]
        self.assertCountEqual(ids, ["SRV-001", "SRV-002"])
        master.close()


if __name__ == "__main__":
    unittest.main()

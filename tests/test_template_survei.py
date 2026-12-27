import importlib.util
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))

TEMPLATE = ROOT / "data" / "reference" / "survei_template.xlsx"

KOLOM_WAJIB = [
    "survei_id", "tanggal_kunjungan", "nama_tempat", "area_atau_alamat",
    "kategori_perkiraan", "format_tempat", "harga_americano", "harga_kopi_susu",
    "harga_latte", "harga_menu_min", "harga_menu_max", "daftar_menu_kopi_lain",
    "kapasitas_kursi", "indoor", "outdoor", "parkir", "wifi", "colokan_listrik",
    "mushola", "toilet", "smoking_area", "ruang_meeting", "jam_buka_aktual",
    "jumlah_staf", "mesin_espresso", "metode_seduh", "biji_kopi", "menu_signature",
    "keramaian_30menit", "segmen_pengunjung", "noise", "rating_rasa_1_5",
    "speciality_tags", "catatan", "foto_ref",
]


@unittest.skipUnless(
    importlib.util.find_spec("openpyxl") and TEMPLATE.exists(),
    "butuh openpyxl + survei_template.xlsx",
)
class TestTemplateSurvei(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from openpyxl import load_workbook

        cls.wb = load_workbook(TEMPLATE)
        cls.ws = cls.wb["Survei"]

    def test_sheet(self):
        self.assertEqual(self.wb.sheetnames, ["Petunjuk", "Survei", "Daftar"])

    def test_header_35_kolom_sesuai_urutan(self):
        header = [cell.value for cell in self.ws[1]]
        self.assertEqual(header, KOLOM_WAJIB)
        self.assertEqual(len(header), 35)

    def test_ada_dropdown_dan_tanpa_csv(self):
        self.assertGreaterEqual(len(self.ws.data_validations.dataValidation), 10)
        by_range = {str(dv.sqref): dv for dv in self.ws.data_validations.dataValidation}
        self.assertEqual(by_range["N2:N500"].formula1, '"ada,tidak ada"')
        self.assertEqual(by_range["Q2:Q500"].formula1, '"punya,tidak punya"')
        self.assertEqual(by_range["Y2:Y500"].formula1, '"punya,tidak punya"')
        self.assertFalse((TEMPLATE.parent / "survei_template.csv").exists())

    def test_sheet_daftar_berisi_pilihan(self):
        nilai = [row[1] for row in self.wb["Daftar"].iter_rows(min_row=2, values_only=True) if row[1]]
        self.assertIn("coffee_shop", nilai)
        self.assertIn("angkringan", nilai)
        self.assertIn("specialty_coffee", nilai)
        self.assertIn("wifi_kerja", nilai)

    def test_petunjuk_menyebut_file_isian(self):
        teks = "\n".join(
            str(value)
            for row in self.wb["Petunjuk"].iter_rows(values_only=True)
            for value in row
            if value
        )
        self.assertIn("survei_diisi.xlsx", teks)


if __name__ == "__main__":
    unittest.main()

"""Buat ulang template survei Excel: data/reference/survei_template.xlsx

Jalankan:
    python scripts/buat_template_survei.py

Butuh openpyxl (sudah di requirements.txt). File lama ditimpa.
Isi: sheet "Petunjuk" (cara isi), "Survei" (35 kolom + dropdown), "Daftar" (pilihan tag).
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from openpyxl import Workbook  # noqa: E402
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side  # noqa: E402
from openpyxl.utils import get_column_letter  # noqa: E402
from openpyxl.worksheet.datavalidation import DataValidation  # noqa: E402

from datafnb.config import REFERENCE_DIR, load_kategori  # noqa: E402

OUT_PATH = REFERENCE_DIR / "survei_template.xlsx"
BARIS_MAKS = 500  # validasi & format berlaku sampai baris ini

KATEGORI = list(load_kategori()["kategori"]) + ["other_fnb"]
FORMAT_TEMPAT = [
    "cafe_dine_in",
    "coffee_shop_dine_in",
    "takeaway_kiosk",
    "drive_thru",
    "gerobak",
    "angkringan",
    "unknown",
]
TAGS = [
    "specialty_coffee", "espresso_based", "kopi_susu_signature", "kopi_susu_aren",
    "roastery_sendiri", "biji_lokal", "single_origin", "cold_brew", "non_kopi_lengkap",
    "wifi_kerja", "nongkrong", "keluarga", "romantis", "outdoor", "view_alam",
    "live_music", "pet_friendly", "smoking_area", "meeting_room", "kids_friendly",
    "buka_malam", "buka_24_jam", "parkir_luas", "angkringan_malam",
    "ada_makanan_berat", "pastry_bakery", "dessert", "menu_lokal",
]
SEGMEN = ["pelajar", "mahasiswa", "pekerja_remote", "keluarga", "wisatawan", "nongkrong", "komunitas"]

ADA_TIDAK = ["ada", "tidak ada"]
PUNYA_TIDAK = ["punya", "tidak punya"]

# (nama_kolom, lebar, pilihan_dropdown, deskripsi, contoh)
KOLOM: list[tuple[str, int, list[str] | None, str, str]] = [
    ("survei_id", 10, None, "ID unik kunjungan", "SRV-001"),
    ("tanggal_kunjungan", 15, None, "Tanggal kunjungan (YYYY-MM-DD)", "2026-12-20"),
    ("nama_tempat", 28, None, "Nama usaha", "Kopi Contoh"),
    ("area_atau_alamat", 34, None, "Jalan/kelurahan/patokan", "Jl. Basuki Rahmat, Kepatihan"),
    ("kategori_perkiraan", 18, KATEGORI, "Kategori menurutmu", "coffee_shop"),
    ("format_tempat", 20, FORMAT_TEMPAT, "Format fisik tempat", "coffee_shop_dine_in"),
    ("harga_americano", 13, None, "Harga americano (angka Rupiah)", "15000"),
    ("harga_kopi_susu", 13, None, "Harga kopi susu / signature (angka)", "18000"),
    ("harga_latte", 12, None, "Harga latte (angka)", "22000"),
    ("harga_menu_min", 13, None, "Harga menu termurah (angka)", "10000"),
    ("harga_menu_max", 13, None, "Harga menu termahal (angka)", "35000"),
    ("daftar_menu_kopi_lain", 34, None, "Item kopi lain + harga, pisah ';'", "V60 Gayo 30000;Cold Brew 28000"),
    ("kapasitas_kursi", 12, None, "Perkiraan jumlah kursi", "24"),
    ("indoor", 9, ADA_TIDAK, "Ada area indoor?", "ada"),
    ("outdoor", 9, ADA_TIDAK, "Ada area outdoor?", "ada"),
    ("parkir", 12, ["tidak", "motor", "motor_mobil", "luas"], "Kondisi parkir", "motor_mobil"),
    ("wifi", 8, PUNYA_TIDAK, "Punya Wi-Fi?", "punya"),
    ("colokan_listrik", 12, PUNYA_TIDAK, "Punya colokan listrik?", "punya"),
    ("mushola", 9, ADA_TIDAK, "Ada mushola?", "tidak ada"),
    ("toilet", 9, ADA_TIDAK, "Ada toilet?", "ada"),
    ("smoking_area", 12, ADA_TIDAK, "Ada area merokok?", "tidak ada"),
    ("ruang_meeting", 12, ADA_TIDAK, "Ada ruang meeting?", "tidak ada"),
    ("jam_buka_aktual", 16, None, "Jam buka saat kunjungan", "10.00-23.00"),
    ("jumlah_staf", 10, None, "Perkiraan jumlah staf", "3"),
    ("mesin_espresso", 13, PUNYA_TIDAK, "Punya mesin espresso?", "punya"),
    ("metode_seduh", 18, ["V60", "tubruk", "espresso", "French_press", "moka_pot", "cold_brew"], "Pilih satu atau beberapa metode seduh", "V60;tubruk"),
    ("biji_kopi", 18, ["lokal_Ijen", "biji_lokal", "arabika", "robusta", "blend", "single_origin"], "Pilih satu atau beberapa jenis biji", "lokal_Ijen"),
    ("menu_signature", 24, None, "Menu andalan/terlaris", "Es Kopi Susu Aren"),
    ("keramaian_30menit", 14, None, "Perkiraan pengunjung datang / 30 menit", "12"),
    ("segmen_pengunjung", 26, SEGMEN, "Pilih satu atau beberapa segmen", "pekerja_remote;pelajar"),
    ("noise", 10, ["tenang", "sedang", "ramai"], "Tingkat kebisingan", "sedang"),
    ("rating_rasa_1_5", 11, ["1", "2", "3", "4", "5"], "Penilaian pribadi rasa kopi", "4"),
    ("speciality_tags", 38, TAGS, "Pilih satu atau beberapa speciality", "specialty_coffee;wifi_kerja;outdoor"),
    ("catatan", 36, None, "Hal menarik / pembeda", "barista ramah, ada kelas seduh"),
    ("foto_ref", 22, None, "Nama file foto (opsional)", "foto/kopi_contoh_menu.jpg"),
]

HEADER_FILL = PatternFill("solid", fgColor="1F4E5A")
HEADER_FONT = Font(bold=True, color="FFFFFF", size=11)
TITLE_FONT = Font(bold=True, size=14, color="1F4E5A")
SUB_FONT = Font(bold=True, size=11, color="1F4E5A")
THIN = Side(style="thin", color="B7C9CF")
BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
WRAP = Alignment(vertical="top", wrap_text=True)


def _is_angka(kolom: str) -> bool:
    return kolom.startswith("harga_") or kolom in (
        "kapasitas_kursi",
        "jumlah_staf",
        "keramaian_30menit",
        "rating_rasa_1_5",
    )


def buat_sheet_survei(ws) -> None:
    for col_idx, (nama, lebar, pilihan, deskripsi, _contoh) in enumerate(KOLOM, start=1):
        letter = get_column_letter(col_idx)
        cell = ws.cell(row=1, column=col_idx, value=nama)
        cell.fill = HEADER_FILL
        cell.font = HEADER_FONT
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = BORDER
        ws.column_dimensions[letter].width = lebar

        if pilihan:
            dv = DataValidation(
                type="list",
                formula1='"' + ",".join(pilihan) + '"',
                allow_blank=True,
                showDropDown=False,  # False = panah dropdown tetap tampil (quirk openpyxl)
                showErrorMessage=True,
                errorTitle="Nilai tidak valid",
                error="Pilih salah satu dari daftar dropdown.",
                showInputMessage=True,
                promptTitle=nama,
                prompt=deskripsi,
            )
            ws.add_data_validation(dv)
            dv.add(f"{letter}2:{letter}{BARIS_MAKS}")

        if _is_angka(nama):
            for row in range(2, BARIS_MAKS + 1):
                ws.cell(row=row, column=col_idx).number_format = "#,##0"

    ws.row_dimensions[1].height = 34
    ws.freeze_panes = "C2"
    ws.auto_filter.ref = f"A1:{get_column_letter(len(KOLOM))}1"


def buat_sheet_petunjuk(ws) -> None:
    ws.column_dimensions["A"].width = 4
    ws.column_dimensions["B"].width = 110

    baris = 1

    def tulis(teks: str = "", font: Font | None = None, tinggi: int | None = None) -> None:
        nonlocal baris
        cell = ws.cell(row=baris, column=2, value=teks)
        cell.alignment = Alignment(vertical="top", wrap_text=True)
        if font:
            cell.font = font
        if tinggi:
            ws.row_dimensions[baris].height = tinggi
        baris += 1

    tulis("TEMPLATE SURVEI LAPANGAN — DataFnB (Banyuwangi Kota)", TITLE_FONT, 24)
    tulis()
    tulis("Cara pakai", SUB_FONT)
    tulis("1. Salin file ini menjadi 'survei_diisi.xlsx' di folder yang sama (data/reference/).")
    tulis("2. Buka sheet 'Survei'. Satu baris = satu kunjungan ke satu tempat.")
    tulis("3. Isi yang kamu tahu saja. Yang tidak tahu dikosongkan — jangan diisi 0.")
    tulis("4. Kolom ber-dropdown (ada panah kecil): pilih dari daftar.")
    tulis("5. Harga: angka saja, tanpa 'Rp' dan tanpa titik (contoh: 18000).")
    tulis("6. Di tab Survei, pilih Nama Tempat dari dropdown. poi_id, alamat, dan kategori dipilih otomatis dari tab Kandidat.")
    tulis("7. Kolom multi-pilih (metode seduh, biji kopi, segmen pengunjung, speciality tags): pilih opsi berulang; hasil digabung dengan ;.")
    tulis("6. Jangan ubah nama kolom di baris 1 supaya mudah diolah.")
    tulis()
    tulis("Aturan singkat", SUB_FONT)
    tulis("• 1 baris = 1 kunjungan. Tempat yang sama dikunjungi 2x di tanggal beda boleh 2 baris (survei_id beda).")
    tulis("• Tanggal format YYYY-MM-DD (contoh: 2026-12-20).")
    tulis("• speciality_tags dipisah ';' mengikuti daftar di sheet 'Daftar' (contoh: specialty_coffee;wifi_kerja;outdoor).")
    tulis("• daftar_menu_kopi_lain dipisah ';' (contoh: V60 Gayo 30000;Cold Brew 28000).")
    tulis("• segmen_pengunjung bebas, contoh: pelajar;pekerja remote;keluarga.")
    tulis("• Kolom yang belum diketahui dibiarkan kosong; pilih 'ada/tidak ada' atau 'punya/tidak punya' dari dropdown jika sudah dicek.")
    tulis()
    tulis("Contoh isian (sebagian kolom)", SUB_FONT)

    contoh_header = [
        "survei_id", "tanggal_kunjungan", "nama_tempat", "area_atau_alamat",
        "kategori_perkiraan", "format_tempat", "harga_americano", "harga_kopi_susu",
        "harga_latte", "harga_menu_min", "harga_menu_max", "daftar_menu_kopi_lain",
        "kapasitas_kursi", "indoor", "outdoor", "parkir", "wifi", "colokan_listrik",
        "jam_buka_aktual", "mesin_espresso", "metode_seduh", "biji_kopi",
        "menu_signature", "keramaian_30menit", "segmen_pengunjung", "noise",
        "rating_rasa_1_5", "speciality_tags", "catatan",
    ]
    contoh_isi = [
        "SRV-001", "2026-12-20", "Kopi Contoh", "Jl. Basuki Rahmat, Kepatihan",
        "coffee_shop", "coffee_shop_dine_in", 15000, 18000, 22000, 10000, 35000,
        "V60 Gayo 30000;Cold Brew 28000", 24, "ada", "ada", "motor_mobil", "punya", "punya",
        "10.00-23.00", "punya", "V60;tubruk", "lokal Ijen", "Es Kopi Susu Aren", 12,
        "pekerja remote;pelajar", "sedang", 4, "specialty_coffee;wifi_kerja;outdoor",
        "barista ramah, ada kelas seduh",
    ]
    for offset, (head, value) in enumerate(zip(contoh_header, contoh_isi)):
        col = 2 + offset
        head_cell = ws.cell(row=baris, column=col, value=head)
        head_cell.font = Font(bold=True, size=9, color="FFFFFF")
        head_cell.fill = HEADER_FILL
        head_cell.alignment = Alignment(vertical="center", wrap_text=True)
        val_cell = ws.cell(row=baris + 1, column=col, value=value)
        val_cell.alignment = WRAP
        val_cell.font = Font(size=9)
    for offset in range(len(contoh_header)):
        ws.column_dimensions[get_column_letter(2 + offset)].width = 15
    ws.row_dimensions[baris].height = 30
    ws.row_dimensions[baris + 1].height = 42
    baris += 3
    tulis("Catatan: contoh di atas hanya ilustrasi. Kolom lengkap (35 kolom) ada di sheet 'Survei' — scroll ke kanan.")
    tulis("Penjelasan tiap kolom: docs/05-taksonomi-speciality.md bagian C.")


def buat_sheet_daftar(ws) -> None:
    headers = [("Jenis", 22), ("Nilai", 32), ("Keterangan", 70)]
    for idx, (judul, lebar) in enumerate(headers, start=1):
        cell = ws.cell(row=1, column=idx, value=judul)
        cell.fill = HEADER_FILL
        cell.font = HEADER_FONT
        cell.alignment = Alignment(horizontal="center", vertical="center")
        ws.column_dimensions[get_column_letter(idx)].width = lebar
    ws.freeze_panes = "A2"

    ket_kategori = {
        "coffee_shop": "Kedai kopi / coffee shop / roastery",
        "cafe": "Kafe umum / resto santai",
        "restaurant": "Restoran",
        "fast_food": "Cepat saji / geprek / mie / bakso",
        "angkringan": "Angkringan / wedangan",
        "warung": "Warung / warkop / depot",
        "bakery": "Bakery / roti & kue",
        "dessert": "Dessert / es krim",
        "beverages": "Minuman / boba / jus",
        "food_court": "Food court / pujasera",
        "bar": "Bar / pub",
        "other_fnb": "FnB lain yang tidak cocok kategori di atas",
    }
    ket_format = {
        "cafe_dine_in": "Kafe dengan tempat duduk",
        "coffee_shop_dine_in": "Kedai kopi dengan tempat duduk",
        "takeaway_kiosk": "Kios / booth takeaway",
        "drive_thru": "Layanan drive-thru",
        "gerobak": "Gerobak / tenda",
        "container": "Bangunan container",
        "rooftop": "Rooftop",
        "tenant_food_court": "Tenant di food court",
        "angkringan": "Angkringan / wedangan",
        "unknown": "Belum tahu",
    }
    ket_tag = {
        "specialty_coffee": "Ada menu seduh manual (V60, pour over, aeropress, syphon, cold drip)",
        "espresso_based": "Menu berbasis espresso",
        "kopi_susu_signature": "Kopi susu racikan sendiri bernama sendiri (nama kafe/brand)",
        "kopi_susu_aren": "Kopi susu gula aren",
        "roastery_sendiri": "Memanggang biji sendiri",
        "biji_lokal": "Biji dari petani/daerah lokal (Ijen/Banyuwangi)",
        "single_origin": "Mencantumkan single origin",
        "cold_brew": "Ada cold brew",
        "non_kopi_lengkap": "Ada menu non-kopi (matcha, coklat, teh, jus)",
        "wifi_kerja": "WiFi + colokan + meja, cocok buat kerja",
        "nongkrong": "Cocok untuk nongkrong",
        "keluarga": "Ramah keluarga",
        "romantis": "Suasana tenang/intim",
        "outdoor": "Ada area outdoor",
        "view_alam": "Ada view alam (sawah, pantai, gunung, kolam)",
        "live_music": "Ada live music / musik rutin",
        "pet_friendly": "Menerima hewan peliharaan",
        "smoking_area": "Ada area merokok",
        "private_room": "Ada ruangan privat",
        "meeting_room": "Ada ruang meeting/komunitas",
        "kids_friendly": "Ada fasilitas anak",
        "buka_malam": "Tutup jam 22.00 atau lebih",
        "buka_24_jam": "Buka 24 jam",
        "parkir_luas": "Parkir mobil luas",
        "angkringan_malam": "Angkringan/wedangan malam",
        "ada_makanan_berat": "Ada menu makan berat",
        "pastry_bakery": "Ada pastry/roti/kue",
        "dessert": "Ada dessert/es krim",
        "menu_lokal": "Menu khas lokal (mendoan, sego tempong, rujuk soto, dll.)",
    }
    ket_segmen = {
        "pelajar": "Pelajar sekolah",
        "mahasiswa": "Mahasiswa",
        "pekerja remote": "Orang kerja / laptop-an",
        "keluarga": "Keluarga",
        "wisatawan": "Wisatawan / pendatang",
        "nongkrong": "Kelompok nongkrong",
        "komunitas": "Komunitas / acara",
    }

    baris = 2
    for jenis, daftar, keterangan in (
        ("kategori_perkiraan", KATEGORI, ket_kategori),
        ("format_tempat", FORMAT_TEMPAT, ket_format),
        ("speciality_tags", TAGS, ket_tag),
        ("segmen_pengunjung (contoh)", SEGMEN, ket_segmen),
    ):
        for nilai in daftar:
            ws.cell(row=baris, column=1, value=jenis)
            ws.cell(row=baris, column=2, value=nilai)
            ws.cell(row=baris, column=3, value=keterangan.get(nilai, ""))
            baris += 1
        baris += 1  # baris kosong pemisah


def build(out_path: Path = OUT_PATH) -> Path:
    wb = Workbook()
    ws_petunjuk = wb.active
    ws_petunjuk.title = "Petunjuk"
    ws_survei = wb.create_sheet("Survei")
    ws_daftar = wb.create_sheet("Daftar")

    buat_sheet_survei(ws_survei)
    buat_sheet_petunjuk(ws_petunjuk)
    buat_sheet_daftar(ws_daftar)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    wb.save(out_path)
    return out_path


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
    path = build()
    print(f"Template survei ditulis ke {path} ({len(KOLOM)} kolom)")

"""Gabungkan detail Google ke workbook lokal dan lengkapi kandidat yang bisa dipastikan.

Kolom observasi pribadi (harga aktual, fasilitas saat kunjungan, rasa, dan lain-lain)
tidak ditebak dari Maps; hasil Google tetap internal.
"""

from __future__ import annotations

import glob
import json
import sys
from copy import copy
from pathlib import Path
from typing import Any

from openpyxl import load_workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import column_index_from_string, get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.workbook.defined_name import DefinedName

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from datafnb.normalize import make_poi_id  # noqa: E402

DEFAULT_WORKBOOK = ROOT / "data" / "reference" / "survei_diisi.xlsx"
DEFAULT_OUTPUT = ROOT / "data" / "reference" / "survei_diisi_detail.xlsx"
DEFAULT_DETAILS = ROOT / "data" / "raw" / "gmaps_details_full.jsonl"
RAW_GLOB = str(ROOT / "data" / "raw" / "gmaps_poi_*.jsonl")
SURVEY_GMAPS_COLUMNS = [
    ("gmaps_source_id", 42),
    ("gmaps_kategori_sumber", 26),
    ("gmaps_rating", 14),
    ("gmaps_review_count", 18),
    ("gmaps_status_buka", 20),
    ("gmaps_status_detail", 32),
    ("gmaps_alamat_detail", 52),
    ("gmaps_jam_buka_mingguan_json", 58),
    ("gmaps_website", 42),
    ("gmaps_menu_labels_json", 42),
    ("gmaps_menu_links_json", 58),
    ("gmaps_layanan_json", 36),
    ("gmaps_atribut_usaha_json", 58),
    ("gmaps_label_harga_json", 52),
    ("gmaps_detail_status", 20),
    ("gmaps_collected_at", 26),
    ("gmaps_detail_collected_at", 26),
    ("gmaps_url", 70),
    ("gmaps_queries_json", 46),
    ("gmaps_jadwal_buka_tutup", 58),
]
DETAIL_COLUMNS = [
    ("Rating Maps", 14),
    ("Jumlah ulasan Maps", 18),
    ("Status buka di kartu", 30),
    ("Alamat detail Maps", 48),
    ("Jam buka lengkap (JSON)", 58),
    ("Website", 42),
    ("Label/indikator Menu Maps (JSON)", 42),
    ("Tautan menu/pemesanan (JSON)", 58),
    ("Layanan (JSON)", 36),
    ("Fasilitas/atribut usaha (JSON)", 58),
    ("Label harga Maps (JSON; bukan harga menu terverifikasi)", 52),
    ("Status scraping detail", 20),
    ("Waktu ambil detail (UTC)", 26),
]


def _read_jsonl(paths: list[str]) -> list[dict[str, Any]]:
    rows = []
    for path in paths:
        try:
            with open(path, encoding="utf-8") as fh:
                for line in fh:
                    try:
                        rows.append(json.loads(line))
                    except json.JSONDecodeError:
                        continue
        except OSError:
            continue
    return rows


def _merge_cards() -> dict[str, dict[str, Any]]:
    merged: dict[str, dict[str, Any]] = {}
    for item in _read_jsonl(sorted(glob.glob(RAW_GLOB))):
        sid = item.get("source_id")
        if not sid:
            continue
        current = merged.setdefault(sid, {})
        current["queries"] = sorted(set(current.get("queries") or []) | set(item.get("queries") or []))
        for field in (
            "rating", "review_count", "status_sumber", "alamat", "url",
            "kategori_sumber", "collected_at",
        ):
            if current.get(field) in (None, "") and item.get(field) not in (None, ""):
                current[field] = item[field]
    return merged


def _read_details(path: Path) -> dict[str, dict[str, Any]]:
    latest: dict[str, dict[str, Any]] = {}
    for item in _read_jsonl([str(path)]):
        sid = item.get("source_id")
        if sid:
            latest[sid] = item
    return latest


def _json_cell(value: Any) -> str | None:
    if value in (None, "", [], {}):
        return None
    return json.dumps(value, ensure_ascii=False, sort_keys=True)


def _normalize_map_status(value: str | None) -> str | None:
    if not value:
        return None
    low = value.strip().casefold()
    if low.startswith("segera"):
        return "segera_tutup"
    if low.startswith("sementara"):
        return "sementara_tutup"
    if low.startswith("tutup"):
        return "tutup"
    if low.startswith("buka"):
        return "buka"
    return "lainnya"


def _format_weekly_hours(value: Any) -> str | None:
    """Jadikan JSON jam Maps string mingguan yang mudah dibaca di spreadsheet."""
    if not isinstance(value, dict):
        return None
    days = [
        ("monday", "Senin"),
        ("tuesday", "Selasa"),
        ("wednesday", "Rabu"),
        ("thursday", "Kamis"),
        ("friday", "Jumat"),
        ("saturday", "Sabtu"),
        ("sunday", "Minggu"),
    ]
    schedule = []
    for key, label in days:
        hours = value.get(key)
        if hours:
            hours = str(hours).replace(" hingga ", "-").replace(" sampai ", "-")
            schedule.append(f"{label} {hours}")
    return " | ".join(schedule) or None


def _assign_candidate_poi_ids(ws, headers: dict[str, int]) -> tuple[int, int]:
    """Buat ID tempat lokal yang stabil; pertahankan ID yang sudah pernah dibuat."""
    required = ("Nama kandidat", "Latitude", "Longitude")
    missing = [field for field in required if field not in headers]
    if missing:
        raise ValueError(f"Kolom untuk membuat poi_id tidak ditemukan: {', '.join(missing)}")

    if "poi_id" not in headers:
        column = ws.max_column + 1
        cell = ws.cell(1, column, "poi_id")
        template = ws.cell(1, headers["Nama kandidat"])
        cell._style = copy(template._style)
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        ws.column_dimensions[get_column_letter(column)].width = 16
        headers["poi_id"] = column

    used: dict[str, str] = {}
    created = 0
    for row in range(2, ws.max_row + 1):
        name = ws.cell(row, headers["Nama kandidat"]).value
        lat = ws.cell(row, headers["Latitude"]).value
        lon = ws.cell(row, headers["Longitude"]).value
        source_id = ws.cell(row, headers["ID internal"]).value if "ID internal" in headers else str(row)
        id_cell = ws.cell(row, headers["poi_id"])
        place_id = id_cell.value
        if not place_id and name and lat is not None and lon is not None:
            place_id = make_poi_id(str(name), float(lat), float(lon))
            id_cell.value = place_id
            created += 1
        if place_id:
            previous = used.get(str(place_id))
            if previous is not None and previous != str(source_id):
                raise ValueError(f"Tabrakan poi_id {place_id!r} untuk dua source_id berbeda")
            used[str(place_id)] = str(source_id)
    return headers["poi_id"], created


def _ensure_survey_poi_id_column(ws) -> bool:
    """Sisipkan poi_id sesudah survei_id dan geser validasi/kolom tanpa kehilangan data."""
    headers = {str(cell.value): cell.column for cell in ws[1] if cell.value}
    if "poi_id" in headers:
        return False

    insert_at = 2
    old_widths = {
        column_index_from_string(key): dimension.width
        for key, dimension in ws.column_dimensions.items()
        if key and dimension.width is not None
    }
    ws.insert_cols(insert_at, 1)

    for dv in ws.data_validations.dataValidation:
        shifted = []
        for cell_range in dv.sqref.ranges:
            min_col = cell_range.min_col + (1 if cell_range.min_col >= insert_at else 0)
            max_col = cell_range.max_col + (1 if cell_range.max_col >= insert_at else 0)
            shifted.append(
                f"{get_column_letter(min_col)}{cell_range.min_row}:"
                f"{get_column_letter(max_col)}{cell_range.max_row}"
            )
        dv.sqref = " ".join(shifted)

    for key in list(ws.column_dimensions):
        del ws.column_dimensions[key]
    for old_col, width in old_widths.items():
        new_col = old_col + (1 if old_col >= insert_at else 0)
        ws.column_dimensions[get_column_letter(new_col)].width = width
    ws.column_dimensions["B"].width = 16

    header = ws.cell(1, insert_at, "poi_id")
    header._style = copy(ws.cell(1, 1)._style)
    header.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    ws.freeze_panes = "D2"
    return True


def _add_input_validations(ws, header_columns: dict[str, int]) -> int:
    """Tambahkan validasi angka/tanggal tanpa menggandakan dropdown yang sudah ada."""
    last_row = max(ws.max_row, 717)
    existing = [str(dv.sqref) for dv in ws.data_validations.dataValidation]

    def covered(column: str) -> bool:
        return any(f"{column}2:" in ranges or f"{column}2:{column}" in ranges for ranges in existing)

    def add(dv: DataValidation, column: str) -> None:
        if covered(column):
            return
        ws.add_data_validation(dv)
        dv.add(f"{column}2:{column}{last_row}")
        existing.append(f"{column}2:{column}{last_row}")

    binary_choices = {
        "indoor": ["ada", "tidak ada"],
        "outdoor": ["ada", "tidak ada"],
        "wifi": ["punya", "tidak punya"],
        "colokan_listrik": ["punya", "tidak punya"],
        "mushola": ["ada", "tidak ada"],
        "toilet": ["ada", "tidak ada"],
        "smoking_area": ["ada", "tidak ada"],
        "ruang_meeting": ["ada", "tidak ada"],
        "mesin_espresso": ["punya", "tidak punya"],
    }
    for field, choices in binary_choices.items():
        if field not in header_columns:
            continue
        column = get_column_letter(header_columns[field])
        formula = '"' + ",".join(choices) + '"'
        matching = [dv for dv in ws.data_validations.dataValidation if f"{column}2:" in str(dv.sqref)]
        if matching:
            for dv in matching:
                if dv.type == "list":
                    dv.formula1 = formula
            continue
        validation = DataValidation(
            type="list",
            formula1=formula,
            allow_blank=True,
            showErrorMessage=True,
            errorTitle="Pilihan tidak valid",
            error="Pilih salah satu opsi dropdown.",
        )
        add(validation, column)

    date_col = get_column_letter(header_columns["tanggal_kunjungan"])
    date_validation = DataValidation(
        type="date",
        operator="between",
        formula1="DATE(2000,1,1)",
        formula2="DATE(2035,12,31)",
        allow_blank=True,
        showErrorMessage=True,
        errorTitle="Tanggal tidak valid",
        error="Masukkan tanggal kunjungan yang valid.",
        showInputMessage=True,
        promptTitle="Tanggal kunjungan",
        prompt="Pilih/isi tanggal kunjungan; format tampilan YYYY-MM-DD.",
    )
    add(date_validation, date_col)
    for row in range(2, last_row + 1):
        ws.cell(row, header_columns["tanggal_kunjungan"]).number_format = "yyyy-mm-dd"

    numeric_limits = {
        "harga_americano": 2_000_000,
        "harga_kopi_susu": 2_000_000,
        "harga_latte": 2_000_000,
        "harga_menu_min": 2_000_000,
        "harga_menu_max": 2_000_000,
        "kapasitas_kursi": 10_000,
        "jumlah_staf": 10_000,
        "keramaian_30menit": 10_000,
    }
    for field, maximum in numeric_limits.items():
        column = get_column_letter(header_columns[field])
        validation = DataValidation(
            type="whole",
            operator="between",
            formula1="0",
            formula2=str(maximum),
            allow_blank=True,
            showErrorMessage=True,
            errorTitle="Angka tidak valid",
            error=f"Masukkan angka 0 sampai {maximum:,}.",
            showInputMessage=True,
            promptTitle=field,
            prompt="Isi angka saja; harga dalam Rupiah tanpa titik/Rp.",
        )
        add(validation, column)
        for row in range(2, last_row + 1):
            ws.cell(row, header_columns[field]).number_format = "#,##0"

    if "gmaps_status_buka" in header_columns:
        column = get_column_letter(header_columns["gmaps_status_buka"])
        status_validation = DataValidation(
            type="list",
            formula1='"buka,tutup,segera_tutup,sementara_tutup,lainnya"',
            allow_blank=True,
            showErrorMessage=True,
            errorTitle="Status tidak valid",
            error="Pilih salah satu status Google Maps.",
        )
        add(status_validation, column)

    if "gmaps_rating" in header_columns:
        column = get_column_letter(header_columns["gmaps_rating"])
        rating_validation = DataValidation(
            type="decimal",
            operator="between",
            formula1="0",
            formula2="5",
            allow_blank=True,
            showErrorMessage=True,
            errorTitle="Rating tidak valid",
            error="Rating Maps harus berada pada rentang 0 sampai 5.",
        )
        add(rating_validation, column)
        for row in range(2, last_row + 1):
            ws.cell(row, header_columns["gmaps_rating"]).number_format = "0.0"

    if "gmaps_review_count" in header_columns:
        column = get_column_letter(header_columns["gmaps_review_count"])
        count_validation = DataValidation(
            type="whole",
            operator="between",
            formula1="0",
            formula2="100000000",
            allow_blank=True,
            showErrorMessage=True,
            errorTitle="Jumlah ulasan tidak valid",
            error="Jumlah ulasan harus angka bulat nol atau lebih.",
        )
        add(count_validation, column)
        for row in range(2, last_row + 1):
            ws.cell(row, header_columns["gmaps_review_count"]).number_format = "#,##0"
    return len(ws.data_validations.dataValidation)


def _add_suggested_dropdowns(wb, ws, header_columns: dict[str, int]) -> None:
    """Dropdown saran untuk kolom multi-isian; teks bebas tetap diperbolehkan."""
    if "Daftar" not in wb.sheetnames:
        return
    choices = wb["Daftar"]
    groups = [
        (
            "metode_seduh",
            "DataFnBMetodeSeduh",
            "metode_seduh (opsi)",
            ["Espresso", "V60", "Kalita Wave", "French press", "AeroPress", "Syphon", "Mokapot", "Tubruk", "Cold brew", "Manual brew lain", "Tidak tahu"],
            "Metode seduh umum",
        ),
        (
            "biji_kopi",
            "DataFnBBijiKopi",
            "biji_kopi (opsi)",
            ["Arabika", "Robusta", "Liberika", "Blend/campuran", "Single origin", "Biji lokal Ijen/Banyuwangi", "Lainnya", "Tidak tahu"],
            "Contoh jenis/informasi biji; boleh diganti nama origin/roaster",
        ),
        (
            "segmen_pengunjung",
            "DataFnBSegmen",
            "segmen_pengunjung (contoh)",
            ["pelajar", "mahasiswa", "pekerja remote", "keluarga", "wisatawan", "nongkrong", "komunitas"],
            "Segmen pengunjung; beberapa nilai bisa digabung dengan ;",
        ),
        (
            "speciality_tags",
            "DataFnBSpecialityTags",
            "speciality_tags",
            None,
            "Daftar tag; beberapa nilai bisa digabung dengan ;",
        ),
    ]

    def list_range(label: str, values: list[str] | None, description: str) -> tuple[int, int]:
        matched = [
            row
            for row in range(2, choices.max_row + 1)
            if choices.cell(row, 1).value == label and choices.cell(row, 2).value
        ]
        existing = {str(choices.cell(row, 2).value): row for row in matched}
        if values is not None and (not all(value in existing for value in values) or len(matched) != len(values)):
            start = choices.max_row + 2
            for offset, value in enumerate(values):
                row = start + offset
                choices.cell(row, 1, label)
                choices.cell(row, 2, value)
                choices.cell(row, 3, description)
            return start, start + len(values) - 1
        if not matched:
            raise ValueError(f"Daftar pilihan {label!r} tidak ditemukan pada sheet Daftar")
        rows = sorted(existing.values())
        if rows != list(range(rows[0], rows[0] + len(rows))):
            raise ValueError(f"Daftar pilihan {label!r} harus berurutan pada sheet Daftar")
        return rows[0], rows[-1]

    last_row = max(ws.max_row, 717)
    existing_ranges = [str(dv.sqref) for dv in ws.data_validations.dataValidation]
    for field, defined_name, list_label, values, description in groups:
        if field not in header_columns:
            continue
        start_row, end_row = list_range(list_label, values, description)
        if defined_name in wb.defined_names:
            del wb.defined_names[defined_name]
        wb.defined_names.add(
            DefinedName(
                defined_name,
                attr_text=f"'{choices.title}'!$B${start_row}:$B${end_row}",
            )
        )
        column = get_column_letter(header_columns[field])
        if any(f"{column}2:" in ranges for ranges in existing_ranges):
            continue
        validation = DataValidation(
            type="list",
            formula1=f"={defined_name}",
            allow_blank=True,
            showErrorMessage=False,
            showInputMessage=True,
            promptTitle=field,
            prompt="Dropdown sebagai saran satu nilai. Untuk beberapa nilai, pisahkan dengan ;.",
        )
        ws.add_data_validation(validation)
        validation.add(f"{column}2:{column}{last_row}")
        existing_ranges.append(f"{column}2:{column}{last_row}")


def update_workbook(
    workbook_path: Path = DEFAULT_WORKBOOK,
    details_path: Path = DEFAULT_DETAILS,
    output_path: Path = DEFAULT_OUTPUT,
) -> dict[str, int]:
    wb = load_workbook(workbook_path)
    if "Daftar_CoffeeShop" not in wb.sheetnames:
        raise ValueError("Sheet Daftar_CoffeeShop tidak ditemukan")
    ws = wb["Daftar_CoffeeShop"]
    headers = {str(cell.value): cell.column for cell in ws[1] if cell.value}
    if "ID internal" not in headers:
        raise ValueError("Kolom ID internal tidak ditemukan")
    candidate_poi_id_col, candidate_poi_ids_created = _assign_candidate_poi_ids(ws, headers)

    for title, _width in DETAIL_COLUMNS:
        if title not in headers:
            col = ws.max_column + 1
            cell = ws.cell(1, col, title)
            cell.fill = PatternFill("solid", fgColor="1F4E5A")
            cell.font = Font(bold=True, color="FFFFFF")
            cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
            headers[title] = col

    cards = _merge_cards()
    details = _read_details(details_path)
    coverage = {title: 0 for title, _ in DETAIL_COLUMNS}
    coverage["poi_id kandidat dibuat"] = candidate_poi_ids_created

    for row in range(2, ws.max_row + 1):
        sid = ws.cell(row, headers["ID internal"]).value
        if not sid:
            continue
        card = cards.get(str(sid), {})
        record = details.get(str(sid), {})
        detail = record.get("detail") or {}
        all_attributes = list(detail.get("business_attributes") or [])
        menu_labels = list(detail.get("menu_labels") or [])
        if not menu_labels:
            menu_labels = [value for value in all_attributes if str(value).lower().startswith("menu ")]
        business_attributes = [
            value
            for value in all_attributes
            if value not in menu_labels and str(value).lower() != "menu"
        ]
        menu_links = list(detail.get("menu_links") or [])
        if not menu_links:
            menu_links = [
                link
                for link in detail.get("business_links") or []
                if not str(link.get("label", "")).lower().startswith(("situs web:", "website:"))
            ]
        values = {
            "Rating Maps": card.get("rating"),
            "Jumlah ulasan Maps": card.get("review_count"),
            "Status buka di kartu": card.get("status_sumber"),
            "Alamat detail Maps": detail.get("alamat_detail"),
            "Jam buka lengkap (JSON)": _json_cell(detail.get("opening_hours")),
            "Website": detail.get("website"),
            "Label/indikator Menu Maps (JSON)": _json_cell(menu_labels),
            "Tautan menu/pemesanan (JSON)": _json_cell(menu_links),
            "Layanan (JSON)": _json_cell(detail.get("service_options")),
            "Fasilitas/atribut usaha (JSON)": _json_cell(business_attributes),
            "Label harga Maps (JSON; bukan harga menu terverifikasi)": _json_cell(detail.get("price_labels")),
            "Status scraping detail": record.get("detail_status"),
            "Waktu ambil detail (UTC)": record.get("detail_collected_at"),
        }
        for title, value in values.items():
            ws.cell(row, headers[title], value)
            if value not in (None, "", [], {}):
                coverage[title] += 1

    survey_address_filled = 0
    survey_category_filled = 0
    if "Survei" in wb.sheetnames:
        survey_ws = wb["Survei"]
        _ensure_survey_poi_id_column(survey_ws)
        survey_headers = {str(cell.value): cell.column for cell in survey_ws[1] if cell.value}
        for title, width in SURVEY_GMAPS_COLUMNS:
            if title not in survey_headers:
                column = survey_ws.max_column + 1
                cell = survey_ws.cell(1, column, title)
                cell.fill = PatternFill("solid", fgColor="5B6470")
                cell.font = Font(bold=True, color="FFFFFF")
                cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
                survey_headers[title] = column
            survey_ws.column_dimensions[get_column_letter(survey_headers[title])].width = width

        candidate_name_col = headers.get("Nama kandidat")
        candidate_category_col = headers.get("Kategori perkiraan")
        if candidate_name_col and "nama_tempat" in survey_headers:
            by_name: dict[str, list[int]] = {}
            for candidate_row in range(2, ws.max_row + 1):
                candidate_name = ws.cell(candidate_row, candidate_name_col).value
                if candidate_name:
                    by_name.setdefault(str(candidate_name).strip().casefold(), []).append(candidate_row)

            survey_gmaps_coverage = {title: 0 for title, _ in SURVEY_GMAPS_COLUMNS}
            survey_poi_ids_filled = 0
            survey_maps_rows_filled = 0
            for survey_row in range(2, survey_ws.max_row + 1):
                survey_name = survey_ws.cell(survey_row, survey_headers["nama_tempat"]).value
                if not survey_name:
                    continue
                survey_key = str(survey_name).strip().casefold()
                same_row_name = ws.cell(survey_row, candidate_name_col).value if survey_row <= ws.max_row else None
                if same_row_name and str(same_row_name).strip().casefold() == survey_key:
                    candidate_row = survey_row
                else:
                    matches = by_name.get(survey_key, [])
                    # Nama cabang yang sama hanya dipasangkan jika barisnya masih sejajar.
                    if len(matches) != 1:
                        continue
                    candidate_row = matches[0]

                sid = ws.cell(candidate_row, headers["ID internal"]).value
                if not sid:
                    continue
                card = cards.get(str(sid), {})
                detail_record = details.get(str(sid), {})
                detail = detail_record.get("detail") or {}

                address_col = survey_headers.get("area_atau_alamat")
                if address_col and not survey_ws.cell(survey_row, address_col).value:
                    address = detail.get("alamat_detail") or card.get("alamat")
                    if address:
                        survey_ws.cell(survey_row, address_col, address)
                        survey_address_filled += 1

                category_col = survey_headers.get("kategori_perkiraan")
                if category_col and not survey_ws.cell(survey_row, category_col).value and candidate_category_col:
                    category = ws.cell(candidate_row, candidate_category_col).value
                    if category:
                        survey_ws.cell(survey_row, category_col, category)
                        survey_category_filled += 1

                source_url_col = headers.get("URL Maps")
                map_attributes = list(detail.get("business_attributes") or [])
                map_menu_labels = list(detail.get("menu_labels") or [])
                if not map_menu_labels:
                    map_menu_labels = [value for value in map_attributes if str(value).lower().startswith("menu ")]
                map_attributes = [
                    value for value in map_attributes
                    if value not in map_menu_labels and str(value).lower() != "menu"
                ]
                map_menu_links = list(detail.get("menu_links") or [])
                if not map_menu_links:
                    map_menu_links = [
                        link for link in detail.get("business_links") or []
                        if not str(link.get("label", "")).lower().startswith(("situs web:", "website:"))
                    ]
                survey_map_values = {
                    "poi_id": ws.cell(candidate_row, candidate_poi_id_col).value,
                    "gmaps_source_id": sid,
                    "gmaps_kategori_sumber": card.get("kategori_sumber"),
                    "gmaps_rating": card.get("rating"),
                    "gmaps_review_count": card.get("review_count"),
                    "gmaps_status_buka": _normalize_map_status(card.get("status_sumber")),
                    "gmaps_status_detail": card.get("status_sumber"),
                    "gmaps_alamat_detail": detail.get("alamat_detail"),
                    "gmaps_jam_buka_mingguan_json": _json_cell(detail.get("opening_hours")),
                    "gmaps_website": detail.get("website"),
                    "gmaps_menu_labels_json": _json_cell(map_menu_labels),
                    "gmaps_menu_links_json": _json_cell(map_menu_links),
                    "gmaps_layanan_json": _json_cell(detail.get("service_options")),
                    "gmaps_atribut_usaha_json": _json_cell(map_attributes),
                    "gmaps_label_harga_json": _json_cell(detail.get("price_labels")),
                    "gmaps_detail_status": detail_record.get("detail_status"),
                    "gmaps_collected_at": card.get("collected_at"),
                    "gmaps_detail_collected_at": detail_record.get("detail_collected_at"),
                    "gmaps_url": ws.cell(candidate_row, source_url_col).value if source_url_col else card.get("url"),
                    "gmaps_queries_json": _json_cell(card.get("queries")),
                    "gmaps_jadwal_buka_tutup": _format_weekly_hours(detail.get("opening_hours")),
                }
                for title, value in survey_map_values.items():
                    cell = survey_ws.cell(survey_row, survey_headers[title], value)
                    if title in ("gmaps_url", "gmaps_website") and isinstance(value, str) and value.startswith("http"):
                        cell.hyperlink = value
                        cell.style = "Hyperlink"
                    if title == "gmaps_jadwal_buka_tutup":
                        cell.alignment = Alignment(vertical="top", wrap_text=True)
                    if value not in (None, "", [], {}):
                        if title == "poi_id":
                            survey_poi_ids_filled += 1
                        else:
                            survey_gmaps_coverage[title] += 1
                survey_maps_rows_filled += 1

            coverage.update(survey_gmaps_coverage)
            coverage["poi_id survei terisi"] = survey_poi_ids_filled
            coverage["Survei baris terisi data Maps"] = survey_maps_rows_filled

        _add_input_validations(survey_ws, survey_headers)
        _add_suggested_dropdowns(wb, survey_ws, survey_headers)
        validation_count = len(survey_ws.data_validations.dataValidation)
        survey_ws.freeze_panes = "D2"
        survey_ws.auto_filter.ref = f"A1:{get_column_letter(survey_ws.max_column)}{survey_ws.max_row}"
        coverage["Alamat survey dilengkapi dari Maps"] = survey_address_filled
        coverage["Kategori survey dilengkapi"] = survey_category_filled
        coverage["Validasi/dropdown di sheet Survei"] = validation_count

    for title, width in DETAIL_COLUMNS:
        ws.column_dimensions[get_column_letter(headers[title])].width = width
    ws.auto_filter.ref = f"A1:{get_column_letter(ws.max_column)}{ws.max_row}"

    if "Petunjuk" in wb.sheetnames:
        info = wb["Petunjuk"]["B2"]
        info.value = (
            "Nama/alamat/kategori dan kolom gmaps_* adalah kandidat/snapshot Google Maps; "
            "verifikasi sebelum dipakai. Rating Maps terpisah dari rating rasa. Harga aktual, "
            "fasilitas saat kunjungan, tanggal/ID survei, dan observasi lainnya diisi setelah "
            "kunjungan. Dropdown dan validasi angka/tanggal tersedia. Data Maps bersifat "
            "internal; nomor HP dan identitas/konten reviewer tidak dikumpulkan."
        )
        info.alignment = Alignment(vertical="top", wrap_text=True)
        wb["Petunjuk"].row_dimensions[2].height = 72

    output_path.parent.mkdir(parents=True, exist_ok=True)
    wb.save(output_path)
    return coverage


def main(argv: list[str] | None = None) -> int:
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workbook", type=Path, default=DEFAULT_WORKBOOK, help="file sumber; default survei_diisi.xlsx")
    parser.add_argument("--details", type=Path, default=DEFAULT_DETAILS)
    parser.add_argument("--out", type=Path, default=DEFAULT_OUTPUT, help="salinan hasil; tidak menimpa file sumber")
    args = parser.parse_args(argv)
    try:
        coverage = update_workbook(args.workbook, args.details, args.out)
    except (OSError, ValueError) as exc:
        print(f"GAGAL: {exc}", file=sys.stderr)
        return 1
    print(f"Workbook hasil: {args.out}")
    for title, count in coverage.items():
        print(f"  {title}: {count}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

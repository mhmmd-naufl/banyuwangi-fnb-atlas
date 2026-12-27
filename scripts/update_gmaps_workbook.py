"""Gabungkan data kartu & detail Google ke sheet Daftar_CoffeeShop secara lokal.

Semua field hasilnya internal; survei personal (sheet Survei) tidak diisi otomatis.
"""

from __future__ import annotations

import glob
import json
import sys
from pathlib import Path
from typing import Any

from openpyxl import load_workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_WORKBOOK = ROOT / "data" / "reference" / "survei_diisi.xlsx"
DEFAULT_OUTPUT = ROOT / "data" / "reference" / "survei_diisi_detail.xlsx"
DEFAULT_DETAILS = ROOT / "data" / "raw" / "gmaps_details_full.jsonl"
RAW_GLOB = str(ROOT / "data" / "raw" / "gmaps_poi_*.jsonl")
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
        for field in ("rating", "review_count", "status_sumber", "alamat", "url", "kategori_sumber"):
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

    for title, width in DETAIL_COLUMNS:
        ws.column_dimensions[get_column_letter(headers[title])].width = width
    ws.auto_filter.ref = f"A1:{get_column_letter(ws.max_column)}{ws.max_row}"

    if "Petunjuk" in wb.sheetnames:
        info = wb["Petunjuk"]["B2"]
        current = str(info.value or "")
        extra = "Rating Maps dipisah dari rating rasa pribadi. Detail Maps bersifat internal; nomor telepon dan data reviewer tidak dikumpulkan."
        if extra not in current:
            info.value = f"{current} {extra}".strip()
        info.alignment = Alignment(vertical="top", wrap_text=True)
        wb["Petunjuk"].row_dimensions[2].height = 54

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

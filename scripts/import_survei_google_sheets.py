"""Import ekspor Google Sheets ke satu master workbook survei lokal.

Contoh:
    python scripts/import_survei_google_sheets.py --export "C:/Users/.../survei_hp.xlsx"

Impor pertama membuat survei_diisi_lokal.xlsx. Impor berikutnya memperbarui file
itu dan menyimpan satu backup bergilir sebelum menggantinya.
"""

from __future__ import annotations

import argparse
import os
import shutil
import sys
from copy import copy
from datetime import date, datetime
from pathlib import Path
from typing import Any

from openpyxl import load_workbook
from openpyxl.utils import get_column_letter

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from buat_template_survei import KOLOM  # noqa: E402

DEFAULT_WORKBOOK = ROOT / "data" / "reference" / "survei_diisi.xlsx"
DEFAULT_OUTPUT = ROOT / "data" / "reference" / "survei_diisi_lokal.xlsx"
CANDIDATE_SHEET = "Daftar_CoffeeShop"
SURVEY_SHEET = "Survei"
SURVEY_FIELDS = {"survei_id", "poi_id", *(column[0] for column in KOLOM)}
OBSERVATION_FIELDS = SURVEY_FIELDS - {
    "survei_id",
    "poi_id",
    "nama_tempat",
    "area_atau_alamat",
    "kategori_perkiraan",
}


def _headers(ws) -> dict[str, int]:
    return {
        str(cell.value).strip(): cell.column
        for cell in ws[1]
        if cell.value is not None and str(cell.value).strip()
    }


def _text_key(value: Any) -> str:
    if value is None:
        return ""
    return str(value).strip()


def _is_filled(value: Any) -> bool:
    return value is not None and value != ""


def _last_value_row(ws) -> int:
    for row in range(ws.max_row, 0, -1):
        if any(cell.value is not None for cell in ws[row]):
            return row
    return 1


def _extend_row_format_and_validations(ws, row: int) -> None:
    """Salin format baris sebelumnya dan lanjutkan validasi bila perlu."""
    if row > ws.max_row:
        source_row = max(2, row - 1)
        for col in range(1, ws.max_column + 1):
            source = ws.cell(source_row, col)
            target = ws.cell(row, col)
            if source.has_style:
                target._style = copy(source._style)
            if source.number_format:
                target.number_format = source.number_format
            if source.alignment:
                target.alignment = copy(source.alignment)
        if ws.row_dimensions[source_row].height:
            ws.row_dimensions[row].height = ws.row_dimensions[source_row].height

    for validation in ws.data_validations.dataValidation:
        shifted_ranges = []
        changed = False
        for cell_range in validation.sqref.ranges:
            min_col, max_col = cell_range.min_col, cell_range.max_col
            min_row, max_row = cell_range.min_row, cell_range.max_row
            if min_row <= row and max_row == row - 1:
                max_row = row
                changed = True
            shifted_ranges.append(
                f"{get_column_letter(min_col)}{min_row}:"
                f"{get_column_letter(max_col)}{max_row}"
            )
        if changed:
            validation.sqref = " ".join(shifted_ranges)


def _as_datetime(value: Any) -> datetime | None:
    if isinstance(value, datetime):
        return value
    if isinstance(value, date):
        return datetime.combine(value, datetime.min.time())
    if isinstance(value, str) and value.strip():
        try:
            return datetime.fromisoformat(value.strip()[:10])
        except ValueError:
            return None
    return None


def _refresh_candidate_progress(candidate_ws, survey_ws) -> tuple[int, int, int]:
    """Hitung ulang status kunjungan lokal dari log survei berdasarkan poi_id."""
    candidate_headers = _headers(candidate_ws)
    survey_headers = _headers(survey_ws)
    required = {"poi_id", "survei_id", "tanggal_kunjungan"}
    if not required <= survey_headers.keys() or "poi_id" not in candidate_headers:
        return 0, 0, 0

    def ensure_header(name: str) -> int:
        if name in candidate_headers:
            return candidate_headers[name]
        column = candidate_ws.max_column + 1
        cell = candidate_ws.cell(1, column, name)
        if column > 1 and candidate_ws.cell(1, column - 1).has_style:
            cell._style = copy(candidate_ws.cell(1, column - 1)._style)
        candidate_ws.column_dimensions[get_column_letter(column)].width = 20
        candidate_headers[name] = column
        return column

    status_col = ensure_header("status_survei")
    count_col = ensure_header("jumlah_kunjungan")
    latest_col = ensure_header("kunjungan_terakhir")
    counts: dict[str, int] = {}
    latest_dates: dict[str, datetime] = {}
    total_visits = 0

    for row in range(2, survey_ws.max_row + 1):
        survey_id = _text_key(survey_ws.cell(row, survey_headers["survei_id"]).value)
        poi_id = _text_key(survey_ws.cell(row, survey_headers["poi_id"]).value)
        if not survey_id or not poi_id:
            continue
        total_visits += 1
        counts[poi_id] = counts.get(poi_id, 0) + 1
        visit_date = _as_datetime(
            survey_ws.cell(row, survey_headers["tanggal_kunjungan"]).value
        )
        if visit_date and (poi_id not in latest_dates or visit_date > latest_dates[poi_id]):
            latest_dates[poi_id] = visit_date

    total_candidates = 0
    visited_candidates = 0
    for row in range(2, candidate_ws.max_row + 1):
        poi_id = _text_key(candidate_ws.cell(row, candidate_headers["poi_id"]).value)
        if not poi_id:
            continue
        total_candidates += 1
        count = counts.get(poi_id, 0)
        if count:
            visited_candidates += 1
        candidate_ws.cell(
            row, status_col, "sudah dikunjungi" if count else "belum dikunjungi"
        )
        candidate_ws.cell(row, count_col, count)
        latest_cell = candidate_ws.cell(row, latest_col, latest_dates.get(poi_id))
        latest_cell.number_format = "yyyy-mm-dd"

    candidate_ws.auto_filter.ref = (
        f"A1:{get_column_letter(candidate_ws.max_column)}{candidate_ws.max_row}"
    )
    return visited_candidates, total_candidates, total_visits


def import_export(
    export_path: Path,
    workbook_path: Path | None = None,
    output_path: Path | None = None,
    sheet_name: str = SURVEY_SHEET,
) -> dict[str, int | Path | list[str] | None]:
    """Merge survei ke master tetap; kosong tidak menghapus nilai lokal."""
    export_path = export_path.resolve()
    if workbook_path is None:
        workbook_path = DEFAULT_OUTPUT if DEFAULT_OUTPUT.exists() else DEFAULT_WORKBOOK
    workbook_path = workbook_path.resolve()
    if output_path is None:
        output_path = DEFAULT_OUTPUT
    output_path = output_path.resolve()
    backup_path = output_path.with_name(f"{output_path.stem}_backup{output_path.suffix}")
    pending_path = output_path.with_name(f".{output_path.stem}.pending{output_path.suffix}")

    if not export_path.is_file():
        raise FileNotFoundError(f"File ekspor tidak ditemukan: {export_path}")
    if not workbook_path.is_file():
        raise FileNotFoundError(f"Workbook lokal tidak ditemukan: {workbook_path}")
    if output_path == export_path:
        raise ValueError("File hasil tidak boleh sama dengan file ekspor")
    if output_path == DEFAULT_WORKBOOK.resolve():
        raise ValueError("survei_diisi.xlsx adalah sumber asli dan tidak boleh menjadi file hasil")
    if pending_path.exists():
        raise FileExistsError(
            f"Ada file sementara dari proses sebelumnya: {pending_path}; periksa sebelum menghapusnya"
        )

    source_wb = load_workbook(export_path, read_only=True, data_only=True)
    try:
        if sheet_name not in source_wb.sheetnames:
            raise ValueError(f"Tab {sheet_name!r} tidak ditemukan di file ekspor")
        source_ws = source_wb[sheet_name]
        source_headers = _headers(source_ws)
        missing_keys = {"survei_id", "poi_id"} - source_headers.keys()
        if missing_keys:
            raise ValueError(f"Kolom wajib tidak ada di ekspor: {', '.join(sorted(missing_keys))}")
        source_rows = [
            (row_number, row)
            for row_number, row in enumerate(
                source_ws.iter_rows(min_row=2, values_only=True), start=2
            )
            if any(value is not None and value != "" for value in row)
        ]
    finally:
        source_wb.close()

    wb = load_workbook(workbook_path)
    try:
        if CANDIDATE_SHEET not in wb.sheetnames or SURVEY_SHEET not in wb.sheetnames:
            raise ValueError(
                f"Workbook lokal harus memiliki tab {CANDIDATE_SHEET!r} dan {SURVEY_SHEET!r}"
            )
        candidate_ws = wb[CANDIDATE_SHEET]
        candidate_headers = _headers(candidate_ws)
        survey_ws = wb[SURVEY_SHEET]
        survey_headers = _headers(survey_ws)
        if "poi_id" not in candidate_headers or not {"poi_id", "survei_id"} <= survey_headers.keys():
            raise ValueError("Kolom poi_id/survei_id tidak lengkap di workbook lokal")

        known_poi_ids = {
            _text_key(candidate_ws.cell(row, candidate_headers["poi_id"]).value)
            for row in range(2, candidate_ws.max_row + 1)
            if _is_filled(candidate_ws.cell(row, candidate_headers["poi_id"]).value)
        }
        if not known_poi_ids:
            raise ValueError("Tidak ada poi_id pada daftar kandidat lokal")

        field_columns = {
            field: survey_headers[field]
            for field in SURVEY_FIELDS
            if field in survey_headers
        }
        incoming_columns = {
            field: source_headers[field]
            for field in SURVEY_FIELDS
            if field in source_headers and field in field_columns
        }
        missing_import_keys = {"survei_id", "poi_id"} - incoming_columns.keys()
        if missing_import_keys:
            raise ValueError(
                f"Kolom wajib tidak cocok dengan workbook lokal: {', '.join(sorted(missing_import_keys))}"
            )
        ignored_columns = sorted(
            field
            for field in source_headers
            if field not in SURVEY_FIELDS and not field.startswith("gmaps_")
        )

        local_by_survey_id: dict[str, int] = {}
        placeholders: dict[str, list[int]] = {}
        for row_number in range(2, survey_ws.max_row + 1):
            survey_id = _text_key(survey_ws.cell(row_number, survey_headers["survei_id"]).value)
            poi_id = _text_key(survey_ws.cell(row_number, survey_headers["poi_id"]).value)
            if survey_id:
                if survey_id in local_by_survey_id:
                    raise ValueError(f"survei_id duplikat di workbook lokal: {survey_id}")
                local_by_survey_id[survey_id] = row_number
            elif poi_id:
                has_observations = any(
                    _is_filled(survey_ws.cell(row_number, survey_headers[field]).value)
                    for field in OBSERVATION_FIELDS
                    if field in survey_headers
                )
                if not has_observations:
                    placeholders.setdefault(poi_id, []).append(row_number)

        seen_in_export: set[str] = set()
        imported = updated = skipped = 0
        append_row = _last_value_row(survey_ws) + 1

        for source_row_number, source_row in source_rows:
            values = {
                field: source_row[column - 1]
                for field, column in incoming_columns.items()
            }
            survey_id = _text_key(values.get("survei_id"))
            poi_id = _text_key(values.get("poi_id"))
            observation_present = any(
                _is_filled(values.get(field)) for field in OBSERVATION_FIELDS
            )

            if not survey_id:
                if observation_present:
                    raise ValueError(
                        f"Baris {source_row_number}: ada isian kunjungan tetapi survei_id kosong"
                    )
                skipped += 1
                continue
            if not poi_id:
                raise ValueError(f"Baris {source_row_number}: poi_id kosong untuk {survey_id}")
            if poi_id not in known_poi_ids:
                raise ValueError(
                    f"Baris {source_row_number}: poi_id {poi_id!r} tidak ada di daftar kandidat lokal"
                )
            if survey_id in seen_in_export:
                raise ValueError(f"survei_id {survey_id!r} muncul lebih dari sekali di ekspor")
            seen_in_export.add(survey_id)

            if survey_id in local_by_survey_id:
                target_row = local_by_survey_id[survey_id]
                existing_poi_id = _text_key(
                    survey_ws.cell(target_row, survey_headers["poi_id"]).value
                )
                if existing_poi_id != poi_id:
                    raise ValueError(
                        f"survei_id {survey_id!r} sudah terhubung ke poi_id berbeda di lokal"
                    )
                updated += 1
            else:
                available = placeholders.get(poi_id, [])
                if available:
                    target_row = available.pop(0)
                else:
                    target_row = append_row
                    _extend_row_format_and_validations(survey_ws, target_row)
                    append_row += 1
                local_by_survey_id[survey_id] = target_row
                imported += 1

            for field, value in values.items():
                if field in {"survei_id", "poi_id"} or not _is_filled(value):
                    continue
                if field not in survey_headers:
                    continue
                survey_ws.cell(target_row, survey_headers[field], value)
            survey_ws.cell(target_row, survey_headers["survei_id"], survey_id)
            survey_ws.cell(target_row, survey_headers["poi_id"], poi_id)

        visited_candidates, total_candidates, total_visits = _refresh_candidate_progress(
            candidate_ws, survey_ws
        )
        output_path.parent.mkdir(parents=True, exist_ok=True)
        try:
            wb.save(pending_path)
        except Exception:
            pending_path.unlink(missing_ok=True)
            raise
    finally:
        wb.close()

    backup_created = False
    try:
        if output_path.exists():
            if backup_path in {export_path, workbook_path}:
                raise ValueError("File backup bertabrakan dengan file ekspor atau workbook sumber")
            shutil.copy2(output_path, backup_path)
            backup_created = True
        os.replace(pending_path, output_path)
    except Exception:
        pending_path.unlink(missing_ok=True)
        raise

    return {
        "imported": imported,
        "updated": updated,
        "skipped": skipped,
        "visited_candidates": visited_candidates,
        "total_candidates": total_candidates,
        "total_visits": total_visits,
        "ignored_columns": ignored_columns,
        "output_path": output_path,
        "backup_path": backup_path if backup_created else None,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--export", required=True, type=Path, help="ekspor Google Sheets (.xlsx)")
    parser.add_argument(
        "--workbook",
        type=Path,
        help="workbook lokal sumber; default memakai survei_diisi_lokal.xlsx jika sudah ada",
    )
    parser.add_argument(
        "--out",
        type=Path,
        help=f"master hasil lokal (default: {DEFAULT_OUTPUT.name})",
    )
    parser.add_argument("--sheet", default=SURVEY_SHEET, help="nama tab survei di ekspor (default: Survei)")
    args = parser.parse_args(argv)

    try:
        result = import_export(args.export, args.workbook, args.out, args.sheet)
    except (OSError, ValueError) as exc:
        print(f"GAGAL: {exc}", file=sys.stderr)
        return 1

    print(f"Survei baru: {result['imported']}")
    print(f"Survei diperbarui: {result['updated']}")
    print(f"Baris non-kunjungan dilewati: {result['skipped']}")
    print(
        f"Progres tempat: {result['visited_candidates']} dari "
        f"{result['total_candidates']} sudah dikunjungi "
        f"({result['total_visits']} catatan kunjungan)"
    )
    if result["ignored_columns"]:
        print(f"Kolom tambahan diabaikan: {', '.join(result['ignored_columns'])}")
    print("Kolom gmaps_* tidak diimpor.")
    print(f"Master lokal: {result['output_path']}")
    if result["backup_path"]:
        print(f"Backup sebelumnya: {result['backup_path']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

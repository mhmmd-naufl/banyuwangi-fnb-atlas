"""Ambil field profil bisnis publik dari halaman detail Google Maps.

Input default: data/reference/survei_diisi.xlsx, sheet Daftar_CoffeeShop.
Output default: data/raw/gmaps_details.jsonl (internal/diabaikan Git).

Contoh:
    python scripts/collect_gmaps_details.py --limit 5   # uji kecil
    python scripts/collect_gmaps_details.py              # lanjutkan semua yang belum ada

Batas privasi: tidak menyimpan nomor telepon, isi/nama/foto/link reviewer,
atau konten ulasan. Tidak login, tidak melewati CAPTCHA/blokir. Jeda minimal 2 dtk.
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from datafnb.collect.gmaps_details import JS_EXTRACT_DETAIL, parse_detail_snapshot  # noqa: E402
from datafnb.config import RAW_DIR  # noqa: E402

DEFAULT_INPUT = ROOT / "data" / "reference" / "survei_diisi.xlsx"
DEFAULT_OUTPUT = RAW_DIR / "gmaps_details_full.jsonl"


def _load_candidates(path: Path) -> list[dict[str, str]]:
    try:
        from openpyxl import load_workbook
    except ImportError as exc:
        raise RuntimeError("Template .xlsx perlu openpyxl: python -m pip install openpyxl") from exc

    wb = load_workbook(path, read_only=True, data_only=True)
    if "Daftar_CoffeeShop" not in wb.sheetnames:
        raise RuntimeError(f"Sheet Daftar_CoffeeShop tidak ditemukan di {path}")
    ws = wb["Daftar_CoffeeShop"]
    headers = {str(cell.value): cell.column for cell in ws[1] if cell.value}
    required = ("Nama kandidat", "URL Maps", "ID internal")
    missing = [name for name in required if name not in headers]
    if missing:
        raise RuntimeError(f"Kolom kandidat hilang: {', '.join(missing)}")

    records: list[dict[str, str]] = []
    for row in ws.iter_rows(min_row=2, values_only=True):
        name = row[headers["Nama kandidat"] - 1]
        url = row[headers["URL Maps"] - 1]
        source_id = row[headers["ID internal"] - 1]
        if name and url and source_id:
            records.append({"name": str(name), "url": str(url), "source_id": str(source_id)})
    wb.close()
    return records


def _load_done(path: Path) -> set[str]:
    done: set[str] = set()
    if not path.exists():
        return done
    with path.open(encoding="utf-8") as fh:
        for line in fh:
            try:
                item = json.loads(line)
            except json.JSONDecodeError:
                continue
            if item.get("source_id") and item.get("detail_status") in ("ok", "unavailable"):
                done.add(item["source_id"])
    return done


def _now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def collect(
    *,
    input_path: Path,
    output_path: Path,
    limit: int = 0,
    delay: float = 2.5,
    page_wait: float = 1.5,
    headless: bool = True,
    browser_channel: str = "auto",
) -> tuple[int, bool]:
    from playwright.sync_api import Error as PlaywrightError
    from playwright.sync_api import sync_playwright

    candidates = _load_candidates(input_path)
    done = _load_done(output_path)
    todo = [row for row in candidates if row["source_id"] not in done]
    if limit:
        todo = todo[:limit]
    output_path.parent.mkdir(parents=True, exist_ok=True)

    channels = {"auto": ["msedge", "chrome"], "msedge": ["msedge"], "chrome": ["chrome"]}
    selected_channels = channels.get(browser_channel, [browser_channel])
    collected = 0
    blocked = False

    with sync_playwright() as pw:
        browser = None
        last_error: Exception | None = None
        for channel in selected_channels:
            try:
                browser = pw.chromium.launch(
                    channel=channel,
                    headless=headless,
                    args=["--lang=id-ID"],
                )
                print(f"[browser] {channel} (headless={headless})", file=sys.stderr)
                break
            except PlaywrightError as exc:
                last_error = exc
        if browser is None:
            raise RuntimeError(f"Tidak bisa membuka Edge/Chrome: {last_error}")

        context = browser.new_context(locale="id-ID", viewport={"width": 1366, "height": 900})
        page = context.new_page()
        try:
            with output_path.open("a", encoding="utf-8") as out:
                for index, candidate in enumerate(todo, start=1):
                    if index > 1:
                        page.wait_for_timeout(int(delay * 1000))
                    record: dict[str, Any] = {
                        "source": "gmaps",
                        "source_id": candidate["source_id"],
                        "name_from_list": candidate["name"],
                        "url": candidate["url"],
                        "detail_collected_at": _now(),
                    }
                    try:
                        page.goto(candidate["url"], wait_until="domcontentloaded", timeout=45_000)
                        page.wait_for_timeout(int(page_wait * 1000))
                        snapshot = page.evaluate(JS_EXTRACT_DETAIL) or {}
                        details = parse_detail_snapshot(snapshot)
                        if details["captcha"]:
                            record["detail_status"] = "captcha"
                            record["detail"] = details
                            blocked = True
                        elif details["unavailable"]:
                            record["detail_status"] = "unavailable"
                            record["detail"] = details
                        else:
                            record["detail_status"] = "ok"
                            record["detail"] = details
                    except Exception as exc:
                        # Simpan tipe error saja; jangan log konten halaman atau data kontak.
                        record["detail_status"] = "error"
                        record["error_type"] = type(exc).__name__

                    out.write(json.dumps(record, ensure_ascii=False) + "\n")
                    out.flush()
                    collected += 1
                    if collected == 1 or collected % 25 == 0 or blocked:
                        print(
                            f"[detail] {collected}/{len(todo)} sesi ini; "
                            f"{len(done) + collected}/{len(candidates)} total sudah dicoba; "
                            f"status={record['detail_status']}",
                            file=sys.stderr,
                        )
                    if blocked:
                        print("[stop] CAPTCHA/batas terdeteksi; tidak dicoba dilewati.", file=sys.stderr)
                        break
        finally:
            context.close()
            browser.close()

    return collected, blocked


def main(argv: list[str] | None = None) -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--input", type=Path, default=DEFAULT_INPUT, help="workbook kandidat .xlsx")
    parser.add_argument("--out", type=Path, default=DEFAULT_OUTPUT, help="output JSONL internal/resumable")
    parser.add_argument("--limit", type=int, default=0, help="maksimum halaman di run ini; 0 = semua sisanya")
    parser.add_argument("--delay", type=float, default=2.5, help="jeda antar halaman; minimal 2 detik")
    parser.add_argument("--page-wait", type=float, default=1.5, help="waktu render setelah buka halaman")
    parser.add_argument("--headful", action="store_true", help="tampilkan browser untuk pemeriksaan manual")
    parser.add_argument("--browser", choices=["auto", "msedge", "chrome"], default="auto")
    args = parser.parse_args(argv)

    if args.delay < 2:
        parser.error("--delay minimal 2 detik")
    if args.limit < 0 or args.page_wait < 0:
        parser.error("--limit dan --page-wait tidak boleh negatif")

    try:
        count, blocked = collect(
            input_path=args.input,
            output_path=args.out,
            limit=args.limit,
            delay=args.delay,
            page_wait=args.page_wait,
            headless=not args.headful,
            browser_channel=args.browser,
        )
    except (RuntimeError, OSError) as exc:
        print(f"GAGAL: {exc}", file=sys.stderr)
        return 1

    print(f"Selesai: {count} halaman diproses; hasil di {args.out}")
    return 2 if blocked else 0


if __name__ == "__main__":
    raise SystemExit(main())

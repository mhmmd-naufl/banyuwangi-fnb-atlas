"""Mesin scraping Google Maps untuk POI FnB Banyuwangi Kota (data T1 — internal).

Contoh:
    python scripts/collect_gmaps.py --dry-run
    python scripts/collect_gmaps.py --queries "coffee shop" --limit 20 --out data/raw/gmaps_uji.jsonl
    python scripts/collect_gmaps.py                      # semua query di config/queries.toml
    python scripts/collect_gmaps.py --headful            # browser kelihatan (kalau kena captcha)

Catatan:
- Butuh paket `playwright` (sudah di requirements.txt) + Chrome/Edge terpasang.
- Hasil = lapis INTERNAL (docs/03-sumber-data.md): jangan commit / publikasikan mentah.
- Jeda sopan: 2 dtk antar-scroll, 4 dtk antar-query. Jangan naikkan tanpa alasan.
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from datafnb.collect import gmaps  # noqa: E402
from datafnb.config import RAW_DIR, bbox, load_queries  # noqa: E402


def main(argv: list[str] | None = None) -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument(
        "--queries",
        default=None,
        help="daftar kata kunci dipisah koma (default: semua dari config/queries.toml)",
    )
    parser.add_argument(
        "--limit",
        type=int,
        default=0,
        help="batas hasil unik per kata kunci (0 = semua yang ditampilkan Google)",
    )
    parser.add_argument("--zoom", type=int, default=13, help="zoom peta (default 13)")
    parser.add_argument(
        "--out",
        type=Path,
        default=None,
        help="path output JSONL (default: data/raw/gmaps_poi_YYYYMMDD_HHMM.jsonl)",
    )
    parser.add_argument(
        "--headful",
        action="store_true",
        help="jalankan browser kelihatan (untuk cek manual / lewati captcha sendiri)",
    )
    parser.add_argument(
        "--browser",
        choices=["auto", "msedge", "chrome"],
        default="auto",
        help="browser yang dipakai (default: auto = Edge lalu Chrome)",
    )
    parser.add_argument(
        "--scroll-pause",
        type=float,
        default=2.0,
        help="jeda antar-scroll dalam detik (default 2.0)",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="cetak URL pencarian untuk tiap query tanpa membuka browser",
    )
    args = parser.parse_args(argv)

    queries = (
        [q.strip() for q in args.queries.split(",") if q.strip()]
        if args.queries
        else load_queries()
    )
    if not queries:
        print("ERROR: tidak ada query. Isi config/queries.toml atau pakai --queries.")
        return 1

    south, west, north, east = bbox()
    center = ((south + north) / 2, (west + east) / 2)

    if args.dry_run:
        for query in queries:
            print(gmaps.build_search_url(query, center[0], center[1], args.zoom))
        return 0

    try:
        import playwright  # noqa: F401
    except ImportError:
        print(
            "ERROR: paket playwright belum terpasang.\n"
            "Jalankan: python -m pip install playwright\n"
            "(Chrome/Edge yang sudah ada di komputer dipakai otomatis; tidak perlu unduh browser)."
        )
        return 1

    stamp = datetime.now().strftime("%Y%m%d_%H%M")
    out_path = args.out or (RAW_DIR / f"gmaps_poi_{stamp}.jsonl")

    try:
        records = gmaps.run_scrape(
            queries,
            center=center,
            zoom=args.zoom,
            limit_per_query=args.limit,
            headless=not args.headful,
            channel=args.browser,
            scroll_pause=args.scroll_pause,
        )
    except RuntimeError as exc:
        print(f"GAGAL: {exc}", file=sys.stderr)
        return 1

    out_path.parent.mkdir(parents=True, exist_ok=True)
    with out_path.open("w", encoding="utf-8") as fh:
        for record in records:
            fh.write(json.dumps(record, ensure_ascii=False) + "\n")

    print(f"{len(records)} POI unik ditulis ke {out_path}")
    if not records:
        print(
            "Tidak ada hasil. Coba: jalankan dengan --headful untuk melihat apakah Google "
            "menampilkan captcha, atau cek koneksi internet."
        )
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

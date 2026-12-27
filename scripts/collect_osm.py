"""Ambil POI FnB dari OpenStreetMap (Overpass API) untuk bbox di config/area.toml.

Contoh:
    python scripts/collect_osm.py --dry-run
    python scripts/collect_osm.py
    python scripts/collect_osm.py --out data/raw/osm_poi_20261227.jsonl

Data (c) kontributor OpenStreetMap, ODbL.
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from datafnb.collect import osm  # noqa: E402
from datafnb.config import RAW_DIR, bbox  # noqa: E402


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="cetak query Overpass tanpa memanggil jaringan",
    )
    parser.add_argument(
        "--out",
        type=Path,
        default=None,
        help="path output JSONL (default: data/raw/osm_poi_YYYYMMDD.jsonl)",
    )
    args = parser.parse_args(argv)

    area_bbox = bbox()
    if args.dry_run:
        print(osm.build_query(area_bbox))
        return 0

    out_path = args.out or (RAW_DIR / f"osm_poi_{date.today().isoformat()}.jsonl")
    try:
        records = osm.collect(area_bbox)
    except RuntimeError as exc:
        print(f"GAGAL: {exc}", file=sys.stderr)
        return 1

    out_path.parent.mkdir(parents=True, exist_ok=True)
    with out_path.open("w", encoding="utf-8") as fh:
        for record in records:
            fh.write(json.dumps(record, ensure_ascii=False) + "\n")
    print(f"{len(records)} POI ditulis ke {out_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

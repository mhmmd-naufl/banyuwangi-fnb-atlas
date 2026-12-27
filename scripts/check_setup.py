"""Smoke test: cek Python, config, folder data, dan dependensi opsional."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from datafnb.collect.osm import build_query  # noqa: E402
from datafnb.config import bbox, kategori_fokus, load_area, load_kategori  # noqa: E402


def main() -> int:
    if sys.version_info < (3, 11):
        print("ERROR: butuh Python 3.11+ (modul tomllib).")
        return 1

    area = load_area()
    kategori = load_kategori()
    semua_kategori = list(kategori["kategori"])
    fokus = kategori_fokus()

    print(f"Python          : {sys.version.split()[0]}")
    print(f"Proyek          : {ROOT}")
    print(f"Wilayah         : {area['scope']['nama']} (fase {area['scope']['fase']})")
    print(
        "Kecamatan       : "
        f"{len(area['kecamatan'])} -> "
        + ", ".join(f"{k['nama']} ({k['tier']})" for k in area["kecamatan"])
    )
    jumlah_fokus = sum(len(k.get("fokus", [])) for k in area["kecamatan"])
    print(f"Kelurahan fokus : {jumlah_fokus} tercantum")
    print(f"Kategori        : {len(semua_kategori)} kanonik; fokus = {', '.join(fokus)}")

    error = False
    hilang = [f for f in fokus if f not in semua_kategori]
    if hilang:
        print(f"ERROR: kategori fokus tidak ada di config: {hilang}")
        error = True

    south, west, north, east = bbox()
    print(f"BBox            : south={south} west={west} north={north} east={east}")
    if not (south < north and west < east):
        print("ERROR: urutan bbox terbalik (butuh south < north dan west < east).")
        error = True

    print(f"Query OSM       : {len(build_query(bbox()))} karakter")

    print("Folder data     :")
    for nama in ("raw", "staging", "processed", "reference"):
        folder = ROOT / "data" / nama
        status = "ada" if folder.is_dir() else "BELUM ADA"
        print(f"  data/{nama:<10}: {status}")
        if not folder.is_dir():
            error = True

    opsional = {
        modul: bool(importlib.util.find_spec(modul))
        for modul in ("playwright", "pandas", "folium", "pytest")
    }
    print(
        "Paket opsional  : "
        + ", ".join(f"{m}={'ya' if ada else 'tidak'}" for m, ada in opsional.items())
    )

    if error:
        print("\nSetup BELUM lengkap.")
        return 1
    print("\nSetup OK.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

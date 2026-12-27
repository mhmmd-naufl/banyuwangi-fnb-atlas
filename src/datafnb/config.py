"""Konfigurasi & path proyek. Hanya memakai stdlib (Python 3.11+)."""

from __future__ import annotations

import tomllib
from functools import lru_cache
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
CONFIG_DIR = ROOT / "config"
DATA_DIR = ROOT / "data"
RAW_DIR = DATA_DIR / "raw"
STAGING_DIR = DATA_DIR / "staging"
PROCESSED_DIR = DATA_DIR / "processed"
REFERENCE_DIR = DATA_DIR / "reference"
OUTPUT_DIR = ROOT / "output"


@lru_cache(maxsize=None)
def _load_toml(path: str) -> dict[str, Any]:
    with open(path, "rb") as fh:
        return tomllib.load(fh)


def load_area() -> dict[str, Any]:
    """Isi config/area.toml (ruang lingkup wilayah)."""
    return _load_toml(str(CONFIG_DIR / "area.toml"))


def load_kategori() -> dict[str, Any]:
    """Isi config/kategori.toml (kategori kanonik + sinyal klasifikasi)."""
    return _load_toml(str(CONFIG_DIR / "kategori.toml"))


def bbox() -> tuple[float, float, float, float]:
    """Kotak pembatas wilayah: (south, west, north, east) dalam derajat desimal."""
    b = load_area()["bbox"]
    return float(b["south"]), float(b["west"]), float(b["north"]), float(b["east"])


def kategori_fokus() -> list[str]:
    """Kategori utama fase 1 (urut sesuai config)."""
    return list(load_kategori()["meta"]["fokus"])


def load_queries() -> list[str]:
    """Daftar kata kunci Google Maps dari config/queries.toml."""
    data = _load_toml(str(CONFIG_DIR / "queries.toml"))
    hasil: list[str] = []
    for items in data.get("queries", {}).values():
        hasil.extend(items)
    return hasil


def pastikan_dir() -> None:
    """Buat folder data/output kalau belum ada."""
    for folder in (RAW_DIR, STAGING_DIR, PROCESSED_DIR, REFERENCE_DIR, OUTPUT_DIR):
        folder.mkdir(parents=True, exist_ok=True)

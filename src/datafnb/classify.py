"""Klasifikasi POI ke kategori kanonik berdasarkan sinyal di config/kategori.toml."""

from __future__ import annotations

from typing import Any, Iterable, Mapping

from .config import load_kategori
from .normalize import normalize_name

OTHER = "other_fnb"
_OSM_KEYS = ("amenity", "shop", "cuisine", "craft")


def _collect_signals(
    name: str,
    osm_tags: Mapping[str, str] | None = None,
    google_types: Iterable[str] | None = None,
) -> tuple[str, set[str]]:
    """Kembalikan (nama_normal, sinyal non-nama) seperti 'osm:amenity=cafe'."""
    non_name: set[str] = set()

    for key in _OSM_KEYS:
        value = (osm_tags or {}).get(key)
        if not value:
            continue
        for part in str(value).split(";"):
            part = part.strip().lower()
            if part:
                non_name.add(f"osm:{key}={part}")

    for raw in google_types or []:
        gtype = str(raw).strip().lower().replace(" ", "_")
        if not gtype:
            continue
        non_name.add(f"google:{gtype}")
        if gtype.endswith("_restaurant"):
            non_name.add("google:restaurant")

    return normalize_name(name), non_name


def classify(
    name: str,
    osm_tags: Mapping[str, str] | None = None,
    google_types: Iterable[str] | None = None,
    kategori: dict[str, Any] | None = None,
) -> str:
    """Tentukan kategori kanonik sebuah POI.

    Aturan: sinyal nama bernilai 2, sinyal lain (OSM/Google) bernilai 1.
    Skor tertinggi menang; seri -> kategori yang lebih dulu ditulis di config.
    Tidak ada sinyal cocok -> "other_fnb".
    """
    cfg = kategori or load_kategori()
    name_norm, non_name = _collect_signals(name, osm_tags, google_types)

    best_cat, best_score = OTHER, 0
    for cat, spec in cfg["kategori"].items():
        score = 0
        for signal in spec.get("sinyal", []):
            kind, sep, value = signal.partition(":")
            if not sep:
                continue
            if kind == "nama":
                keyword = normalize_name(value)
                if keyword and keyword in name_norm:
                    score += 2
            elif signal in non_name:
                score += 1
        if score > best_score:
            best_cat, best_score = cat, score
    return best_cat

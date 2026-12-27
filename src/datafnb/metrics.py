"""Metrik ringkas untuk analisis. Fungsi murni supaya mudah dites."""

from __future__ import annotations

from datetime import date, datetime
from statistics import median as _median
from typing import Iterable


def _as_date(value: date | datetime | str) -> date:
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    return date.fromisoformat(str(value)[:10])


def median(values: Iterable[float | int | None]) -> float | None:
    """Median yang mengabaikan nilai kosong; None bila tidak ada data."""
    clean = [float(v) for v in values if v is not None]
    if not clean:
        return None
    return float(_median(clean))


def review_velocity_per_30d(
    count_start: int | None,
    start_date: date | str,
    count_end: int | None,
    end_date: date | str,
) -> float | None:
    """Perubahan jumlah ulasan per 30 hari di antara dua snapshot.

    Positif = ulasan bertambah. None bila data kurang atau rentang tanggal tidak valid.
    """
    if count_start is None or count_end is None:
        return None
    days = (_as_date(end_date) - _as_date(start_date)).days
    if days <= 0:
        return None
    return (count_end - count_start) / days * 30


def price_segment(harga_idr: int | None) -> str | None:
    """Segmen harga minuman / menu andalan (Rupiah)."""
    if harga_idr is None:
        return None
    if harga_idr <= 15000:
        return "ekonomis"
    if harga_idr <= 30000:
        return "menengah"
    return "premium"

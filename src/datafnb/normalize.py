"""Util normalisasi teks & pembuatan ID (stdlib saja)."""

from __future__ import annotations

import hashlib
import re
import unicodedata

_NON_ALNUM = re.compile(r"[^a-z0-9]+")


def normalize_name(name: str | None) -> str:
    """Huruf kecil, tanpa aksen/tanda baca, spasi tunggal.

    Contoh: "Kopi Kita - Banyuwangi" -> "kopi kita banyuwangi"
    """
    text = unicodedata.normalize("NFKD", name or "")
    text = text.encode("ascii", "ignore").decode("ascii").lower()
    text = text.replace("&", " dan ")
    return _NON_ALNUM.sub(" ", text).strip()


def _sha1(payload: str, n: int) -> str:
    return hashlib.sha1(payload.encode("utf-8")).hexdigest()[:n]


def make_poi_id(nama: str, lat: float, lon: float) -> str:
    """ID internal stabil untuk sebuah POI: 'bwi-' + 10 hex.

    Koordinat dibulatkan 4 desimal (~11 m) supaya noise kecil tidak mengubah ID.
    """
    key = f"{normalize_name(nama)}|{lat:.4f}|{lon:.4f}"
    return f"bwi-{_sha1(key, 10)}"


def make_review_id(
    poi_id: str, review_date: str, teks: str, rating: int | None = None
) -> str:
    """ID ulasan anonim (hash dari isi, bukan identitas reviewer)."""
    payload = "|".join(
        [
            poi_id,
            str(review_date)[:10],
            normalize_name(teks),
            "" if rating is None else str(rating),
        ]
    )
    return f"rev-{_sha1(payload, 16)}"

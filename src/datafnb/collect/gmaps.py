"""Collector Google Maps (Playwright) untuk data T1 — LAPIS INTERNAL.

Mengambil daftar POI dari feed pencarian Google Maps: nama, kategori, rating,
jumlah ulasan, alamat, koordinat, status buka, dan URL tempat.

Aturan main (lihat docs/03-sumber-data.md):
- Hasil scraping = lapis internal; jangan pernah commit / publikasikan mentah.
- Pelan: jeda antar-scroll (default 2 dtk) dan antar-query (default 4 dtk).
- Tanpa data pribadi: tidak mengambil nama/akun reviewer.
- Kalau Google membatasi tampilan ("tampilan terbatas") atau minta captcha,
  collector berhenti dan melaporkan; jangan coba bypass.

Contoh pemakaian dari Python:
    from datafnb.collect.gmaps import run_scrape
    records = run_scrape(["coffee shop"], center=(-8.21, 114.35), limit_per_query=20)

Untuk menjalankan tanpa Playwright (mis. tes unit), cukup panggil fungsi
parse_* di bawah — modul ini tidak mengimpor Playwright di level atas.
"""

from __future__ import annotations

import re
import sys
import urllib.parse
from collections.abc import Callable, Iterable
from datetime import datetime, timezone
from hashlib import sha1
from typing import Any

from ..normalize import normalize_name

SEARCH_URL = "https://www.google.com/maps/search/{query}/@{lat},{lon},{zoom}z?hl={hl}"

PLACE_KEY_RE = re.compile(r"!1s(0x[0-9a-f]+:0x[0-9a-f]+)")
PLACE_LAT_RE = re.compile(r"!3d(-?\d+(?:\.\d+)?)")
PLACE_LON_RE = re.compile(r"!4d(-?\d+(?:\.\d+)?)")

RATING_LINE_RE = re.compile(r"^(\d[.,]\d)\(([^)]+)\)$")
RATING_ARIA_RE = re.compile(
    r"([\d.,]+)\s*bintang\s+([\d.,]+(?:\s*(?:rb|jt|k|m))?)\s*ulasan", re.IGNORECASE
)
RATING_ARIA_EN_RE = re.compile(
    r"([\d.,]+)\s*stars?\s+([\d.,]+(?:\s*(?:k|m))?)\s*reviews?", re.IGNORECASE
)
STATUS_RE = re.compile(r"^(Buka|Tutup|Segera|Sementara)\b")
LIMITED_MARKERS = (
    "tampilan terbatas",
    "limited view of google maps",
    "limited view",
)
END_MARKERS = ("akhir daftar", "end of the list")
_SKIP_LINES = {
    "pesan online",
    "pesan antar",
    "ambil di tempat",
    "delivery",
    "dine-in",
    "takeaway",
    "tidak ada ulasan",
    "belum ada ulasan",
    "no reviews",
}

# Karakter ikon font Google Symbols (private use area) + zero-width.
_ICON_RE = re.compile(r"[\ue000-\uf8ff\u200b\u200e\u200f\ufe0f]+")
_NUMBER_RE = re.compile(r"\d+(?:[.,]\d+)?")

# JavaScript yang dieksekusi di halaman: ambil semua kartu hasil + ekor teks feed.
JS_EXTRACT_CARDS = """
() => {
  const feed = document.querySelector('div[role="feed"]');
  if (!feed) return {cards: [], tail: "", ok: false};
  const cards = [];
  for (const card of feed.querySelectorAll(':scope > div')) {
    const a = card.querySelector('a[href*="/maps/place/"]');
    if (!a) continue;
    const ratingEl = card.querySelector('span[role="img"][aria-label]');
    cards.push({
      href: a.getAttribute('href'),
      name: a.getAttribute('aria-label'),
      rating_aria: ratingEl ? ratingEl.getAttribute('aria-label') : null,
      raw: card.innerText,
    });
  }
  return {cards, tail: feed.innerText.slice(-500), ok: true};
}
"""

JS_SCROLL_FEED = """
() => {
  const feed = document.querySelector('div[role="feed"]');
  if (feed) feed.scrollTo(0, feed.scrollHeight);
}
"""

def _wait_for_more_cards(page: Any, previous_count: int, timeout_ms: int) -> bool:
    """Tunggu sampai jumlah kartu bertambah. False bila tidak ada tambahan sampai timeout."""
    try:
        page.wait_for_function(
            "(n) => document.querySelectorAll('div[role=\"feed\"] > div a[href*=\"/maps/place/\"]').length > n",
            arg=previous_count,
            timeout=timeout_ms,
        )
        return True
    except Exception:
        return False


# --------------------------------------------------------------------------- #
# Fungsi parsing murni (tanpa Playwright, mudah dites)
# --------------------------------------------------------------------------- #


def clean_text(text: str | None) -> str:
    """Buang karakter ikon Google Symbols & spasi berlebih."""
    return " ".join(_ICON_RE.sub("", text or "").split())


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def parse_rating(text: str | None) -> float | None:
    """'4,6 bintang' / '4.6' -> 4.6 ; None bila tidak ada."""
    if not text:
        return None
    match = _NUMBER_RE.search(str(text))
    if not match:
        return None
    value = float(match.group(0).replace(",", "."))
    return value if 0.0 <= value <= 5.0 else None


def parse_review_count(text: str | None) -> int | None:
    """'(643)' -> 643 ; '1.234' -> 1234 ; '1,2 rb' -> 1200 ; '2,3 jt' -> 2_300_000."""
    if not text:
        return None
    cleaned = clean_text(str(text)).lower().replace("(", "").replace(")", "").strip()
    match = re.match(r"^([\d.,]+)\s*(rb|ribu|jt|juta|k|m)?\b", cleaned)
    if not match:
        return None
    number, suffix = match.group(1), match.group(2)
    try:
        if suffix in ("rb", "ribu", "k"):
            value = float(number.replace(",", ".")) * 1_000
        elif suffix in ("jt", "juta", "m"):
            value = float(number.replace(",", ".")) * 1_000_000
        else:
            # format Indonesia: titik/koma = pemisah ribuan
            value = float(re.sub(r"[.,]", "", number))
    except ValueError:
        return None
    return int(round(value))


def parse_rating_aria(aria: str | None) -> tuple[float | None, int | None]:
    """'4,6 bintang 643 Ulasan' -> (4.6, 643)."""
    if not aria:
        return None, None
    match = RATING_ARIA_RE.search(aria) or RATING_ARIA_EN_RE.search(aria)
    if not match:
        return parse_rating(aria), None
    return parse_rating(match.group(1)), parse_review_count(match.group(2))


def parse_place_href(href: str | None) -> tuple[str | None, float | None, float | None, str | None]:
    """Ambil (place_key, lat, lon, url_tempat) dari link kartu Google Maps."""
    if not href:
        return None, None, None, None
    key_match = PLACE_KEY_RE.search(href)
    lat_match = PLACE_LAT_RE.search(href)
    lon_match = PLACE_LON_RE.search(href)
    url = href.split("?")[0]
    if key_match:
        key = key_match.group(1)
    else:
        key = "url-" + sha1(url.encode("utf-8")).hexdigest()[:16]
    if lat_match and lon_match:
        return key, float(lat_match.group(1)), float(lon_match.group(1)), url
    return key, None, None, url


def parse_card_text(raw_text: str | None, name: str) -> dict[str, Any]:
    """Parse innerText satu kartu hasil menjadi kategori, alamat, rating, status.

    Contoh baris kartu (hl=id):
        Nama Tempat
        Nama Tempat
        4,6(643)
        Kedai Kopi · Jl. Contoh No. 1
        Buka · Tutup pukul 23.30
    """
    lines = [clean_text(line) for line in (raw_text or "").splitlines()]
    lines = [line for line in lines if line and line not in ("·", "•")]

    norm_name = normalize_name(name)
    while lines and normalize_name(lines[0]) == norm_name:
        lines.pop(0)

    result: dict[str, Any] = {
        "kategori": None,
        "alamat": None,
        "rating": None,
        "review_count": None,
        "status": None,
    }
    for line in lines:
        match = RATING_LINE_RE.match(line)
        if match and result["rating"] is None:
            result["rating"] = parse_rating(match.group(1))
            result["review_count"] = parse_review_count(match.group(2))
            continue
        if STATUS_RE.match(line):
            if result["status"] is None:
                result["status"] = line
            continue
        if line.lower() in _SKIP_LINES:
            continue
        if result["kategori"] is None:
            parts = [part.strip() for part in line.split("·") if part.strip()]
            if parts:
                result["kategori"] = parts[0]
                result["alamat"] = ", ".join(parts[1:]) if len(parts) > 1 else None
    return result


def parse_card(
    card: dict[str, Any], query: str | None = None, collected_at: str | None = None
) -> dict[str, Any] | None:
    """Ubah satu kartu (dict dari JS_EXTRACT_CARDS) menjadi record mentah."""
    name = clean_text(card.get("name") or "")
    href = card.get("href") or ""
    if not name or not href:
        return None

    key, lat, lon, url = parse_place_href(href)
    parsed = parse_card_text(card.get("raw") or "", name)
    rating, reviews = parse_rating_aria(card.get("rating_aria"))
    if rating is None:
        rating = parsed["rating"]
    if reviews is None:
        reviews = parsed["review_count"]

    return {
        "source": "gmaps",
        "source_id": f"gmaps:{key}",
        "collected_at": collected_at or now_iso(),
        "queries": [query] if query else [],
        "name": name,
        "kategori_sumber": parsed["kategori"],
        "rating": rating,
        "review_count": reviews,
        "alamat": parsed["alamat"],
        "status_sumber": parsed["status"],
        "lat": lat,
        "lon": lon,
        "url": url,
    }


def is_limited_view(feed_tail: str | None) -> bool:
    """True bila Google menampilkan batas hasil ('tampilan terbatas')."""
    tail = (feed_tail or "").lower()
    return any(marker in tail for marker in LIMITED_MARKERS)


def is_end_of_results(feed_tail: str | None) -> bool:
    """True bila teks penanda 'akhir daftar' muncul di ekor feed.

    Catatan: pemberitahuan "tampilan terbatas" SELALU ada di dasar feed untuk
    pengguna yang belum login, jadi itu bukan penanda berhenti — berhenti
    ditentukan oleh tidak adanya hasil baru selama beberapa kali scroll.
    """
    tail = (feed_tail or "").lower()
    return any(marker in tail for marker in END_MARKERS)


def build_search_url(query: str, lat: float, lon: float, zoom: int = 13, hl: str = "id") -> str:
    return SEARCH_URL.format(
        query=urllib.parse.quote_plus(query), lat=lat, lon=lon, zoom=zoom, hl=hl
    )


# --------------------------------------------------------------------------- #
# Bagian Playwright
# --------------------------------------------------------------------------- #


def scrape_query(
    page: Any,
    query: str,
    *,
    lat: float,
    lon: float,
    zoom: int = 13,
    hl: str = "id",
    limit: int = 0,
    scroll_pause: float = 2.0,
    first_wait: float = 4.5,
    max_scrolls: int = 60,
    max_idle_scrolls: int = 3,
    log: Callable[[str], None] | None = None,
) -> list[dict[str, Any]]:
    """Scrape satu kata kunci di halaman yang sudah terbuka. Kembalikan list record."""
    log = log or (lambda message: print(message, file=sys.stderr))
    url = build_search_url(query, lat, lon, zoom, hl)

    try:
        page.goto(url, wait_until="domcontentloaded", timeout=60_000)
    except Exception as exc:  # timeout / navigasi gagal
        log(f"[peringatan] gagal membuka halaman untuk query {query!r}: {exc}")
        return []
    page.wait_for_timeout(int(first_wait * 1000))

    state: dict[str, Any] = {}
    for _ in range(3):  # tunggu feed muncul (maks ~7,5 dtk)
        state = page.evaluate(JS_EXTRACT_CARDS) or {}
        if state.get("ok"):
            break
        page.wait_for_timeout(2_500)

    if not state.get("ok"):
        log(
            f"[peringatan] feed hasil tidak ditemukan untuk query {query!r} "
            "(mungkin captcha / halaman berubah). Coba --headful lalu cek browser."
        )
        return []

    collected_at = now_iso()
    seen: dict[str, dict[str, Any]] = {}
    idle = 0
    wait_ms = int(scroll_pause * 1000) + 4_000

    for _ in range(max_scrolls):
        before = len(seen)
        for card in state.get("cards") or []:
            record = parse_card(card, query, collected_at)
            if record and record["source_id"] not in seen:
                seen[record["source_id"]] = record

        if limit and len(seen) >= limit:
            return list(seen.values())[:limit]

        tail = state.get("tail") or ""
        if is_end_of_results(tail):
            break

        idle = idle + 1 if len(seen) == before else 0
        if idle >= max_idle_scrolls:
            break

        card_count = len(state.get("cards") or [])
        page.evaluate(JS_SCROLL_FEED)
        # Tunggu kartu baru muncul; kalau tidak ada juga, hitungan idle naik di putaran berikut.
        _wait_for_more_cards(page, card_count, wait_ms)
        page.wait_for_timeout(900)
        state = page.evaluate(JS_EXTRACT_CARDS) or {}

    return list(seen.values())


def run_scrape(
    queries: Iterable[str],
    *,
    center: tuple[float, float],
    zoom: int = 13,
    limit_per_query: int = 0,
    hl: str = "id",
    headless: bool = True,
    channel: str = "auto",
    scroll_pause: float = 2.0,
    query_pause: float = 4.0,
    first_wait: float = 4.5,
    max_scrolls: int = 60,
    max_idle_scrolls: int = 3,
    log: Callable[[str], None] | None = None,
) -> list[dict[str, Any]]:
    """Jalankan scraping untuk beberapa query; hasil digabung & di-dedupe per source_id."""
    from playwright.sync_api import Error as PlaywrightError
    from playwright.sync_api import sync_playwright

    log = log or (lambda message: print(message, file=sys.stderr))
    candidates = {
        "auto": ["msedge", "chrome"],
        "msedge": ["msedge"],
        "chrome": ["chrome"],
    }.get(channel, [channel])

    with sync_playwright() as pw:
        browser = None
        last_error: Exception | None = None
        for name in candidates:
            try:
                browser = pw.chromium.launch(
                    channel=name, headless=headless, args=[f"--lang={hl}-{hl.upper()}"]
                )
                log(f"[browser] memakai {name} (headless={headless})")
                break
            except PlaywrightError as exc:
                last_error = exc
        if browser is None:
            raise RuntimeError(
                "Tidak bisa membuka browser. Pastikan Chrome/Edge terpasang, atau "
                "jalankan `python -m playwright install chromium`. "
                f"Error: {last_error}"
            )

        try:
            locale = "id-ID" if hl == "id" else hl
            context = browser.new_context(
                locale=locale, viewport={"width": 1366, "height": 900}
            )
            page = context.new_page()

            merged: dict[str, dict[str, Any]] = {}
            for index, query in enumerate(queries):
                if index:
                    page.wait_for_timeout(int(query_pause * 1000))
                log(f"[query] {query!r} ...")
                found = scrape_query(
                    page,
                    query,
                    lat=center[0],
                    lon=center[1],
                    zoom=zoom,
                    hl=hl,
                    limit=limit_per_query,
                    scroll_pause=scroll_pause,
                    first_wait=first_wait,
                    max_scrolls=max_scrolls,
                    max_idle_scrolls=max_idle_scrolls,
                    log=log,
                )
                baru = 0
                for record in found:
                    existing = merged.get(record["source_id"])
                    if existing is None:
                        merged[record["source_id"]] = record
                        baru += 1
                    else:
                        existing["queries"] = sorted(set(existing["queries"]) | {query})
                log(f"        -> {len(found)} hasil, {baru} baru (total unik {len(merged)})")
            return list(merged.values())
        finally:
            browser.close()

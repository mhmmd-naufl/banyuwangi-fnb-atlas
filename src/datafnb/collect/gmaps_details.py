"""Ekstraksi detail bisnis publik yang terstruktur dari halaman Google Maps.

Hanya field profil bisnis yang diizinkan. Tidak membaca/menyimpan nomor telepon,
isi ulasan, nama/foto/link reviewer, atau konten buatan pengguna.
"""

from __future__ import annotations

import re
from typing import Any

from .gmaps import clean_text

WEEKDAYS = {
    "senin": "monday",
    "selasa": "tuesday",
    "rabu": "wednesday",
    "kamis": "thursday",
    "jumat": "friday",
    "sabtu": "saturday",
    "minggu": "sunday",
}

# Selector teks ini sengaja whitelist label profil usaha. Reviewer/content umum tidak cocok.
SAFE_LABEL_RE = re.compile(
    r"^(?:"
    r"alamat:|address:|situs web:|website:|"
    r"menu(?:\s|:|$)|pesan online|pesan antar|reservasi|booking|order|"
    r"jam buka|hours|harga(?:\s|:|$)|price(?:\s|:|$)|"
    r"pilihan layanan|service options|layanan:|services:|"
    r"aksesibilitas|accessibility|akses kursi roda|wheelchair|"
    r"parkir|parking|toilet|wi-?fi|fasilitas|amenities|"
    r"makan di tempat|bawa pulang|dine[ -]?in|take[ -]?out|delivery|"
    r"senin,|selasa,|rabu,|kamis,|jumat(?:\s|,|\()|sabtu,|minggu,"
    r")",
    re.IGNORECASE,
)

WEEKDAY_RE = re.compile(
    r"^(Senin|Selasa|Rabu|Kamis|Jumat|Sabtu|Minggu)(?:\s*\([^)]*\))?,\s*(.*)$",
    re.IGNORECASE,
)
TIME_RANGE_RE = re.compile(r"\d{1,2}[.:]\d{2}\s*(?:hingga|sampai|to|-)\s*\d{1,2}[.:]\d{2}", re.IGNORECASE)

ADDRESS_RE = re.compile(r"^(?:Alamat|Address):\s*(.+)$", re.IGNORECASE)
WEBSITE_RE = re.compile(r"^(?:Situs Web|Website):\s*(.*)$", re.IGNORECASE)
PRICE_RE = re.compile(r"^(?:Harga|Price)(?:\s+untuk)?\s*:?[\s]*(.*)$", re.IGNORECASE)

# Properti layanan bisa berupa label kontrol UI; ambil hanya istilah persis yang dikenal.
SERVICE_LABELS = {
    "makan di tempat",
    "bawa pulang",
    "pesan antar",
    "dine-in",
    "dine in",
    "takeout",
    "take out",
    "delivery",
    "reservasi",
    "reservation",
}


JS_EXTRACT_DETAIL = r"""
() => {
  const safeRe = /^(?:alamat:|address:|situs web:|website:|menu(?:\s|:|$)|pesan online|pesan antar|reservasi|booking|order|jam buka|hours|harga(?:\s|:|$)|price(?:\s|:|$)|pilihan layanan|service options|layanan:|services:|aksesibilitas|accessibility|akses kursi roda|wheelchair|parkir|parking|toilet|wi-?fi|fasilitas|amenities|makan di tempat|bawa pulang|dine[ -]?in|take[ -]?out|delivery|senin,|selasa,|rabu,|kamis,|jumat(?:\s|,|\()|sabtu,|minggu,)/i;
  const labels = [...document.querySelectorAll('[aria-label]')]
    .map(e => (e.getAttribute('aria-label') || '').trim())
    .filter(x => x && safeRe.test(x) && !/(ulasan|reviews?)/i.test(x));
  const linkRe = /^(?:situs web:|website:|menu(?:\s|:|$)|pesan online|pesan antar|reservasi|booking|order)/i;
  const links = [...document.querySelectorAll('a[href]')]
    .map(a => ({label: (a.getAttribute('aria-label') || '').trim(), href: a.href}))
    .filter(x => x.label && linkRe.test(x.label) && /^https?:/i.test(x.href) && !/google\.com\/maps\/contrib\//i.test(x.href));
  const serviceSet = new Set(['makan di tempat','bawa pulang','pesan antar','dine-in','dine in','takeout','take out','delivery','reservasi','reservation']);
  const services = [...document.querySelectorAll('button,[role="button"]')]
    .map(e => (e.innerText || '').trim().replace(/\s+/g,' '))
    .filter(x => serviceSet.has(x.toLowerCase()));
  const title = document.querySelector('h1')?.innerText?.trim() || document.title || '';
  const captcha = Boolean(
    document.querySelector('iframe[src*="captcha" i], input[name*="captcha" i], #captcha') ||
    /unusual traffic|automated queries|verify you are human/i.test(document.body?.innerText || '')
  );
  const unavailable = !document.querySelector('h1') && !captcha;
  return {title, labels: [...new Set(labels)], links, services: [...new Set(services)], captcha, unavailable};
}
"""


def parse_detail_snapshot(snapshot: dict[str, Any] | None) -> dict[str, Any]:
    """Ubah hasil JS whitelist menjadi record detail tanpa menyentuh data reviewer."""
    snapshot = snapshot or {}
    labels = [clean_text(str(value)) for value in (snapshot.get("labels") or []) if value]
    result: dict[str, Any] = {
        "nama_tampilan": clean_text(str(snapshot.get("title") or "")) or None,
        "alamat_detail": None,
        "website": None,
        "opening_hours": {},
        "menu_labels": [],
        "menu_links": [],
        "price_labels": [],
        "service_options": [],
        "business_attributes": [],
        "business_links": [],
        "captcha": bool(snapshot.get("captcha")),
        "unavailable": bool(snapshot.get("unavailable")),
    }

    for label in labels:
        if not SAFE_LABEL_RE.match(label):
            continue
        address_match = ADDRESS_RE.match(label)
        if address_match and not result["alamat_detail"]:
            result["alamat_detail"] = address_match.group(1).strip()
            continue

        weekday_match = WEEKDAY_RE.match(label)
        if weekday_match:
            day_name = weekday_match.group(1).lower()
            hours = weekday_match.group(2).strip()
            hours = re.sub(r",\s*(?:Jam buka dapat berbeda|Salin jam buka).*$", "", hours, flags=re.IGNORECASE)
            if TIME_RANGE_RE.search(hours) or re.search(r"\b(?:tutup|buka 24 jam)\b", hours, re.IGNORECASE):
                result["opening_hours"][WEEKDAYS[day_name]] = hours
            continue

        if "ulasan" in label.lower() or "review" in label.lower():
            continue
        if WEBSITE_RE.match(label):
            continue  # nilai tautan diambil dari href yang lolos whitelist
        if PRICE_RE.match(label):
            result["price_labels"].append(label)
            continue
        low = label.lower()
        if low == "menu":
            continue  # tombol navigasi Google Maps, bukan menu usaha
        if low.startswith("menu "):
            result["menu_labels"].append(label)
            continue
        if any(term in low for term in ("makan di tempat", "bawa pulang", "pesan antar", "dine-in", "dine in", "takeout", "take out", "delivery", "reservasi", "reservation")): 
            result["service_options"].append(label)
        elif any(term in low for term in ("menu", "pesan online", "booking", "order")):
            # Nama kontrol saja; tautan eksternal dicatat terpisah kalau tersedia.
            result["business_attributes"].append(label)
        elif not WEEKDAY_RE.match(label) and not ADDRESS_RE.match(label):
            result["business_attributes"].append(label)

    services = [clean_text(str(x)) for x in (snapshot.get("services") or []) if x]
    result["service_options"] = sorted(set(result["service_options"] + services), key=str.lower)
    result["price_labels"] = sorted(set(result["price_labels"]), key=str.lower)
    result["menu_labels"] = sorted(set(result["menu_labels"]), key=str.lower)
    result["business_attributes"] = sorted(set(result["business_attributes"]), key=str.lower)

    for link in snapshot.get("links") or []:
        label = clean_text(str(link.get("label") or ""))
        href = str(link.get("href") or "").strip()
        if not label or label.lower() == "menu" or not href or not SAFE_LABEL_RE.match(label):
            continue
        # Guard tambahan: jangan pernah simpan nomor telepon atau URL profil reviewer.
        if href.lower().startswith(("tel:", "sms:")) or "google.com/maps/contrib/" in href.lower():
            continue
        result["business_links"].append({"label": label, "url": href})
    result["business_links"] = sorted(
        {(x["label"], x["url"]): x for x in result["business_links"]}.values(),
        key=lambda x: (x["label"].lower(), x["url"].lower()),
    )
    result["website"] = next(
        (
            link["url"]
            for link in result["business_links"]
            if link["label"].lower().startswith(("situs web:", "website:"))
        ),
        None,
    )
    result["menu_links"] = [
        link
        for link in result["business_links"]
        if link["label"].lower().startswith(("menu", "pesan online", "pesan antar", "reservasi", "booking", "order"))
    ]
    result["captcha"] = bool(snapshot.get("captcha"))
    result["unavailable"] = bool(snapshot.get("unavailable"))
    return result

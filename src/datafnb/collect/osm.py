"""Collector OpenStreetMap via Overpass API (gratis, data ODbL).

Data (c) kontributor OpenStreetMap, tersedia di bawah Open Database License (ODbL).
"""

from __future__ import annotations

import json
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from typing import Any

OVERPASS_URL = "https://overpass-api.de/api/interpreter"
USER_AGENT = (
    "DataFnB-research/0.1 (personal research project; "
    "OSM data (c) OpenStreetMap contributors, ODbL)"
)

# Tag OSM yang dianggap usaha FnB.
AMENITY_VALUES = (
    "cafe",
    "restaurant",
    "fast_food",
    "food_court",
    "ice_cream",
    "bar",
    "pub",
    "biergarten",
)
SHOP_VALUES = (
    "coffee",
    "bakery",
    "pastry",
    "confectionery",
    "ice_cream",
    "beverages",
    "tea",
    "deli",
)
CRAFT_VALUES = ("coffee_roaster",)


def build_query(
    bbox: tuple[float, float, float, float], timeout: int = 90
) -> str:
    """Query Overpass QL untuk semua POI FnB di dalam bbox (south, west, north, east)."""
    south, west, north, east = bbox
    area = f"{south},{west},{north},{east}"
    filters = [
        f'nwr["amenity"~"^({"|".join(AMENITY_VALUES)})$"]({area});',
        f'nwr["shop"~"^({"|".join(SHOP_VALUES)})$"]({area});',
        f'nwr["craft"~"^({"|".join(CRAFT_VALUES)})$"]({area});',
    ]
    return "\n".join(
        [f"[out:json][timeout:{timeout}];", "(", *filters, ");", "out center;"]
    )


def fetch_raw(
    bbox: tuple[float, float, float, float],
    *,
    endpoint: str = OVERPASS_URL,
    timeout: int = 120,
    retries: int = 2,
    pause_seconds: float = 5.0,
) -> dict[str, Any]:
    """Panggil Overpass API dengan retry sederhana. Melempar RuntimeError bila gagal."""
    payload = urllib.parse.urlencode({"data": build_query(bbox)}).encode("utf-8")
    headers = {"User-Agent": USER_AGENT, "Accept": "application/json"}
    last_err: Exception | None = None

    for attempt in range(retries + 1):
        request = urllib.request.Request(endpoint, data=payload, headers=headers)
        try:
            with urllib.request.urlopen(request, timeout=timeout) as response:
                return json.loads(response.read().decode("utf-8"))
        except (OSError, json.JSONDecodeError) as exc:  # URLError/HTTPError/timeout
            last_err = exc
            if attempt < retries:
                time.sleep(pause_seconds * (attempt + 1))

    raise RuntimeError(
        f"Overpass gagal setelah {retries + 1} percobaan: {last_err}"
    )


def parse_element(
    element: dict[str, Any], collected_at: str | None = None
) -> dict[str, Any] | None:
    """Ubah satu elemen Overpass menjadi record mentah. None bila tidak lengkap."""
    tags = element.get("tags") or {}
    name = str(tags.get("name", "")).strip()
    if not name:
        return None

    lat, lon = element.get("lat"), element.get("lon")
    if lat is None or lon is None:
        center = element.get("center") or {}
        lat, lon = center.get("lat"), center.get("lon")
    if lat is None or lon is None:
        return None

    etype, eid = element.get("type"), element.get("id")
    return {
        "source": "osm",
        "source_id": f"osm:{etype}/{eid}",
        "collected_at": collected_at
        or datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "name": name,
        "lat": round(float(lat), 7),
        "lon": round(float(lon), 7),
        "tags": dict(tags),
    }


def collect(
    bbox: tuple[float, float, float, float],
    *,
    endpoint: str = OVERPASS_URL,
    timeout: int = 120,
) -> list[dict[str, Any]]:
    """Ambil + parse semua POI FnB di dalam bbox."""
    raw = fetch_raw(bbox, endpoint=endpoint, timeout=timeout)
    collected_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    records = []
    for element in raw.get("elements", []):
        record = parse_element(element, collected_at)
        if record is not None:
            records.append(record)
    return records

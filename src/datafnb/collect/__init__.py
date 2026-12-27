"""Collector sumber data. Setiap modul menulis record mentah bergaya sama:

{
  "source": "osm" | "gplaces" | "survei",
  "source_id": "<id unik di sumber>",
  "collected_at": "<ISO 8601 UTC>",
  "name": "<nama POI>",
  "lat": float, "lon": float,
  ...
}
"""

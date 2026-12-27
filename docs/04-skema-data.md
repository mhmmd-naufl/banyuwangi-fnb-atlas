# 04 — Skema Data & Kamus Data

## Konvensi file

| Lokasi | Pola nama | Isi |
|---|---|---|
| `data/raw/` | `{sumber}_{objek}_{YYYYMMDD}.jsonl` | respons mentah, tidak diubah (mis. `osm_poi_20261227.jsonl`) |
| `data/staging/` | `{objek}_{YYYYMMDD}.csv` | hasil normalisasi awal, sebelum dedupe |
| `data/processed/` | `{tabel}_{YYYYMMDD}.csv` (parquet menyusul) | tabel siap analisis |
| `data/reference/` | nama bebas | data referensi kecil: `golden_set.csv`, batas wilayah |
| `output/` | `peta_poi.html`, `kartu_kawasan_{YYYYMMDD}.csv`, `ringkasan_kawasan.md` | hasil untuk dibaca orang |

Aturan tanggal: `snapshot_date` = tanggal pengamatan (YYYY-MM-DD); `collected_at` = waktu
pengambilan (ISO 8601, UTC). Encoding UTF-8, pemisah koma.

## Tabel

### 1. `poi` — master POI (dimensi)

| Kolom | Tipe | Wajib | Keterangan |
|---|---|---|---|
| `poi_id` | TEXT (PK) | ya | ID internal stabil, `bwi-` + 10 hex (hash dari nama kanonik + koordinat awal) |
| `nama` | TEXT | ya | nama tampilan |
| `nama_normal` | TEXT | ya | hasil `normalize_name()` untuk dedupe |
| `kategori` | TEXT | ya | kategori kanonik (`coffee_shop`, `cafe`, … atau `other_fnb`) |
| `kategori_sumber` | TEXT | tidak | kategori asli dari sumber (tag OSM / tipe Google) |
| `alamat` | TEXT | tidak | alamat bila ada |
| `kecamatan` | TEXT | ya | salah satu dari 5 kecamatan di `config/area.toml` |
| `kelurahan` | TEXT | tidak | kelurahan/desa (hasil spatial join poligon) |
| `lat`, `lon` | REAL | ya | koordinat WGS84 |
| `sumber` | TEXT | ya | daftar sumber dipisah `;` (mis. `osm;gplaces`) |
| `source_ids` | JSON | ya | `{"osm": "osm:node/123", "gplaces": "ChIJ..."}` |
| `status` | TEXT | ya | `active` / `closed` / `unknown` |
| `first_seen` | DATE | ya | tanggal pertama terlihat |
| `last_seen` | DATE | ya | tanggal terakhir terlihat |

Aturan: satu baris = satu lokasi usaha. Cabang berbeda = baris berbeda.

### 2. `poi_snapshot` — metrik per POI per tanggal (fakta)

| Kolom | Tipe | Keterangan |
|---|---|---|
| `poi_id` | TEXT (FK) | ke `poi.poi_id` |
| `snapshot_date` | DATE | tanggal snapshot; PK gabungan (`poi_id`, `snapshot_date`) |
| `rating` | REAL | rating rata-rata (1–5), nullable |
| `review_count` | INT | jumlah ulasan, nullable |
| `price_level` | INT | 0–4 bila tersedia (Google), nullable |
| `harga_min_idr` | INT | nullable, dari sampel menu/survei |
| `harga_max_idr` | INT | nullable |
| `harga_median_idr` | INT | nullable, harga minuman/menu andalan |
| `is_open` | BOOL | status buka saat snapshot |
| `hours_json` | JSON | jam buka per hari bila tersedia |
| `photo_count` | INT | nullable |
| `attributes` | JSON | mis. `{"wifi": true, "parkir": true, "outdoor": true}` |
| `sumber` | TEXT | sumber metrik ini (`osm`, `gplaces`, `survei`) |
| `collected_at` | TIMESTAMP | ISO 8601 UTC |

### 3. `review` — ulasan anonim (fase 2, opsional)

| Kolom | Tipe | Keterangan |
|---|---|---|
| `review_id` | TEXT (PK) | hash(`poi_id`, tanggal, teks) — **bukan** ID reviewer |
| `poi_id` | TEXT (FK) | ke `poi.poi_id` |
| `rating` | INT | 1–5 |
| `review_date` | DATE | tanggal ulasan |
| `teks` | TEXT | isi ulasan, tanpa nama/identitas |
| `bahasa` | TEXT | kode bahasa (mis. `id`) |
| `ada_balasan` | BOOL | pemilik membalas atau tidak |
| `snapshot_date` | DATE | kapan diambil |

### 4. `social_snapshot` — akun bisnis (fase 2)

| Kolom | Tipe | Keterangan |
|---|---|---|
| `poi_id` | TEXT (FK) | hasil pencocokan manual/URL |
| `platform` | TEXT | `instagram` / `tiktok` / lainnya |
| `handle` | TEXT | akun bisnis publik (bukan akun pribadi) |
| `snapshot_date` | DATE | |
| `followers` | INT | |
| `posts` | INT | jumlah posting |
| `last_post_date` | DATE | nullable |
| `source_url` | TEXT | |

### 5. `wilayah` — referensi wilayah

| Kolom | Tipe | Keterangan |
|---|---|---|
| `kecamatan` | TEXT (PK) | nama kecamatan |
| `kelurahan` | TEXT | nullable bila level kecamatan |
| `kode_kemendagri` | TEXT | mis. `35.10.16` |
| `populasi` | INT | dari BPS, nullable |
| `luas_km2` | REAL | nullable |
| `poligon` | JSON/GeoJSON | batas wilayah, nullable (fase lanjut) |

### 6. `kartu_kawasan` — agregat siap baca (output)

| Kolom | Tipe | Keterangan |
|---|---|---|
| `snapshot_date` | DATE | |
| `kecamatan` | TEXT | |
| `kelurahan` | TEXT | boleh kosong (agregat kecamatan) |
| `kategori` | TEXT | |
| `n_poi` | INT | jumlah POI |
| `n_aktif` | INT | status `active` |
| `rating_median` | REAL | |
| `review_count_median` | REAL | |
| `review_velocity_median_30d` | REAL | nullable sampai ada 2 snapshot |
| `harga_median_idr` | INT | nullable |
| `porsi_premium` | REAL | porsi POI dengan `harga_median_idr > 30000` |
| `poi_per_10k_penduduk` | REAL | butuh `wilayah.populasi` |

## ID & dedupe

- `poi_id = "bwi-" + sha1(nama_normal + "|" + lat_dibulatkan_4 + "|" + lon_dibulatkan_4)[:10]`
  (dibuat sekali saat POI pertama masuk).
- Kandidat duplikat: `nama_normal` sama **atau** kemiripan tinggi, **dan** jarak Haversine < 75 m.
- Saat digabung: `source_ids` digabung, `sumber` digabung, koordinat & alamat diambil dari
  sumber paling terpercaya (survei > Google > OSM).
- Segmen harga: ekonomis ≤ Rp15.000 · menengah Rp15.001–30.000 · premium > Rp30.000
  (harga minuman/menu andalan; disesuaikan nanti kalau data survei sudah ada).

## Contoh record mentah (OSM)

```json
{
  "source": "osm",
  "source_id": "osm:node/1234567890",
  "collected_at": "2026-12-27T10:00:00+00:00",
  "name": "Contoh Kopi",
  "lat": -8.2192,
  "lon": 114.3692,
  "tags": {"amenity": "cafe", "cuisine": "coffee_shop", "opening_hours": "Mo-Su 10:00-22:00"}
}
```

# 04 — Skema Data & Kamus Data

Skema ini mengikuti keputusan plan: **semua FnB**, detail speciality & menu kopi,
tier kedalaman data, dan pemisahan lapis **internal vs publik**.

## Konvensi file

| Lokasi | Pola nama | Isi |
|---|---|---|
| `data/raw/` | `{sumber}_{objek}_{YYYYMMDD}.jsonl` | respons mentah, tidak diubah (mis. `osm_poi_20261227.jsonl`) |
| `data/staging/` | `{objek}_{YYYYMMDD}.csv` | hasil normalisasi awal, sebelum dedupe |
| `data/processed/` | `{tabel}_{YYYYMMDD}.csv` (parquet menyusul) | tabel siap analisis (internal) |
| `data/reference/` | nama bebas | data referensi kecil: `survei_template.xlsx`, `survei_diisi.xlsx`, `golden_set.csv` |
| `output/` | `peta_poi.html`, `kartu_kawasan_{YYYYMMDD}.csv`, `ringkasan_kawasan.md` | hasil untuk dibaca orang |
| `public/` (rilis) | `poi.csv`, `poi_tag.csv`, `menu_item.csv`, `kartu_kawasan.csv`, `README.md` | **hanya lapis publik** |

Aturan tanggal: `snapshot_date` / `tanggal_ambil` = tanggal pengamatan (YYYY-MM-DD);
`collected_at` = waktu pengambilan (ISO 8601, UTC). Encoding UTF-8, pemisah koma.

## Tabel

### 1. `poi` — master POI (dimensi)

| Kolom | Tipe | Wajib | Lapis | Keterangan |
|---|---|---|---|---|
| `poi_id` | TEXT (PK) | ya | publik | `bwi-` + 10 hex (lihat aturan ID) |
| `nama` | TEXT | ya | publik | nama tampilan |
| `nama_normal` | TEXT | ya | publik | hasil `normalize_name()` untuk dedupe |
| `kategori` | TEXT | ya | publik | kategori kanonik (`coffee_shop`, `cafe`, `angkringan`, … `other_fnb`) |
| `kategori_sumber` | TEXT | tidak | publik | kategori asli sumber (tag OSM / tipe Google) |
| `format` | TEXT | tidak | publik | format tempat: `cafe_dine_in`, `coffee_shop_dine_in`, `takeaway_kiosk`, `drive_thru`, `gerobak`, `container`, `rooftop`, `tenant_food_court`, `angkringan`, `unknown` |
| `alamat` | TEXT | tidak | publik | alamat bila ada |
| `kecamatan` | TEXT | ya | publik | salah satu dari 5 kecamatan di `config/area.toml` |
| `kelurahan` | TEXT | tidak | publik | hasil spatial join poligon |
| `lat`, `lon` | REAL | ya | publik | koordinat WGS84 |
| `sumber` | TEXT | ya | publik | daftar sumber dipisah `;` (mis. `osm;gplaces;survei`) |
| `source_ids` | JSON | ya | publik | `{"osm": "osm:node/123", "gplaces": "ChIJ..."}` |
| `tier` | TEXT | ya | publik | `T0`–`T3` (lihat docs/01) |
| `status` | TEXT | ya | publik | `active` / `closed` / `unknown` |
| `first_seen`, `last_seen` | DATE | ya | publik | tanggal pertama/terakhir terlihat |

### 2. `poi_tag` — speciality / kekhasan per POI (multi-label)

| Kolom | Tipe | Wajib | Lapis | Keterangan |
|---|---|---|---|---|
| `poi_id` | TEXT (FK) | ya | publik* | ke `poi.poi_id` |
| `tag` | TEXT | ya | publik* | dari vocab `docs/05-taksonomi-speciality.md` |
| `sumber` | TEXT | ya | publik* | `osm` / `nama` / `menu` / `survei` / `bio_ig` / `ulasan` / `google_type` |
| `bukti` | TEXT | ya | publik* | kutipan singkat / item menu / nama file foto |
| `keyakinan` | TEXT | ya | publik* | `tinggi` / `sedang` / `rendah` |
| `tanggal_ambil` | DATE | ya | publik* | |

PK gabungan (`poi_id`, `tag`). *Baris dengan `sumber` Google/ulasan/sosmed = internal;
baris dengan `sumber` osm/nama/menu/survei = publik.

### 3. `menu_item` — semua item menu yang tercatat (terutama kopi)

| Kolom | Tipe | Wajib | Lapis | Keterangan |
|---|---|---|---|---|
| `menu_id` | TEXT (PK) | ya | publik | hash(`poi_id`, `nama_item`, `ukuran`, `suhu`) |
| `poi_id` | TEXT (FK) | ya | publik | ke `poi.poi_id` |
| `nama_item` | TEXT | ya | publik | nama asli di menu (apa adanya) |
| `nama_kanonik` | TEXT | tidak | publik | hasil cleaning: `americano`, `kopi_susu`, `latte`, `cappuccino`, `manual_brew`, `signature`, `non_kopi`, … |
| `kelompok` | TEXT | ya | publik | `kopi_espresso` / `kopi_susu` / `kopi_manual_brew` / `kopi_lain` / `non_kopi` / `makanan` / `dessert` / `other` |
| `harga_idr` | INT | tidak | publik | harga item (Rupiah), null bila tidak tercantum |
| `ukuran` | TEXT | tidak | publik | `reguler` / `large` / `small` / lainnya |
| `suhu` | TEXT | tidak | publik | `panas` / `dingin` / `keduanya` |
| `is_signature` | BOOL | ya | publik | true bila item adalah racikan khas/nama sendiri |
| `sumber` | TEXT | ya | publik | `menu_online` / `bio_ig` / `survei` / `platform` (platform = internal) |
| `bukti_url` | TEXT | tidak | publik | URL / referensi foto menu |
| `tanggal_ambil` | DATE | ya | publik | |

### 4. `poi_harga` — harga acuan per POI per tanggal (turunan `menu_item`)

| Kolom | Tipe | Keterangan |
|---|---|---|
| `poi_id` | TEXT (FK) | |
| `snapshot_date` | DATE | PK gabungan (`poi_id`, `snapshot_date`) |
| `harga_americano` | INT | harga acuan (reguler), nullable |
| `harga_kopi_susu` | INT | termasuk kopi susu signature bernama kafe, nullable |
| `harga_latte` | INT | nullable |
| `harga_kopi_min`, `harga_kopi_max` | INT | rentang seluruh item kopi |
| `harga_menu_min`, `harga_menu_max` | INT | rentang seluruh menu |
| `n_item_kopi` | INT | jumlah item kopi tercatat |
| `segmen_harga` | TEXT | `ekonomis` / `menengah` / `premium` (acuan: kopi susu → americano → latte) |
| `sumber` | TEXT | `menu_online` / `survei` / `campuran` |

### 5. `poi_snapshot` — metrik per POI per tanggal (**internal**, dari Google/scraping)

| Kolom | Tipe | Keterangan |
|---|---|---|
| `poi_id` | TEXT (FK) | |
| `snapshot_date` | DATE | PK gabungan (`poi_id`, `snapshot_date`) |
| `rating` | REAL | 1–5, nullable |
| `review_count` | INT | nullable |
| `price_level` | INT | 0–4 bila tersedia, nullable |
| `is_open` | BOOL | status buka saat snapshot |
| `hours_json` | JSON | jam buka bila tersedia |
| `photo_count` | INT | nullable |
| `sumber` | TEXT | `gplaces` / `scrape_gmaps` |
| `collected_at` | TIMESTAMP | ISO 8601 UTC |

### 6. `survei` — observasi lapangan (lapis publik)

Detail lengkap & template: `docs/05-taksonomi-speciality.md` dan
`data/reference/survei_template.xlsx` (sheet `Survei`). Kolom inti: `survei_id`, `tanggal_kunjungan`,
`nama_tempat`, `area_atau_alamat`, `harga_americano`, `harga_kopi_susu`, `harga_latte`,
`harga_menu_min`, `harga_menu_max`, `daftar_menu_kopi_lain`, `kapasitas_kursi`,
atribut fisik (`indoor`, `outdoor`, `parkir`, `wifi`, `colokan_listrik`, `mushola`,
`toilet`, `smoking_area`, `ruang_meeting`), operasional (`jam_buka_aktual`, `jumlah_staf`,
`mesin_espresso`, `metode_seduh`, `biji_kopi`, `menu_signature`), observasi
(`keramaian_30menit`, `segmen_pengunjung`, `noise`, `rating_rasa_1_5`),
`speciality_tags`, `catatan`, `foto_ref`. Setelah dimasukkan, baris survei di-match ke
`poi_id` (manual bila perlu).

### 7. `review`, `social_snapshot`, `wilayah` (fase 2 / referensi)

| Tabel | Kolom inti | Lapis |
|---|---|---|
| `review` | `review_id` (hash, bukan ID reviewer), `poi_id`, `rating`, `review_date`, `teks`, `bahasa`, `ada_balasan`, `snapshot_date` | internal |
| `social_snapshot` | `poi_id`, `platform`, `handle` (akun bisnis publik), `snapshot_date`, `followers`, `posts`, `last_post_date`, `source_url` | internal |
| `wilayah` | `kecamatan`, `kelurahan`, `kode_kemendagri`, `populasi`, `luas_km2`, `poligon` | publik |

### 8. `kartu_kawasan` — agregat siap baca (output)

| Kolom | Tipe | Keterangan |
|---|---|---|
| `snapshot_date` | DATE | |
| `kecamatan` | TEXT | |
| `kelurahan` | TEXT | boleh kosong (agregat kecamatan) |
| `kategori` | TEXT | atau `semua` |
| `n_poi` | INT | jumlah POI |
| `n_aktif` | INT | status `active` |
| `n_t0`, `n_t1`, `n_t2`, `n_t3` | INT | sebaran tier kedalaman data |
| `harga_americano_median`, `harga_kopi_susu_median`, `harga_latte_median` | INT | nullable |
| `harga_kopi_median` | INT | nullable |
| `porsi_premium` | REAL | porsi `segmen_harga = premium` |
| `porsi_specialty` | REAL | porsi POI kopi dengan tag `specialty_coffee` |
| `porsi_signature` | REAL | porsi POI kopi dengan tag `kopi_susu_signature` |
| `tag_terbanyak` | TEXT | mis. `wifi_kerja;nongkrong;outdoor` |
| `rating_median`, `review_count_median` | REAL | **hanya untuk laporan internal** |
| `poi_per_10k_penduduk` | REAL | butuh `wilayah.populasi` |

## ID, dedupe & pemetaan

- `poi_id = "bwi-" + sha1(nama_normal + "|" + lat_4dp + "|" + lon_4dp)[:10]` (dibuat sekali).
- Kandidat duplikat: `nama_normal` sama/mirip **dan** jarak Haversine < 75 m.
- Saat digabung: `source_ids` & `sumber` digabung; prioritas data survei > Google > OSM;
  `tier` = tier tertinggi yang terpenuhi.
- `menu_id = "mnu-" + sha1(poi_id|nama_item|ukuran|suhu)[:12]`.
- `review_id = "rev-" + sha1(poi_id|review_date|teks_normal|rating)[:16]`.
- Segmen harga: ekonomis ≤ Rp15.000 · menengah Rp15.001–30.000 · premium > Rp30.000.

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

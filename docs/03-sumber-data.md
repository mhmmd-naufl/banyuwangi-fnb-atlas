# 03 — Sumber Data & Catatan Etika

## Perbandingan sumber

| Sumber | Data yang didapat | Akses & biaya | Risiko / batasan | Peran di fase 1 |
|---|---|---|---|---|
| **OpenStreetMap (Overpass API)** | nama, kategori, koordinat, alamat, jam buka (jika ada) | gratis, tanpa kunci | coverage FnB Indonesia sedang, atribut sering kosong | **Fondasi utama** — data boleh disimpan & dipublikasikan |
| **Google Places API (New)** | nama, alamat, koordinat, rating, jumlah ulasan, `price_level`, jam buka, tipe, status buka; ulasan hanya ±5 per tempat | berbayar per request (ada kuota gratis bulanan), butuh API key | ToS membatasi caching: `place_id` boleh disimpan permanen, konten lain umumnya tidak boleh di-cache lama | Discovery + validasi; pelengkap OSM |
| **Scraping Google Maps (non-API)** | semua ulasan, foto, info menu | gratis, teknis | melanggar ToS, rapuh (captcha/blokir), risiko hukum | **Tidak disarankan** jadi sumber utama. Kalau tetap dipakai: pelan, simpan agregat, tanpa identitas reviewer, jangan dipublikasikan mentah |
| **Foursquare Places** | nama, kategori, koordinat, popularitas | API berbayar/kuota terbatas | coverage tidak merata, aturan caching sendiri | Opsional, cross-check |
| **GoFood / GrabFood / ShopeeFood** | menu, harga aktual, promo, jam operasional | tertutup (app-only), tidak ada API publik | melanggar ToS bila di-scrape | Fase 2 — alternatif: **sampel menu manual** 30–50 POI |
| **Instagram / TikTok** | follower, aktivitas posting, promo, engagement, jumlah posting per lokasi | API resmi sangat terbatas (Graph API untuk akun sendiri) | scraping publik melanggar ToS + butuh login; risiko akun | Fase 2 — snapshot manual akun bisnis publik; tanpa data pribadi |
| **Survei lapangan / observasi** | harga, porsi, parkir, WiFi, kapasitas, suasana | waktu & tenaga | sampel kecil | **Golden set** + data 100% boleh disimpan |
| **Statistik resmi (BPS, Disparbud, dll.)** | populasi kecamatan, jumlah usaha, kunjungan wisatawan | gratis | granularitas rendah, publikasi tahunan | Penyebut (kepadatan per 10 ribu penduduk) & konteks |

## Keputusan yang disarankan untuk fase 1

1. **Mulai dari OSM** — nol biaya, legal, sudah ada collector (`scripts/collect_osm.py`).
2. **Verifikasi & lengkapi dengan Google Places API** (kalau sudah punya API key): pakai untuk
   menemukan POI yang belum ada di OSM dan mengambil `rating` / `review_count` / jam buka.
3. **Golden set manual** di 1 kelurahan padat sebagai pembanding presisi/recall.
4. **Untuk publikasi:** hanya data OSM (atribusi © OpenStreetMap contributors, ODbL),
   hasil survei sendiri, dan metrik agregat. Dump mentah Google tidak dipublikasikan.

> Catatan jujur soal time-series: nilai `review_count` dari Google adalah konten Google,
> dan ToS Google membatasi penyimpanan konten di luar `place_id`. Kalau targetnya dataset
> publik jangka panjang, andalkan snapshot yang sumbernya boleh disimpan (OSM, survei) dan
> jadikan angka Google sebagai validasi internal. Ini bukan nasihat hukum — kalau proyek
> mau dipublikasikan luas, baca ulang ToS Google Maps Platform terbaru.

## Aturan praktis saat mengambil data

- **Rate limit:** beri jeda antar-request; jangan paralel agresif.
- **User-Agent jelas** (sudah di-set di collector OSM).
- **Provenance:** setiap record menyimpan `source`, `source_id`, `collected_at`.
- **Tanpa data pribadi:** jangan simpan nama/ID reviewer, nomor HP, akun pribadi.
- **Kunci API** hanya di `.env` (masuk `.gitignore`); jangan pernah di-commit.
- **Hormati perubahan:** kalau sumber memblokir atau mengubah struktur, catat di `docs/` dan
  sesuaikan collector.

## Rencana sumber per fase

| Fase | Sumber |
|---|---|
| Fase 1 (Minggu 1–2) | OSM, golden set manual, (opsional) Google Places API |
| Fase 2 (Minggu 3–6) | + ulasan teks anonim, sampel harga menu, snapshot sosmed (manual/API resmi), statistik BPS |
| Fase 3 | snapshot rutin, publikasi dataset, dashboard |

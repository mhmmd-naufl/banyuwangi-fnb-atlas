# 03 — Sumber Data, Kebijakan Publikasi & Belajar Scraping

## Perbandingan sumber

| Sumber | Data yang didapat | Akses & biaya | Risiko / batasan | Peran |
|---|---|---|---|---|
| **OpenStreetMap (Overpass API)** | nama, kategori, koordinat, alamat, jam buka (jika ada) | gratis, tanpa kunci | coverage FnB Indonesia sedang, atribut sering kosong | **Fondasi publik** — boleh disimpan & dipublikasikan |
| **Google Maps — scraping (Playwright)** | nama, kategori, koordinat, alamat, rating/jumlah ulasan; detail usaha yang tampil seperti jam lengkap, tautan website/menu, layanan, atribut, atau label harga (jika ada) | gratis, perlu belajar | melanggar ToS; rapuh (captcha/blokir); hasil = lapis **internal**; tidak ambil nomor HP atau identitas/konten reviewer | **T1 internal + jalur belajar scraping** |
| **Google Places API (New)** | sama seperti Google Maps, resmi, terstruktur | berbayar (ada kuota gratis), perlu API key | ToS membatasi caching (hanya `place_id` boleh permanen) | Alternatif resmi kalau scraping diblokir / butuh data bersih |
| **Survei lapangan** | harga aktual, menu, kapasitas, atribut fisik, keramaian, kualitas | waktu & tenaga; **sudah ada beberapa data kunjungan** | sampel kecil, subjektif | **Ground truth (T3)** + data 100% boleh dipublikasikan |
| **Menu yang dipublikasikan** | nama item, harga, ukuran | link menu Google Maps, bio IG, website, foto menu | tidak semua usaha punya; foto perlu dibaca | **T2 — sumber utama detail kopi** |
| **GoFood / GrabFood / ShopeeFood** | menu, harga platform, promo | tertutup (app-only) | melanggar ToS bila di-scrape | Tidak dipakai; alternatif: sampel menu manual |
| **Instagram / TikTok** | follower, aktivitas posting, promo, bio | API resmi sangat terbatas; publik perlu login | rapuh, berisiko akun | Opsional (fase 2) — snapshot manual akun bisnis publik |
| **Foursquare Places** | nama, kategori, koordinat | API terbatas | coverage tidak merata | Opsional, cross-check |
| **Statistik resmi (BPS, Disparbud)** | populasi kecamatan, jumlah usaha, kunjungan wisatawan | gratis | granularitas rendah | Penyebut (per 10 ribu penduduk) & konteks |

## Keputusan sumber (fase 1 bulan)

1. **OSM** = fondasi publik (gratis, legal, collector sudah ada).
2. **Scraping Google Maps** = pelengkap data T1 (rating, ulasan, jam buka, link menu) untuk
   **internal** sekaligus sarana belajar scraping. Mulai dari Google Maps dulu; IG/TikTok
   menyusul kalau waktu masih ada.
3. **Menu publik** = sumber detail kopi (semua item) → `menu_item`, lalu turunkan harga acuan.
4. **Survei lapangan** = data kunjungan yang sudah ada diinput lewat template; tambahan
   survei hanya untuk 1 kawasan deep-dive (bukan semua POI).
5. **Publikasi terbuka** memakai **lapis publik saja** (lihat di bawah).

## Kebijakan publikasi — 3 lapis

| Lapis | Isi | Tempat | Dibagikan? |
|---|---|---|---|
| **0 — Mentah** | dump HTML/JSON scraping, foto mentah, `.env`, API key, log | `data/raw/`, lokal | ❌ tidak pernah |
| **1 — Internal** | data gabungan + field Google/scraping (rating, jumlah ulasan, jam buka), teks ulasan, snapshot Google, harga dari platform | `data/processed/`, lokal/private | ❌ tidak keluar |
| **2 — Publik** | POI dari OSM (atribusi © OpenStreetMap contributors, ODbL), data survei sendiri, menu yang dipublikasikan, `poi_tag` yang buktinya publik/survei, agregat yang dihitung dari lapis publik, peta HTML, kamus data | folder/rilis publik | ✅ ya |

Aturan praktis:

- **Publik = data & kesimpulan milik sendiri**, bukan dump platform orang lain.
- Field Google (`rating`, `review_count`, jam buka Google) tetap di lapis internal; di peta
  publik tidak ditampilkan. Analisis yang mencampur data internal ditandai "internal".
- Tidak ada data pribadi (nama/akun reviewer, nomor HP, foto orang) di lapis mana pun.
- Kunci API hanya di `.env` (masuk `.gitignore`).

## Jalur belajar scraping (sambil jalan, timebox)

| Tahap | Materi | Praktik |
|---|---|---|
| 1. Dasar HTTP | request/response, header, status code, rate limit, JSON | Collector OSM sudah jadi contoh (`src/datafnb/collect/osm.py`) |
| 2. HTML & selector | parsing HTML, CSS selector, tabel | Ambil data dari halaman yang mengizinkan (mis. halaman publik biasa) |
| 3. Browser automation | Playwright: buka halaman, klik, scroll, tunggu elemen, ambil teks | Google Maps: cari per kecamatan, scroll feed hasil, buka panel detail, ambil field T1 |
| 4. Struktur & ketahanan | simpan JSONL, retry, jeda, logging, dedupe, batas batch | Collector Google Maps v1 + penyimpanan raw |
| 5. Etika, legal & skala | ToS, `robots.txt`, batas wajar, kapan berhenti | Tulis aturan main pribadi sebelum menambah sumber baru (mis. IG) |

**Aturan aman saat scraping (tulis di kepala, bukan cuma di doc):**

- Jeda 2–5 detik antar-request; batch kecil (per kecamatan / per kata kunci).
- Pakai akun Google khusus (bukan akun utama), berhenti kalau muncul captcha/blokir —
  **jangan** coba bypass.
- Hanya ambil data publik yang terlihat tanpa login; jangan simpan identitas reviewer.
- Hasil scraping = lapis internal; jangan pernah commit/publikasikan mentah.
- Scraping untuk belajar & riset pribadi; kalau nanti ingin dipublikasikan luas,
  pertimbangkan Google Places API resmi atau OSM + survei.

> Catatan jujur: scraping Google Maps melanggar ToS mereka dan bisa kena blokir.
> Itu risiko yang diterima secara sadar untuk jalur belajar; karena itu lapis publik
> dibangun dari OSM + survei + menu publik, bukan dari hasil scraping.

## Rencana sumber per minggu

| Minggu | Sumber utama |
|---|---|
| 1 | OSM + (belajar) Google Maps |
| 2 | Google Maps (T1) + OSM |
| 3 | Menu publik + survei lapangan + `poi_tag` |
| 4 | Semua sumber → agregat publik + peta + rilis |

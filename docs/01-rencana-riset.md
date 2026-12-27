# 01 — Rencana Riset

## Pertanyaan utama

> **Di bagian mana dari Banyuwangi Kota yang masih terbuka peluang untuk usaha coffee shop /
> FnB, dan konsep seperti apa yang cocok di sana?**

Sub-pertanyaan:

1. **Sebaran & kepadatan** — berapa banyak kompetitor per kategori di tiap kelurahan/kecamatan?
2. **Harga & positioning** — bagaimana sebaran harga menu (ekonomis / menengah / premium)?
3. **Sinyal permintaan** — seberapa ramai secara online (volume ulasan, rating, kecepatan
   pertumbuhan ulasan, jam buka, lama usaha)?
4. **Atribut pembeda** — WiFi, ruang kerja, parkir, outdoor, live music, drive-thru, buka malam.
5. **Kata pelanggan** (fase 2) — menu yang dibicarakan, keluhan berulang, celah yang belum terlayani.

## Ruang lingkup

- **Wilayah:** Banyuwangi Kota → 5 kecamatan, detail di `config/area.toml`.
  - Inti: Kec. Banyuwangi (18 kelurahan)
  - Penyangga: Kel. urban Giri, timur Glagah, selatan Kalipuro, utara Kabat
- **Kategori utama:** `coffee_shop`, `cafe`. Kategori lain dikumpulkan untuk pembanding.
- **Waktu:** mulai Desember 2026; snapshot pertama Minggu 2, snapshot berikutnya tiap 2–4 minggu.

## Definisi metrik inti

| Metrik | Rumus / definisi | Dipakai untuk |
|---|---|---|
| `n_poi` | jumlah POI aktif per kecamatan × kategori | kepadatan kompetitor |
| `review_count_median` | median jumlah ulasan per POI | proksi popularitas |
| `rating_median` | median rating (skala 5) | kualitas persepsi |
| `review_velocity_30d` | `(review_count₂ − review_count₁) / jumlah_hari × 30` | proksi permintaan (butuh ≥ 2 snapshot) |
| `harga_median_idr` | median harga minuman/menu andalan (dari sampel menu/survei) | segmentasi harga |
| `sebaran_segmen` | porsi POI per segmen: ekonomis ≤ Rp15.000 · menengah Rp15.001–30.000 · premium > Rp30.000 | celah harga |
| `kepadatan_per_10k` | `n_poi / populasi_kecamatan × 10.000` | kepadatan relatif |
| `rasio_aktif` | POI buka / total POI terdaftar | konsistensi data |
| `atribut_share` | porsi POI dengan atribut tertentu (WiFi, parkir, dll.) | pembeda konsep |

Catatan: `review_velocity_30d` baru bisa dihitung setelah ada minimal dua snapshot
(selisih ≥ 14 hari). Sebelum itu, pakai `rating`, `review_count`, dan sampel harga.

## Definisi "satu POI"

- Satu POI = satu **lokasi usaha** (nama + koordinat).
- Cabang berbeda dari merek yang sama = POI berbeda (identitas: nama + koordinat).
- Duplikat (nama sama / sangat mirip **dan** jarak < 75 m) digabung jadi satu POI;
  ID sumber asli disimpan di kolom `source_ids`.
- Kategori mengikuti aturan sinyal di `config/kategori.toml`; hasil klasifikasi otomatis
  dicek manual untuk kategori fokus.

## Output yang dijanjikan (fase 1)

1. `data/processed/poi_YYYYMMDD.csv` — master POI Banyuwangi Kota (nama, kategori, koordinat, alamat)
2. `data/processed/poi_snapshot_YYYYMMDD.csv` — metrik per POI per tanggal snapshot
3. `output/kartu_kawasan_YYYYMMDD.csv` + `output/ringkasan_kawasan.md` — angka per kecamatan:
   jumlah kompetitor, median rating, median ulasan, sebaran harga, atribut
4. `output/peta_poi.html` — peta interaktif (Folium), titik berwarna per kategori
5. Catatan keterbatasan & sumber data

## Non-goals fase 1

- Belum mencakup seluruh Kabupaten Banyuwangi (fase berikutnya: Rogojampi, Genteng, Muncar, wisata Ijen).
- Belum analisis sentimen ulasan (fase 2).
- Belum data GoFood/GrabFood/ShopeeFood dan Instagram/TikTok (fase 2).
- Bukan prediksi omzet/laba, bukan aplikasi web.
- Tidak menyimpan data pribadi siapa pun.

## Prinsip keputusan

- **Data dulu, tools kemudian.** Selama satu pertanyaan belum bisa dijawab dengan tabel
  sederhana, jangan tambah fitur.
- **Kalau ragu, validasi manual.** Sampel acak 20–30 POI dicek ke lapangan/Google Maps
  setiap kali angka penting berubah.
- **Versi data selalu bertanggal.** Nama file memuat `YYYYMMDD`; tidak ada file "final".

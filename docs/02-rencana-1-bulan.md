# 02 — Rencana Kerja 1 Bulan (4 Minggu)

Target akhir bulan: **dataset publik v1 + peta HTML + kartu kawasan**, didukung database
internal (Google Maps) dan data survei. Dashboard masuk backlog setelah ini.

Asumsi: ±6–8 jam/minggu (santai, sambil belajar). Kalau waktunya lebih banyak, tinggal
dipercepat; kalau kurang, pakai **Versi Minimum** di bagian bawah.

Legenda: ☐ = belum, ✅ = selesai.

## Minggu 1 — Fondasi + OSM penuh 5 kecamatan + mulai belajar scraping

| Hari | Aktivitas | Output |
|---|---|---|
| ☐ 1 | Review config: `kategori.toml` (angkringan dkk.), taksonomi speciality (`docs/05`), template survei (`data/reference/survei_template.xlsx`), anchor harga kopi | Config + template siap |
| ☐ 2 | Jalankan `collect_osm.py` penuh untuk 5 kecamatan; klasifikasi kanonik; cek jumlah per kategori | `osm_poi_YYYYMMDD.jsonl`, tabel hitungan |
| ☐ 3 | Normalisasi, dedupe, `poi` v0 (tier T0); tentukan `kecamatan` dari koordinat/bbox (poligon kelurahan menyusul) | `data/processed/poi_YYYYMMDD.csv` |
| ☐ 4 | **Belajar scraping #1:** HTTP/HTML dasar + Playwright: buka Google Maps, cari "coffee shop" di Banyuwangi, scroll hasil, ambil field yang terlihat; catat struktur halaman | Catatan + 10–20 sample record |
| ☐ 5 | Evaluasi cakupan: bandingkan jumlah POI OSM vs Google di 1 kecamatan (sampel manual) | Tabel gap; prioritas fix di Minggu 2 |

## Minggu 2 — Scraping Google Maps + snapshot #1 (internal)

| Hari | Aktivitas | Output |
|---|---|---|
| ☐ 6–7 | **Collector Google Maps v1** (Playwright): query per kecamatan × kata kunci (`coffee shop`, `cafe`, `angkringan`, `restoran`, `warung`, `bakery`, `minuman`, dll.); ambil field T1: nama, kategori, rating, jumlah ulasan, alamat, jam buka, status, link menu/website, koordinat | `gplaces_...jsonl` di `data/raw/`, staging |
| ☐ 8 | Gabung OSM + Google (dedupe), klasifikasi kanonik, tier T1; **snapshot #1** (`poi_snapshot`, internal) | `poi_snapshot_YYYYMMDD.csv` |
| ☐ 9 | Belajar scraping #2 (timebox 1 hari): ambil link menu & ulasan terbatas (agregat saja, tanpa identitas); catat pelajaran | Catatan belajar |
| ☐ 10 | Evaluasi presisi sampel 20 POI vs cek manual; perbaiki; tetapkan aturan lapis internal vs publik | Catatan evaluasi |

## Minggu 3 — Menu kopi, speciality tags, survei (T2–T3)

| Hari | Aktivitas | Output |
|---|---|---|
| ☐ 11–12 | Kumpulkan menu kopi yang dipublikasikan: link menu di Google Maps, bio IG, website, foto papan menu. **Catat semua item kopi** (bukan cuma 3 anchor) ke `menu_item` | `menu_item_YYYYMMDD.csv` (raw) |
| ☐ 13 | Cleaning menu: normalisasi nama item, buang nama brand, kelompokkan, dedupe varian; turunkan harga acuan `americano`, `kopi_susu` (termasuk signature bernama kafe), `latte` | `menu_item` bersih, `poi_harga` |
| ☐ 14 | Speciality tags: dari nama, kategori, menu, bio → `poi_tag` (wajib sumber + bukti); tier T2 | `poi_tag_YYYYMMDD.csv` |
| ☐ 15 | Input **data survei** yang sudah dikunjungi (pakai template) + tambahan 1 kawasan deep-dive kalau sempat; verifikasi harga & tag; tier T3 | `data/reference/survei_diisi.xlsx` |

## Minggu 4 — Analisis, peta, publikasi

| Hari | Aktivitas | Output |
|---|---|---|
| ☐ 16–17 | Kartu kawasan: jumlah per kategori, sebaran speciality tag, harga acuan median, median rating/ulasan (internal), cakupan per tier, celah niche. **Snapshot #2** di hari 17–18 | `kartu_kawasan_YYYYMMDD.csv` |
| ☐ 18 | Peta HTML Folium: titik per kategori, filter speciality tag / segmen harga, popup ringkas | `output/peta_poi.html` |
| ☐ 19 | Dataset publik v1: hanya lapis publik (OSM + survei + menu publik + `poi_tag` berbukti + agregat publik) + README data + atribusi ODbL + lisensi | Folder `public/` / rilis repo |
| ☐ 20 | Retro: hitung review velocity (snapshot #1 → #2), tulis keterbatasan, backlog dashboard & snapshot rutin | Catatan retro + jadwal |

## Definition of Done (1 bulan)

- [ ] Semua POI FnB 5 kecamatan dari OSM + Google (internal) tergabung; `tier` tercatat
- [ ] ≥ 90% POI punya kategori kanonik; ≥ 95% koordinat valid di dalam bbox
- [ ] Menu kopi (semua item) tercatat untuk ≥ 40 POI; harga acuan terisi untuk yang cocok
- [ ] Data survei yang sudah dimiliki terinput; ≥ 30 POI punya speciality tag berbukti
- [ ] `kartu_kawasan` + peta HTML jadi
- [ ] Dataset publik v1 + README data + atribusi
- [ ] Snapshot #1 dan #2 (internal) tercatat

## Versi minimum (kalau waktu mepet)

Wajib: Hari 1–3 (config + OSM), Hari 6–8 (Google Maps collector + snapshot #1),
Hari 15 (input survei yang sudah ada), Hari 16–19 (kartu kawasan + peta + publikasi).
Menu kopi lengkap, speciality tags, dan snapshot #2 boleh parsial/tertunda.

## Risiko & mitigasi

| Risiko | Dampak | Mitigasi |
|---|---|---|
| Belajar scraping makan waktu | jadwal mundur | timebox: Minggu 1 cuma 1 hari, Minggu 2 fokus field T1; sosmed & ulasan teks ditunda |
| Google memblokir / captcha | data T1 gagal | jeda 2–5 detik, batch kecil (per kecamatan), akun Google khusus, berhenti kalau diblokir, tidak bypass captcha |
| Menu tidak dipublikasikan | detail kopi kosong | catat `null`, andalkan survei; tandai POI "belum ada menu online" |
| Data survei tidak seragam | cleaning ribet | isi pakai template CSV; tanggal & jam kunjungan dicatat |
| Overpass sibuk / timeout | OSM gagal diambil | retry otomatis, ulangi jam berbeda, query per kecamatan |
| Cakupan OSM tipis | POI kurang | lengkapi dari Google Maps (internal) + survei |
| Data ganda / POI tutup | angka kepadatan salah | aturan dedupe + kolom `status`, sampling verifikasi manual |

## Setelah 1 bulan (backlog fase 2)

- **Dashboard** (Streamlit): kartu kawasan interaktif, filter speciality & harga
- **Sosmed**: snapshot follower/aktivitas akun bisnis (IG/TikTok) — manual atau API resmi
- **Snapshot berkala** tiap 2–4 minggu → `review_velocity_30d` sungguhan
- **Ulasan teks anonim** → topik menu, keluhan berulang
- **Perluasan wilayah**: Rogojampi, Genteng, Muncar, kawasan wisata Ijen

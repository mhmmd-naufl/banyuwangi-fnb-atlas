# 02 — Rencana Kerja 2 Minggu Pertama

Tujuan akhir Minggu 2: **dataset v1 FnB Banyuwangi Kota + kartu kawasan + peta**, sudah
divalidasi terhadap sampel lapangan.

Legenda: ☐ = belum, ✅ = selesai. Centang di file ini seiring progres.

## Minggu 1 — Fondasi & validasi sumber data

| Hari | Fokus | Aktivitas | Output |
|---|---|---|---|
| ☐ 1 | Kunci ruang lingkup | Review `config/area.toml` (batas BWP), `config/kategori.toml`, pertanyaan riset. Tetapkan daftar final kecamatan/kelurahan fokus. | Config v0.1 final |
| ☐ 2 | Uji cakupan sumber | Jalankan `python scripts/collect_osm.py`. Bandingkan jumlah POI kopi/kafe OSM vs Google Maps di 1 kelurahan padat (mis. Kepatihan / Karangrejo). | Tabel cakupan OSM vs Google |
| ☐ 3 | Golden set manual | Pilih 1 kelurahan padat; catat 30–50 POI FnB (nama, kategori, alamat, kisaran harga minuman, atribut) lewat jalan kaki / Google Maps. Simpan ke `data/reference/golden_set.csv`. | Golden set v1 |
| ☐ 4 | Collector v0 | OSM collector penuh untuk bbox Banyuwangi Kota → `data/raw/`. (Opsional) collector Google Places API: query `coffee shop`, `cafe`, dll. per kecamatan. | Raw data bertanggal |
| ☐ 5 | Evaluasi | Hitung presisi & recall vs golden set; perbaiki sinyal klasifikasi di `config/kategori.toml`; catat celah (atribut kosong, duplikat, POI tutup). | Catatan evaluasi + config revisi |

## Minggu 2 — Pembersihan, snapshot, output pertama

| Hari | Fokus | Aktivitas | Output |
|---|---|---|---|
| ☐ 6 | Normalisasi & dedupe | Bersihkan nama, klasifikasi kanonik, dedupe (nama mirip + jarak < 75 m), petakan kecamatan/kelurahan (poligon atau manual). | `poi_YYYYMMDD.csv` di `data/processed/` |
| ☐ 7 | Snapshot v1 | Ambil metrik per POI: rating, jumlah ulasan, jam buka, status buka/tutup, atribut. Simpan dengan `snapshot_date`. | `poi_snapshot_YYYYMMDD.csv` |
| ☐ 8 | Metrik wilayah | Hitung kartu kawasan: `n_poi`, median rating, median ulasan, sebaran harga (dari golden set/sampel menu), kepadatan. | `output/kartu_kawasan_YYYYMMDD.csv` |
| ☐ 9 | Visual & ringkasan | Peta Folium berwarna per kategori + ringkasan naratif per kecamatan (peluang, kompetitor padat). | `output/peta_poi.html`, `output/ringkasan_kawasan.md` |
| ☐ 10 | Review & rencana fase 2 | Tulis keterbatasan, celah data, prioritas berikutnya (ulasan teks, sosmed, snapshot #2). Jadwalkan snapshot ke-2. | Catatan retro + jadwal |

## Definition of Done (fase 1)

- [ ] ≥ 150 POI FnB Banyuwangi Kota terkumpul; ≥ 60 di antaranya `coffee_shop` / `cafe`
- [ ] Presisi ≥ 90% pada sampel cek 30 POI vs golden set
- [ ] ≥ 95% POI punya `kecamatan` + `kategori` kanonik; ≥ 90% koordinat valid di dalam bbox
- [ ] `kartu_kawasan` untuk 5 kecamatan + 1 peta interaktif
- [ ] Semua file data memuat tanggal; sumber & `collected_at` tercatat
- [ ] Daftar keterbatasan ditulis jujur di ringkasan

## Risiko & mitigasi

| Risiko | Dampak | Mitigasi |
|---|---|---|
| Overpass sibuk / timeout | data OSM gagal diambil | retry otomatis (sudah ada), coba lagi di jam berbeda, query per kecamatan |
| Cakupan OSM tipis | data kurang lengkap | lengkapi dengan Google Places API + golden set; catat `sumber` per POI |
| Biaya / kuota Google API | biaya tak terduga | batasi field & jumlah request, pantau kuota harian, mulai dari OSM |
| Batas ToS penyimpanan data Google | snapshot jangka panjang bermasalah | publikasi hanya OSM + survei + agregat; Google untuk discovery/validasi (lihat `03-sumber-data.md`) |
| Waktu mepet | output tidak jadi | jalur kritis: OSM → bersihkan → snapshot → peta. Ulasan teks & sosmed ditunda ke fase 2 |
| Data dobel / POI tutup | angka kepadatan salah | aturan dedupe + kolom `status`, sampling verifikasi manual |

## Jalur kritis (kalau waktu cuma 3–4 hari)

Hari 2 (OSM) → Hari 6 (normalisasi/dedupe sederhana) → Hari 8 (kartu kawasan dari OSM +
golden set) → Hari 9 (peta). Snapshot Google API, sosmed, dan ulasan teks menyusul di fase 2.

## Fase 2 (setelah Minggu 2) — gambaran

- **Snapshot ke-2** (2–4 minggu setelah snapshot #1) → `review_velocity_30d` sungguhan
- **Ulasan teks** (anonim, ter-hash) → topik menu, keluhan berulang, sentimen ringkas
- **Sosmed** → follower & aktivitas akun bisnis (snapshot), bukan data pribadi
- **Harga menu** → sampel terstruktur 30–50 POI (survei/foto menu)
- **Publikasi** → dataset terbuka (OSM + survei), README data, lisensi & atribusi

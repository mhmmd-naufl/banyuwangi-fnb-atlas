# 01 — Rencana Riset

## Pengguna & keputusan yang dibantu

| Pengguna | Keputusan yang dibantu |
|---|---|
| Teman-teman / calon pemilik usaha | memilih **lokasi** dan **niche / speciality** usaha |
| Diri sendiri | memahami peta persaingan FnB Banyuwangi Kota |

## Pertanyaan utama

> **Di bagian mana dari Banyuwangi Kota yang masih terbuka peluang FnB, dan niche /
> speciality apa yang belum terlayani di sana?**

Sub-pertanyaan:

1. **Sebaran & kepadatan** — berapa banyak kompetitor per kategori (termasuk angkringan)
   di tiap kecamatan/kelurahan?
2. **Speciality / kekhasan tiap tempat** — apa yang membedakan tiap POI (manual brew,
   kopi susu signature, roastery sendiri, biji lokal, view, live music, dll.)?
3. **Jenis tempat** — dine-in, takeaway, drive-thru, gerobak/kios, container, rooftop,
   food court, angkringan.
4. **Harga** — harga acuan kopi (americano, kopi susu termasuk varian signature, latte)
   dan range harga menu.
5. **Sinyal permintaan** (internal) — rating, volume ulasan, laju pertumbuhan ulasan, jam buka.
6. **Celah niche** — kombinasi speciality × kawasan yang belum ada atau masih tipis.

## Ruang lingkup

- **Wilayah:** 5 kecamatan Banyuwangi Kota → `config/area.toml`.
  - Inti: Kec. Banyuwangi (18 kelurahan)
  - Penyangga: Kel. urban Giri, timur Glagah, selatan Kalipuro, utara Kabat
- **Kategori:** semua FnB (10 kategori kanonik termasuk `angkringan`); fokus analisis kopi
  di `coffee_shop` & `cafe` → `config/kategori.toml`, `docs/05-taksonomi-speciality.md`.
- **Sumber:** OSM + survei lapangan + scraping Google Maps (internal); sosmed opsional.
- **Waktu:** 1 bulan (4 minggu) → `docs/02-rencana-1-bulan.md`.
- **Publikasi:** terbuka dengan aturan 3 lapis → `docs/03-sumber-data.md`.

## Definisi "satu POI" & tier kedalaman data

- Satu POI = satu **lokasi usaha** (nama + koordinat). Cabang berbeda = POI berbeda.
- Duplikat (nama sama/mirip **dan** jarak < 75 m) digabung; ID sumber asli di `source_ids`.

| Tier | Isi | Sumber |
|---|---|---|
| **T0** | nama, kategori, koordinat | OSM |
| **T1** | + rating, jumlah ulasan, jam buka, alamat, status, link menu | Google Maps (internal) |
| **T2** | + menu kopi & harga, speciality tags berbukti | menu publik / sosmed / nama |
| **T3** | + harga aktual, kapasitas, keramaian nyata, kualitas, atribut fisik | survei lapangan |

Tidak semua POI harus sampai T3. Laporkan selalu **berapa POI di tiap tier** supaya
pembaca tahu seberapa dalam datanya.

## Metrik inti

| Metrik | Rumus / definisi | Dipakai untuk |
|---|---|---|
| `n_poi` | jumlah POI aktif per kecamatan × kategori | kepadatan kompetitor |
| `n_menunya_kopi` / `cakupan_menu` | POI dengan ≥ 1 item kopi tercatat / total POI kopi | kualitas data |
| `harga_americano`, `harga_kopi_susu`, `harga_latte` | harga acuan per POI (dari `menu_item`, aturan di docs/05) | perbandingan harga |
| `harga_kopi_min/max`, `harga_menu_min/max` | rentang harga kopi & seluruh menu | positioning |
| `segmen_harga` | ekonomis ≤ Rp15.000 · menengah Rp15.001–30.000 · premium > Rp30.000 (acuan: kopi susu/americano) | celah harga |
| `porsi_specialty` | porsi POI kopi dengan tag `specialty_coffee` | kedalaman pasar kopi |
| `porsi_signature` | porsi POI kopi dengan `kopi_susu_signature` | budaya "signature" lokal |
| `sebaran_tag` | jumlah POI per speciality tag per kawasan | celah niche |
| `review_count_median`, `rating_median` | median per kelompok (internal) | popularitas & persepsi |
| `review_velocity_30d` | `(review_count₂ − review_count₁) / hari × 30` (butuh 2 snapshot) | proksi permintaan |
| `n_poi_per_10k` | `n_poi / populasi × 10.000` (butuh data BPS) | kepadatan relatif |
| `porsi_t3` | POI dengan data survei / total POI | keterwakilan data lapangan |

## Output yang dijanjikan (1 bulan)

1. **Dataset publik v1** — `poi` (OSM + survei), `poi_tag`, `menu_item` (menu publik),
   `survei`, agregat kawasan; atribusi ODbL + README data.
2. **Peta HTML** (Folium) — titik per kategori, filter speciality tag & segmen harga, popup ringkas.
3. **Kartu kawasan** — per kecamatan: jumlah kompetitor, sebaran kategori, speciality tag
   terbanyak, harga acuan median, tier kedalaman data, celah niche.
4. **Database internal** — snapshot Google (rating, ulasan, jam buka) untuk analisis sendiri.
5. **Backlog setelah 1 bulan:** dashboard (Streamlit), sosmed, snapshot berkala, ulasan teks.

## Non-goals 1 bulan

- Belum seluruh Kabupaten Banyuwangi (fase berikutnya: Rogojampi, Genteng, Muncar, wisata Ijen).
- Belum dashboard di minggu 1–4 (masuk backlog setelah dataset & peta jadi).
- Belum analisis sentimen teks ulasan mendalam.
- Bukan prediksi omzet/laba; bukan aplikasi web publik.
- Tidak menyimpan data pribadi siapa pun.

## Prinsip keputusan

- **Online dulu, lapangan untuk kalibrasi.** Semua POI dikejar lewat data online (T0–T2);
  survei lapangan untuk POI yang sudah dikunjungi + 1 kawasan deep-dive (T3).
- **Detail harus berbukti.** Setiap speciality tag wajib punya `sumber` + `bukti`; kalau
  tidak ada bukti → `null`, jangan dikira-kira.
- **Lebih baik `null` daripada salah.** Cleaning dilakukan di fase terpisah (Minggu 3).
- **Versi data selalu bertanggal** (`YYYYMMDD`); tidak ada file "final".

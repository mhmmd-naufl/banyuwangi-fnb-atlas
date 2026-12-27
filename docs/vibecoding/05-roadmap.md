# Roadmap implementasi berbasis vertical slice

Bangun fitur yang dapat dipakai ujung-ke-ujung. Jangan mulai dari dashboard penuh sebelum tabel input, filter wilayah, dan metrik tervalidasi.

## Slice 0 — fondasi data dan QA

- [ ] Baca OSM/Google/survei dari format yang sudah ada.
- [ ] Validasi schema, koordinat, ID, kategori, tier, tanggal, dan kolom sumber.
- [ ] Buat laporan duplikat, POI di luar area, dan field kosong.
- [ ] Pisahkan ekspor internal dan publik.

**Lulus bila:** tes fixture lulus; error memiliki pesan yang bisa ditindaklanjuti; tidak ada file internal masuk Git.

## Slice 1 — tabel kandidat dan filter

- [ ] Tabel POI dengan nama, kategori, kecamatan/unknown, tier, dan tanggal.
- [ ] Filter kecamatan, kategori, tier, dan pencarian nama.
- [ ] Tampilkan jumlah hasil dan nilai kosong.

**Lulus bila:** filter konsisten dengan hitungan tabel; reset mengembalikan semua data.

## Slice 2 — peta MVP

- [ ] Marker kategori dengan cluster.
- [ ] Popup ringkas + tautan ke detail/list.
- [ ] Legenda, atribusi OSM, tanggal dan batas area.

**Lulus bila:** titik di luar geometri/BBox ditangani eksplisit; peta tetap punya legenda pada layar kecil; tidak ada field internal di ekspor publik.

## Slice 3 — kartu kawasan

- [ ] Hitung `n_poi`, kategori, tag, harga median, tier dan cakupan field.
- [ ] Definisikan denominator dan periode untuk setiap persentase.
- [ ] Matriks kawasan × speciality menandai gap sebagai hipotesis.

**Lulus bila:** nilai median dapat dilacak ke baris sumber; `n` ditampilkan; data sedikit memberi peringatan.

## Slice 4 — survei dan menu

- [ ] Baca template/workbook kerja tanpa menganggap kandidat sudah dikunjungi.
- [ ] Cocokkan nama/alamat ke `poi_id` dengan review konflik manual.
- [ ] Menu dan harga tetap bersumber URL/foto menu/survei yang jelas.

**Lulus bila:** rating Maps tidak masuk ke rating rasa, harga Maps tidak masuk harga menu, dan duplikat cabang tidak tertukar.

## Slice 5 — dashboard internal/publik

- [ ] Mode internal dan publik terpisah dari sisi data, bukan sekadar menyembunyikan komponen.
- [ ] Mode publik hanya menerima tabel yang sudah lolos validator whitelist.
- [ ] Ekspor dan peta publik menyertakan lisensi/atribusi.

**Lulus bila:** tes memastikan kolom Google/TikTok tidak ada dalam artefak publik.

## Checklist setiap tugas coding

1. Satu tugas/satu deliverable; batasi daftar file yang diubah.
2. Mulai dari tes/fixture, lalu implementasi sekecil mungkin.
3. Jalankan `python -m unittest discover -s tests` dan `python scripts/check_setup.py`.
4. Cek `git diff --check`, file ignored, dan preview output.
5. Catat keterbatasan data dan keputusan yang belum dikonfirmasi.

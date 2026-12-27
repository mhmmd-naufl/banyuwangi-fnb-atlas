# Petunjuk untuk AI coding agent

## Mulai sebelum mengubah kode

1. Baca `docs/vibecoding/README.md` untuk konteks produk dan urutan dokumen.
2. Untuk perubahan UI, ikuti `DESIGN.md` dan `docs/vibecoding/04-ui-spec.md`.
3. Untuk skema, sumber, lisensi, dan klasifikasi data, dokumen kanonis tetap `docs/03-sumber-data.md`, `docs/04-skema-data.md`, `docs/05-taksonomi-speciality.md`, serta konfigurasi di `config/`.
4. Periksa file dan status Git saat ini sebelum mengedit. Jangan menimpa atau menghapus hasil kerja pengguna.

## Tujuan produk

DataFnB membantu calon pemilik usaha membandingkan lokasi dan niche FnB di Banyuwangi Kota. Cakupan mencakup semua FnB termasuk angkringan; analisis awal berfokus pada `coffee_shop` dan `cafe`. Peta dan kartu kawasan harus membantu eksplorasi, bukan menyatakan kepastian peluang/omzet.

## Batas data yang wajib dijaga

- Wilayah sementara ada di `config/area.toml`: Banyuwangi, Giri, Glagah, Kalipuro selatan, dan Kabat utara. BBox belum sama dengan batas administrasi presisi; jangan menyebut hasilnya lengkap secara administratif.
- `data/raw/`, `data/staging/`, `data/processed/`, `output/`, `.env`, dan workbook survei terisi adalah lokal/internal. Jangan masukkan hasil scraping Google atau detail TikTok ke publik atau Git.
- Google Sheets adalah salinan cloud, bukan sync GitHub. Jika dipakai untuk input HP, jangan unggah raw/snapshot Google tanpa keputusan eksplisit; merge hasil survei ke lokal berdasarkan ID stabil, bukan nama saja.
- Google Maps/TikTok bukan fondasi dataset publik. Pertahankan label sumber, waktu snapshot, dan batasan lisensinya.
- Jangan mengumpulkan nomor telepon, identitas/akun reviewer, isi komentar personal, atau foto orang. Jangan bypass login, CAPTCHA, rate limit, atau pembatasan akses.
- Jangan menyamakan `gmaps_rating` dengan `rating_rasa_1_5`, jam Maps dengan `jam_buka_aktual`, atau label harga Maps dengan harga menu terverifikasi.
- Nilai tak diketahui adalah `null`/kosong, bukan nol dan bukan tebakan. Tag speciality harus punya bukti dan sumber.
- Tampilkan tanggal snapshot dan cakupan data. Jangan buat ranking/“peluang terbaik” tanpa menjelaskan metrik dan kualitas datanya.

## Konvensi teknis

- Ikuti struktur yang sudah ada: `src/datafnb/` untuk logika, `scripts/` untuk CLI tipis, `config/*.toml` untuk konfigurasi, `tests/` untuk tes.
- Target Python 3.11+ dan gunakan pustaka yang sudah ada. Tambahkan dependency hanya jika perlu dan jelaskan alasannya.
- Simpan data mentah sebagai JSONL; tabel olahan mengikuti `docs/04-skema-data.md`.
- Perubahan skema harus tercermin pada dokumentasi, pembaca/penulis data, dan tes.
- Jangan mengubah `.gitignore` agar membuka akses ke data internal. Jangan commit atau push kecuali diminta.

## Verifikasi perubahan

Jalankan yang relevan sebelum selesai:

```powershell
python -m unittest discover -s tests
python scripts/check_setup.py
```

Untuk perubahan kolektor, gunakan fixture atau sampel kecil; jaga jeda wajar; hentikan bila sumber menampilkan CAPTCHA/pemblokiran. Ringkas file yang berubah, hasil tes, sumber data yang digunakan, serta keterbatasan hasil.

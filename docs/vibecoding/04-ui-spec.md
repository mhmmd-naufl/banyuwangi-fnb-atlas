# Spesifikasi UI — Atlas DataFnB

Gunakan `DESIGN.md` untuk token warna, tipe, spasi, kontras, dan interaksi. Dashboard adalah **alat eksplorasi bukti**, bukan mesin rekomendasi omzet.

## Navigasi utama

1. **Ringkasan kawasan** — ukuran cakupan dan perbandingan kecamatan.
2. **Peta & daftar POI** — jelajah usaha, filter, dan buka detail.
3. **Peluang niche** — matriks area × speciality dengan jumlah dan tingkat bukti.
4. **Cakupan data** — sumber, tier, tanggal, field kosong, dan peringatan kualitas.

Pada MVP statis, halaman yang sama boleh berupa peta Folium + ringkasan Markdown/HTML. Fase dashboard dapat memakai Streamlit selama kontrak data sama.

## Layout desktop

- Header: nama area aktif, tanggal snapshot, indikator mode **Publik/Internal**.
- Bar filter: kecamatan, kategori, speciality tag, tier, kisaran harga.
- Baris ringkasan: total POI, persentase koordinat valid, cakupan menu/harga, cakupan survei.
- Konten utama: peta sekitar 60% lebar; daftar hasil sekitar 40%.
- Detail POI tampil sebagai panel samping/drawer dengan sumber dan tanggal setiap kelompok data.

## Perilaku filter

- Semua filter bekerja pada peta, daftar, dan kartu ringkasan yang sama.
- Filter dapat dihapus satu per satu dan ada aksi “Reset”.
- Search nama tidak menggantikan filter wilayah/kategori.
- Tampilkan jumlah hasil setelah filter dan jumlah kandidat yang dikecualikan karena data tidak valid.
- Jangan menjadikan POI dengan tier lebih tinggi otomatis “lebih baik”; tier hanya menunjukkan kedalaman data.

## Detail satu POI

Urutan informasi:

1. Nama, kategori kanonik, area/kecamatan (atau “belum terpetakan”), tier, status data.
2. Lokasi dan sumber lokasi.
3. Tag speciality beserta bukti dan sumber.
4. Item menu kopi/harga acuan jika ada.
5. Survei lapangan jika tersedia.
6. Snapshot internal Google/TikTok hanya saat mode Internal dan dengan tanggal jelas.

Bedakan label **Rating Maps** dari **Rating rasa survei**. Bedakan **jam Maps** dari **jam aktual hasil kunjungan**. Link sumber ditampilkan hanya bila sesuai batas sumber.

## Kartu kawasan dan niche

- Tampilkan jumlah absolut, median harga, tag yang sering muncul, tingkat cakupan T0–T3, serta jumlah observasi di balik tiap metrik.
- Matriks niche boleh menunjukkan “belum ditemukan di data”, bukan “pasti tidak ada”.
- Jika data terlalu sedikit, tampilkan “sampel terbatas” dan jangan beri warna/urutan yang menyiratkan kepastian.
- Urutan rekomendasi default netral (nama atau jumlah); jangan diam-diam mengurutkan menurut rating Google.

## Keadaan UI wajib

- Loading, kosong, error pemrosesan, sumber tidak tersedia, filter tanpa hasil.
- Field kosong dengan penjelasan “belum ada data”, bukan nol.
- Banner tanggal snapshot dan cakupan area ketika BBox dipakai sebagai proksi kecamatan.
- Peringatan bahwa data Google/sosial bersifat internal dan mungkin berubah.

## Responsif dan aksesibilitas

- Desktop: peta + daftar berdampingan; layar kecil: filter drawer, lalu peta dan daftar bertumpuk.
- Semua fungsi dapat dijalankan dengan keyboard; fokus terlihat; target sentuh minimal 44 px.
- Legenda peta dan badge tidak hanya mengandalkan warna.
- Tabel mendukung scroll horizontal pada layar kecil dan menjaga header kolom tetap terbaca.

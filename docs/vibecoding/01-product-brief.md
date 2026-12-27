# Product brief — DataFnB

## Ringkasan

DataFnB adalah atlas data FnB lokal untuk membantu calon pemilik usaha membandingkan **lokasi** dan **niche/speciality** di Banyuwangi Kota. Produk menampilkan bukti, cakupan, dan batasan data; bukan mesin yang menjamin omzet atau memutuskan lokasi secara otomatis.

**Pertanyaan produk:** “Di kawasan mana kategori/niche tertentu masih jarang terlayani, dan apa bukti yang mendukung pengamatan itu?”

## Pengguna utama

- Calon pemilik coffee shop/kafe yang ingin membandingkan area sebelum survei lapangan.
- Teman/mitra yang perlu melihat persaingan, harga, speciality, dan kualitas data secara cepat.
- Pemilik proyek yang melakukan verifikasi dan input survei.

## Pekerjaan yang ingin diselesaikan (jobs to be done)

1. Pilih kecamatan/area, lalu lihat jumlah dan persebaran pesaing per kategori.
2. Filter coffee shop/kafe berdasarkan speciality, kisaran harga, dan kelengkapan data.
3. Bandingkan beberapa kawasan dengan indikator yang dapat dijelaskan.
4. Buka satu POI dan lihat sumber, tanggal, serta tingkat keyakinan setiap informasi.
5. Temukan area dengan sedikit sinyal untuk niche tertentu sebagai **hipotesis survei**, bukan rekomendasi pasti.

## Sasaran MVP

- Menampilkan POI FnB pada peta dan daftar, dengan filter kecamatan dan kategori.
- Menampilkan ringkasan kawasan: jumlah POI, sebaran kategori/tag, median harga acuan bila ada, dan cakupan tier.
- Membantu melihat gap niche × kawasan tanpa menyembunyikan area yang datanya sedikit.
- Membedakan data OSM/survei/menu publik dari snapshot Google/TikTok internal.
- Memudahkan kembali ke sumber dan mencatat temuan lapangan.

## Cakupan

- Wilayah awal: Banyuwangi inti + bagian urban Giri, Glagah, Kalipuro selatan, dan Kabat utara seperti konfigurasi. Batas presisi masih perlu poligon wilayah.
- Kategori: semua FnB termasuk angkringan; eksplorasi awal fokus `coffee_shop` dan `cafe`.
- Platform awal: skrip Python yang ada, ekspor tabel, peta HTML. Streamlit dapat menjadi dashboard fase sesudah data dasar teruji.

## Bukan sasaran MVP

- Prediksi omzet/laba atau klaim “lokasi terbaik”.
- Social listening semua akun/video TikTok atau pengumpulan komentar orang.
- Data reviewer, nomor telepon, foto wajah, atau data pribadi.
- Dashboard real-time, login multi-pengguna, pembayaran, atau aplikasi transaksi.
- Publikasi rating/jumlah ulasan/field Google mentah.

## Ukuran keberhasilan

- Pengguna dapat menjawab “apa yang ada di area ini?” dan “seberapa lengkap bukti datanya?” tanpa membuka banyak file mentah.
- Setiap angka memiliki definisi, wilayah, tanggal, dan `n` yang jelas.
- Pengguna dapat melihat nilai kosong dan keterbatasan; data kosong tidak diubah menjadi nol.
- Peta, tabel, dan kartu kawasan konsisten pada filter yang sama.
- Tidak ada data internal yang lolos ke ekspor publik.

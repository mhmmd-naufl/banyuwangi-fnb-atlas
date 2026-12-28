# Alur survei HP, Google Sheets, dan file lokal

## Ringkasnya

- **Google Sheets**: tempat mencatat kunjungan lewat HP.
- **Google Apps Script**: membuat `survei_id` dan memperbarui status kunjungan di Sheets.
- **File lokal**: salinan utama data; skrip Python menggabungkan hasil Sheets ke satu master tetap dan menyimpan satu backup bergilir.
- **GitHub**: menyimpan kode/panduan, bukan workbook survei terisi.

Ketiganya tidak tersinkron otomatis. Apps Script tidak dapat menulis langsung ke file di laptop.

## Siapkan Google Sheets satu kali

1. Buat salinan pribadi di Google Drive. Jangan unggah seluruh `survei_diisi.xlsx` karena memuat kolom `gmaps_*` dan snapshot Maps.
2. Buat tab `Kandidat` dengan kolom `poi_id` dan nama tempat yang membantu mengenali lokasi. Nama dan ID dari daftar Maps tetap data internal; simpan hanya jika kamu setuju menaruh salinan terbatas itu di akun Google pribadi. Jangan bagikan publik.
3. Buat tab `Survei` dengan kolom survei dari template lokal, ditambah `poi_id`. Pastikan header kunci tepat bernama `survei_id` dan `poi_id`. Satu baris berarti satu kunjungan. Pastikan zona waktu spreadsheet `Asia/Jakarta` agar tanggal otomatis sesuai waktu Banyuwangi.
4. Di komputer, buka **Ekstensi → Apps Script**, salin isi `scripts/google_sheets/Code.gs`, lalu simpan. Ini setup satu kali; tidak perlu membuka Apps Script dari HP.
5. Setelah itu, isi tab `Survei` lewat aplikasi Google Sheets. Pilih nama tempat pada dropdown `nama_tempat`; script mencari nama yang sama di tab `Kandidat`, lalu mengisi `poi_id`, alamat, kategori, dan koordinat secara otomatis. Kamu tidak perlu mengisi atau mengubah `poi_id` manual. Script membuat `survei_id` dan mengisi tanggal hari ini bila tanggal masih kosong. Memilih `poi_id` dianggap mulai mencatat kunjungan. Tanggal yang sudah diisi manual tidak ditimpa. Tab `Kandidat` menampilkan status, jumlah kunjungan, dan tanggal kunjungan terakhir.

Script hanya bekerja pada Google Sheets yang terhubung dengannya. Mengedit file lewat aplikasi Excel atau mengedit saat offline tidak menjalankan script sampai perubahan tersimpan di Sheets.

## Ambil hasil Sheets ke file lokal

1. Di Google Sheets, unduh sebagai **Microsoft Excel (.xlsx)**. Biarkan tab hasil bernama `Survei`.
2. Di komputer, buka PowerShell pada folder proyek, lalu jalankan:

   ```powershell
   python scripts/import_survei_google_sheets.py --export "$env:USERPROFILE\Downloads\survei_hp.xlsx"
   ```

   Ganti `survei_hp.xlsx` dengan nama/path file yang kamu unduh.
3. Impor pertama membaca `data/reference/survei_diisi.xlsx` dan membuat master kerja `data/reference/survei_diisi_lokal.xlsx`. File sumber awal tetap utuh.
4. Pada impor berikutnya, jalankan perintah yang sama. Skrip otomatis memakai master kerja tadi dan menyimpan versi sebelumnya sebagai `survei_diisi_lokal_backup.xlsx` sebelum memperbaruinya. Hanya ada satu master kerja dan satu backup bergilir.

## Aturan impor

- `poi_id` menghubungkan kunjungan dengan tempat. Tempat yang sama boleh muncul pada banyak baris.
- `survei_id` mengidentifikasi satu kunjungan. Apps Script membuatnya sekali saat baris mulai diisi; impor ulang dengan ID yang sama memperbarui catatan yang sama, bukan membuat duplikat.
- Isian baru memakai baris kandidat kosong yang cocok dengan `poi_id`; kunjungan berikutnya untuk tempat yang sama menjadi baris baru.
- Baris kosong/non-kunjungan dilewati. Isian kunjungan tanpa `survei_id`, `poi_id` yang tidak dikenal, atau ID duplikat dalam ekspor ditolak dengan pesan kesalahan.
- Kolom kosong dari Sheets tidak menghapus isian lokal. Kolom `gmaps_*` tidak pernah diimpor.
- Setelah impor, tab `Daftar_CoffeeShop` lokal dihitung ulang: `status_survei`, `jumlah_kunjungan`, dan `kunjungan_terakhir`.
- Jika ingin mengoreksi nilai lokal menjadi kosong, lakukan koreksi manual setelah memeriksa hasil; impor sengaja tidak memakai sel kosong untuk menghapus data.

## Batas dan keamanan

- Jangan unggah raw JSON, rating/jumlah ulasan Maps, URL Maps, jadwal Maps, atau kolom `gmaps_*` ke Sheets tanpa keputusan eksplisit. Pilih akses terbatas dan jangan jadikan publik.
- File ekspor Sheets dan workbook survei terisi tetap lokal/internal dan tidak boleh di-commit ke GitHub.
- Tidak ada koneksi langsung Sheets ↔ laptop. Untuk alur sederhana, ekspor `.xlsx` lalu jalankan skrip impor lokal.

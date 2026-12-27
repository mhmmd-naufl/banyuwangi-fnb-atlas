# data/reference

`survei_template.xlsx` adalah master yang boleh di-commit. `survei_diisi.xlsx` dan `survei_diisi_detail.xlsx` adalah salinan kerja lokal berisi kandidat Google Maps + isian lapangan; keduanya di-ignore Git karena memuat data internal.

| File | Isi |
|---|---|
| `survei_template.xlsx` | Template observasi lapangan (1 baris = 1 kunjungan) — Excel, ada dropdown & sheet `Daftar` pilihan tag. Penjelasan kolom: `docs/05-taksonomi-speciality.md` |
| `survei_diisi.xlsx` | Salinan kerja lokal: berisi 666 kandidat awal nama coffee shop/kafe dari Google Maps; verifikasi dulu, lalu lengkapi kolom survei setelah berkunjung (tidak di-commit/dipublikasikan mentah) |
| `survei_diisi_detail.xlsx` | Salinan lokal yang sama, ditambah detail profil Google Maps pada sheet `Daftar_CoffeeShop` (internal; tidak di-commit/dipublikasikan mentah) |
| `golden_set.csv` | (nanti) sampel manual 30–50 POI untuk uji presisi/recall |

Cara pakai:

1. Master: `survei_template.xlsx`. Salinan kerja yang sudah disiapkan: `survei_diisi.xlsx` (jangan ditimpa dari master).
2. Di `survei_diisi.xlsx`, cek sheet `Daftar_CoffeeShop` untuk daftar/sumber; sheet `Survei` berisi nama, alamat, kategori kandidat, serta kolom `gmaps_*` hasil Maps. `gmaps_*` adalah snapshot internal, bukan observasi lapangan. Baris kandidat belum berarti sudah dikunjungi—lengkapi data survei setelah kunjungan, dan hapus/abaikan yang bukan coffee shop.
3. Kolom kategori, format, parkir, noise, rating rasa, serta status Maps punya dropdown. Fasilitas memakai `ada/tidak ada`; Wi-Fi, colokan, dan mesin espresso memakai `punya/tidak punya`. Tanggal dan kolom angka tervalidasi; harga isi angka saja tanpa `Rp`/titik (contoh: `18000`). `metode_seduh`, `biji_kopi`, `segmen_pengunjung`, dan `speciality_tags` punya dropdown saran; untuk beberapa pilihan, pisahkan nilai dengan `;`. `daftar_menu_kopi_lain` tetap teks bebas karena nama dan harga item berbeda tiap tempat.
4. `speciality_tags` dipisah `;`, contoh: `specialty_coffee;wifi_kerja;outdoor`.
5. `daftar_menu_kopi_lain` dipisah `;`, contoh: `V60 Gayo 30000;Cold Brew 28000`.
6. Template bisa dibuat ulang kapan saja: `python scripts/buat_template_survei.py`.

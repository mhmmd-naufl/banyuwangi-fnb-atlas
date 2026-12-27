# data/reference

Data referensi kecil yang **boleh ikut di-commit** (bukan data mentah scraping).

| File | Isi |
|---|---|
| `survei_template.xlsx` | Template observasi lapangan (1 baris = 1 kunjungan) — Excel, ada dropdown & sheet `Daftar` pilihan tag. Penjelasan kolom: `docs/05-taksonomi-speciality.md` |
| `survei_diisi.xlsx` | (nanti) hasil isian survei lapangan milikmu — salin dari template lalu isi |
| `golden_set.csv` | (nanti) sampel manual 30–50 POI untuk uji presisi/recall |

Cara pakai:

1. Salin `survei_template.xlsx` menjadi `survei_diisi.xlsx`.
2. Baca sheet `Petunjuk` (ada contoh isian), lalu isi di sheet `Survei`: satu baris per kunjungan; kolom yang belum tahu dikosongkan (bukan 0).
3. Kolom ber-dropdown tinggal pilih. Harga angka saja, tanpa `Rp`/titik (contoh: `18000`).
4. `speciality_tags` dipisah `;`, contoh: `specialty_coffee;wifi_kerja;outdoor`.
5. `daftar_menu_kopi_lain` dipisah `;`, contoh: `V60 Gayo 30000;Cold Brew 28000`.
6. Template bisa dibuat ulang kapan saja: `python scripts/buat_template_survei.py`.

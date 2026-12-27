# data/reference

Data referensi kecil yang **boleh ikut di-commit** (bukan data mentah scraping).

| File | Isi |
|---|---|
| `survei_template.csv` | Template observasi lapangan (1 baris = 1 kunjungan). Penjelasan kolom: `docs/05-taksonomi-speciality.md` |
| `survei_diisi.csv` | (nanti) hasil isian survei lapangan milikmu — salin dari template lalu isi |
| `golden_set.csv` | (nanti) sampel manual 30–50 POI untuk uji presisi/recall |

Cara pakai:

1. Salin `survei_template.csv` menjadi `survei_diisi.csv`.
2. Isi satu baris per kunjungan; kolom yang belum tahu dikosongkan (bukan 0).
3. `speciality_tags` dipisah `;`, contoh: `specialty_coffee;wifi_kerja;outdoor`.
4. `daftar_menu_kopi_lain` dipisah `;`, contoh: `V60 Gayo 30000;Cold Brew 28000`.

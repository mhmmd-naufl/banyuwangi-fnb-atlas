# 05 — Taksonomi Speciality, Harga Acuan Kopi & Template Survei

Dokumen kerja untuk pertanyaan: **"apa yang khas dari tiap tempat?"**

## Aturan bukti (berlaku untuk semua tag)

- Setiap tag wajib punya `sumber` + `bukti` (kutipan nama/menu/bio/foto) + `keyakinan`.
- **Tidak ada bukti → tidak ada tag.** Lebih baik `null` daripada mengira-ngira.
- Satu POI boleh punya banyak tag (multi-label).
- Tag dari sumber Google/ulasan/sosmed = internal; tag dari OSM/nama/menu/survei = boleh publik.

## A. Vocab speciality tags (draft v0.2)

### Kopi & minuman

| Tag | Definisi | Cara deteksi |
|---|---|---|
| `specialty_coffee` | Ada menu seduh manual: V60/pour over, aeropress, syphon, cold drip, tubruk premium | menu, survei, nama |
| `espresso_based` | Menu berbasis espresso (americano, latte, cappuccino, dll.) | menu, survei |
| `kopi_susu_signature` | Punya racikan kopi susu sendiri dengan nama sendiri (nama kafe/brand) | menu (`is_signature`), survei, bio IG |
| `kopi_susu_aren` | Kopi susu dengan gula aren | menu, nama, survei |
| `roastery_sendiri` | Memanggang biji kopi sendiri | menu, bio IG, survei |
| `biji_lokal` | Memakai biji dari petani/daerah lokal (Ijen/Banyuwangi) | menu, bio IG, survei |
| `single_origin` | Mencantumkan biji single origin | menu |
| `cold_brew` | Ada menu cold brew | menu, survei |
| `non_kopi_lengkap` | Ada menu non-kopi (matcha, coklat, teh, jus) | menu, survei |

### Suasana & fasilitas

| Tag | Definisi | Cara deteksi |
|---|---|---|
| `wifi_kerja` | WiFi + colokan + meja → cocok buat kerja/belajar | survei, ulasan, bio |
| `nongkrong` | Cocok untuk nongkrong/hangout | survei, ulasan |
| `keluarga` | Ramah keluarga/anak | survei, ulasan |
| `romantis` | Suasana tenang/intim | survei, ulasan |
| `outdoor` | Ada area outdoor | survei, ulasan |
| `view_alam` | Ada view alam (sawah, pantai, gunung, kolam) | survei, ulasan |
| `live_music` | Ada live music / musik rutin | survei, ulasan, bio IG |
| `pet_friendly` | Menerima hewan peliharaan | survei, ulasan |
| `smoking_area` | Ada area merokok | survei |
| `private_room` | Ada ruangan privat | survei |
| `meeting_room` | Ada ruang meeting/komunitas | survei |
| `kids_friendly` | Ada fasilitas anak (playground, kursi bayi) | survei, ulasan |
| `buka_malam` | Tutup jam 22.00 atau lebih | jam buka |
| `buka_24_jam` | Buka 24 jam | jam buka |
| `parkir_luas` | Parkir mobil luas | survei |
| `angkringan_malam` | Angkringan/wedangan malam | nama, survei |

### Makanan

| Tag | Definisi | Cara deteksi |
|---|---|---|
| `ada_makanan_berat` | Ada menu makan berat (nasi, mie, ayam, dll.) | menu, survei |
| `pastry_bakery` | Ada pastry/roti/kue | menu, survei |
| `dessert` | Ada dessert/es krim | menu, survei |
| `menu_lokal` | Menu khas lokal (mis. mendoan, sego tempong, rujak soto) | menu, survei |

### Model usaha / format (field `format` di `poi`)

`cafe_dine_in` · `coffee_shop_dine_in` · `takeaway_kiosk` · `drive_thru` · `gerobak` ·
`container` · `rooftop` · `tenant_food_court` · `angkringan` · `unknown`

## B. Menu kopi & harga acuan

**Prinsip: semua item kopi dicatat, bukan cuma 3 anchor.** Pembersihan dilakukan di
fase cleaning (Minggu 3), jadi saat pengumpulan tidak perlu rapi-rapi dulu.

### Yang dicatat per item (`menu_item`)

- `nama_item` **apa adanya** di menu (termasuk nama aneh/signature)
- `harga_idr` (null kalau tidak tercantum), `ukuran`, `suhu` (panas/dingin/keduanya)
- `kelompok`: `kopi_espresso`, `kopi_susu`, `kopi_manual_brew`, `kopi_lain`, `non_kopi`,
  `makanan`, `dessert`, `other`
- `is_signature`: true kalau racikan khas dengan nama sendiri (mis. "Kopi <Nama Kafe>",
  "Es Kopi Susu Gula Aren" racikan rumah)
- `sumber`, `bukti_url` / `foto_ref`, `tanggal_ambil`

### Aturan turunan harga acuan (`poi_harga`)

| Kolom | Aturan matching `nama_item` |
|---|---|
| `harga_americano` | mengandung `americano` / `amerikano` / `long black` / `lungo` |
| `harga_kopi_susu` | mengandung `kopi susu` (**termasuk** `es kopi susu`, `kopi susu gula aren`, `kopi susu aren`) **atau** item ber-`is_signature=true` berkelompok `kopi_susu` (signature bernama kafe) |
| `harga_latte` | mengandung `latte` tapi **bukan** `matcha latte` / `taro latte` / `red velvet` (non-kopi) |
| `harga_kopi_min/max` | semua item `kelompok` berawalan `kopi_` |
| `harga_menu_min/max` | semua item berharga |

Catatan cleaning:
- Harga acuan diambil dari ukuran **reguler** (kalau hanya ada satu ukuran, pakai itu);
  semua varian & ukuran tetap tersimpan di `menu_item`.
- Kalau ada beberapa varian (aren, regal, butterscotch), semua dicatat; saat cleaning pilih
  varian reguler/original dan catat rentang variannya di laporan.
- Nama brand kafe dibuang saat mencocokkan (mis. "Kopi Kenangan Mantan" di kafe "Kenangan"
  → tetap `kopi_susu` + `is_signature=true`).
- Item ambigu → kolom `nama_kanonik = "perlu_review"`, dicek manual.
- Semua nama asli & harga asli tidak pernah ditimpa; hasil cleaning di kolom terpisah.

## C. Template survei lapangan

File: `data/reference/survei_template.xlsx` (sheet `Survei`; petunjuk & daftar pilihan tag ada di sheet `Petunjuk` dan `Daftar`; penjelasan singkat di `data/reference/README.md`).
Satu baris = satu kunjungan ke satu tempat. Isi yang belum tahu dengan kosong, jangan 0.

| Kolom | Isi | Contoh |
|---|---|---|
| `survei_id` | unik | `SRV-001` |
| `tanggal_kunjungan` | YYYY-MM-DD | `2026-12-20` |
| `nama_tempat` | nama usaha | `Kopi Contoh` |
| `area_atau_alamat` | jalan/kelurahan/patokan | `Jl. Basuki Rahmat, Kepatihan` |
| `kategori_perkiraan` | kategori menurutmu | `coffee_shop` / `angkringan` / `cafe` |
| `format_tempat` | format fisik | `dine_in` / `takeaway_kiosk` / `gerobak` / `rooftop` |
| `harga_americano`, `harga_kopi_susu`, `harga_latte` | harga aktual (Rupiah, angka saja) | `18000` |
| `harga_menu_min`, `harga_menu_max` | rentang harga menu | `8000`, `45000` |
| `daftar_menu_kopi_lain` | item kopi lain + harga, dipisah `;` | `V60 Gayo 30000;Cold Brew 28000` |
| `kapasitas_kursi` | perkiraan jumlah kursi | `24` |
| `indoor`, `outdoor` | ada area tsb? | `ya` / `tidak` |
| `parkir` | `tidak` / `motor` / `motor_mobil` / `luas` | `motor_mobil` |
| `wifi`, `colokan_listrik`, `mushola`, `toilet`, `smoking_area`, `ruang_meeting` | `ya` / `tidak` | |
| `jam_buka_aktual` | jam sebenarnya saat kunjungan | `10.00-23.00` |
| `jumlah_staf` | perkiraan staf di tempat | `3` |
| `mesin_espresso` | ada mesin espresso? | `ya` / `tidak` / `tidak_tahu` |
| `metode_seduh` | manual brew yang terlihat/ditawarkan | `V60;tubruk` |
| `biji_kopi` | informasi biji (lokal/roastery sendiri/lain) | `lokal Ijen` |
| `menu_signature` | menu andalan/terlaris menurut barista/menu | `Es Kopi Susu Aren` |
| `keramaian_30menit` | perkiraan pengunjung yang datang dalam 30 menit saat kunjungan | `12` |
| `segmen_pengunjung` | yang terlihat: pelajar, pekerja remote, keluarga, wisatawan, dll. | `pekerja remote;pelajar` |
| `noise` | `tenang` / `sedang` / `ramai` | `sedang` |
| `rating_rasa_1_5` | penilaian pribadi rasa kopi (1–5) | `4` |
| `speciality_tags` | tag yang relevan, dipisah `;` | `specialty_coffee;wifi_kerja` |
| `catatan` | hal menarik / pembeda | `barista ramah, ada kelas seduh` |
| `foto_ref` | nama file foto (opsional) | `foto/kopi_contoh_menu.jpg` |

**Data survei yang sudah kamu miliki** cukup diisikan ke template ini (satu baris per
tempat); setelah itu di-match ke `poi_id` dan dipakai untuk memverifikasi harga acuan
serta tag speciality.

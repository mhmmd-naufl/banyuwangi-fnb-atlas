# Kontrak data untuk UI dan pipeline

Dokumen ini adalah ringkasan implementasi. Definisi lengkap tetap di `docs/04-skema-data.md`.

## Entitas yang dipakai produk

| Entitas | Kegunaan di UI | Aturan |
|---|---|---|
| `poi` | marker, baris daftar, kartu tempat | satu lokasi usaha; cabang berbeda adalah POI berbeda |
| `poi_tag` | filter dan ringkasan speciality | setiap tag harus punya sumber, bukti, keyakinan, tanggal |
| `menu_item` | menu dan perbandingan harga | satu item asli per baris; harga Rupiah integer/null |
| `poi_harga` | harga acuan/kisaran per POI dan tanggal | turunan menu; jangan isi jika anchor tak ada |
| `poi_snapshot` | tren internal rating/review/jam | sumber Google; tidak masuk publik |
| `survei` | validasi lapangan | observasi pribadi; jangan isi otomatis dari Maps |
| `social_snapshot` | aktivitas akun bisnis publik | fase lanjutan; hanya profil bisnis yang diverifikasi |
| `kartu_kawasan` | agregat per area/kategori | tampilkan denominator, periode, dan cakupan tier |

## Identitas dan provenance

- `poi_id` stabil sesuai `docs/04-skema-data.md`; simpan ID sumber asli terpisah.
- Satu nama tidak selalu satu usaha; cocokkan koordinat dan alamat sebelum dedupe.
- Waktu pengambilan (`collected_at`) UTC; tanggal snapshot dalam format ISO `YYYY-MM-DD`.
- Simpan label sumber dan URL bila boleh; jangan hilangkan jejak asal data saat transformasi.
- Jangan menyamakan ID Google dengan `poi_id` lokal.

## Nilai kosong dan tipe

- Tidak diketahui/tidak tersedia = `null` atau sel kosong. `0` berarti nilai nol yang benar-benar terukur.
- Harga dan hitungan adalah integer; rating adalah angka desimal; koordinat WGS84.
- Jam buka mingguan berupa struktur/JSON, bukan kalimat gabungan yang sulit diparsing.
- Timestamp data sosial/Google adalah snapshot sesaat, bukan nilai permanen.
- Nama kategori/tag mengikuti kode kanonik di `config/kategori.toml` dan `docs/05-taksonomi-speciality.md`.

## Tier kualitas

- `T0`: nama, kategori, koordinat dasar.
- `T1`: atribut listing/snapshot eksternal (Google = internal).
- `T2`: menu publik dan speciality yang berbukti.
- `T3`: survei lapangan.

UI harus memperlihatkan tier atau indikator kelengkapan. Jangan membandingkan median kawasan tanpa menampilkan jumlah observasi dan jumlah nilai valid.

## Batas publikasi

- OSM: atribusi dan ketentuan ODbL wajib dipenuhi.
- Survei milik proyek dan menu yang benar-benar dipublikasikan dapat masuk layer publik setelah review.
- Google/TikTok dan hasil turunan yang dibatasi tetap internal. `gmaps_*` di workbook bukan kolom survei lapangan.
- Jangan menyimpan nomor HP, identitas reviewer, komentar personal, atau foto orang.

## Metrik minimum untuk dashboard

- `n_poi`, per kategori/area.
- `n_tier` dan cakupan nilai per field.
- Median harga acuan dan `n` yang membentuk median.
- Jumlah POI/tag per speciality dan area.
- Rating/review median hanya dalam mode internal dengan tanggal snapshot.
- Review velocity hanya bila terdapat dua snapshot valid dan jeda hari positif.
- Sebutan “gap niche” harus menyebut kriteria (mis. `n_poi <= ambang`) dan bukan dianggap bukti permintaan.

# Design system — DataFnB

Arah visual produk: **Atlas Lapangan Banyuwangi** — alat eksplorasi data lokal yang terasa editorial, hangat, dan dapat dipercaya. Prioritaskan keterbacaan angka/peta; hindari tampilan dashboard generik atau efek dekoratif yang mengganggu analisis.

## Token visual

| Token | Nilai | Penggunaan |
|---|---|---|
| `ink` | `#20352F` | teks utama, navigasi gelap |
| `forest` | `#315C4B` | aksi utama, fokus aktif |
| `leaf` | `#6D8768` | aksen sekunder |
| `cream` | `#F5F0E6` | latar utama |
| `paper` | `#FFFEFA` | kartu dan panel |
| `amber` | `#C4873D` | sorotan, harga, perhatian |
| `brick` | `#A64F42` | peringatan/risiko; jangan dipakai untuk dekorasi |
| `muted` | `#69746D` | teks sekunder |
| `line` | `#D9DED5` | batas tabel/panel |

Buat pasangan foreground/background yang memenuhi WCAG AA: kontras teks normal minimal 4.5:1 dan teks besar minimal 3:1. Jangan mengandalkan warna saja untuk membedakan kategori atau status; tambahkan label, ikon, atau pola.

## Tipografi dan angka

- Judul/heading boleh memakai serif sistem yang berkarakter (`Georgia` sebagai fallback); UI dan isi memakai sans-serif sistem yang mudah dibaca. Jangan mengunduh font eksternal tanpa kebutuhan.
- Teks isi minimal 16 px bila platform memungkinkan; caption/data padat jangan di bawah 14 px.
- Gunakan angka tabular untuk harga, rating, hitungan POI, dan persentase.
- Batasi lebar paragraf panjang sekitar 65–75 karakter agar mudah dipindai.

## Spasi dan komponen

- Gunakan skala 4/8 px: 4, 8, 12, 16, 24, 32, 48, 64.
- Panel bertingkat memakai radius konsentris; kartu tidak perlu garis tebal dan bayangan berlebihan.
- Target sentuh minimal 44×44 px. Semua kontrol punya label terlihat, status fokus keyboard, dan state disabled/loading/error.
- Tabel harus punya header jelas, sort/filter yang dapat diakses, format unit, dan tampilan nilai kosong sebagai “Belum ada data” atau `—`, bukan 0.

## Peta dan visualisasi

- Legenda selalu terlihat; pin bisa dibedakan tanpa warna saja (kategori, bentuk, atau label).
- Cluster marker saat zoom jauh; popup ringkas, panel detail untuk informasi panjang.
- Cantumkan sumber dan tanggal snapshot untuk setiap layer. Data internal Google/TikTok tidak ditampilkan dalam mode publik.
- Chart selalu mencantumkan satuan, denominator, wilayah, periode, dan jumlah data valid (`n`). Untuk data kecil, tampilkan peringatan cakupan.

## Responsif dan motion

- Desktop: peta + panel daftar/detail berdampingan. Layar sempit: filter sebagai drawer, peta dan daftar ditumpuk, bukan dipaksa dua kolom.
- Animasi hanya untuk transisi sesekali, 150–250 ms, tanpa menghalangi interaksi. Hormati `prefers-reduced-motion`.
- Hindari hover-only affordance dan jangan membuat informasi penting muncul hanya saat hover.

# Prompt siap pakai untuk coding agent

Salin blok yang sesuai, lalu isi bagian dalam kurung. Jangan mulai dengan prompt “buat seluruh aplikasi sekaligus”.

## A. Prompt konteks proyek

```text
Kamu bekerja di repo DataFnB. Sebelum mengubah apa pun, baca AGENTS.md,
DESIGN.md, docs/vibecoding/00-context.md dan dokumen data yang relevan.

Produk: atlas data FnB Banyuwangi Kota untuk membantu membandingkan lokasi
serta niche. Wilayah dan kategori kanonis ada di config/. Skema ada di
docs/04-skema-data.md. Google/TikTok adalah data internal; data pribadi
reviewer/nomor HP tidak boleh dikumpulkan. Null bukan nol. Jangan commit/push.

Tugas sesi ini: [TUJUAN KECIL]
File yang boleh diubah: [DAFTAR / “usulkan dulu bila perlu file baru”]
Acceptance criteria: [CHECKLIST YANG BISA DITES]

Jangan mengarang data. Pertahankan pola repo. Sebelum selesai jalankan tes
relevan dan laporkan perubahan, hasil tes, serta keterbatasan.
```

## B. Implementasi fitur

```text
Implementasikan [fitur] sebagai satu vertical slice.

Pengguna ingin: [KEPUTUSAN / ALUR]
Input yang tersedia: [FILE / SKEMA / SUMBER]
Output yang diharapkan: [SCREEN / FILE / FUNGSI]
Aturan penting: [INTERNAL VS PUBLIK / NULL / LISENSI]

Sebelum coding:
1. Tunjukkan file/pola yang akan dipakai.
2. Tulis acceptance criteria yang bisa diverifikasi.
3. Identifikasi data yang belum tersedia dan jangan menebaknya.

Sesudah coding:
- tes unit + cek setup;
- pastikan data internal tidak masuk public/;
- laporkan file, hasil, dan TODO yang tersisa.
```

## C. Bug fix

```text
Perbaiki bug berikut: [LANGKAH REPRO + HASIL AKTUAL + HASIL YANG DIHARAPKAN].

Cari akar masalah dahulu. Tambahkan tes regresi yang gagal sebelum perbaikan.
Jangan lakukan refactor tak terkait. Pastikan perilaku data kosong, duplicate
branch, dan pemisahan internal/publik tetap benar.
```

## D. UI/peta/dashboard

```text
Rancang/implementasikan [HALAMAN/KOMPONEN] sesuai DESIGN.md dan
 docs/vibecoding/04-ui-spec.md.

Tujuan pengguna: [SATU KEPUTUSAN]
Data yang boleh tampil: [PUBLIC / INTERNAL + FIELD]
Filter: [AREA, KATEGORI, TAG, HARGA, TIER]
Acceptance: keyboard-accessible, loading/empty/error states, jumlah sampel,
sumber/tanggal terlihat, peta dan kartu memakai filter yang sama.

Jangan memakai data contoh yang menyerupai data asli tanpa label demo.
Jangan tampilkan field Google/TikTok di mode publik.
```

## E. Review sebelum merge

```text
Review perubahan ini terhadap AGENTS.md, DESIGN.md, kontrak data dan acceptance criteria.
Cari khususnya: kebocoran data internal, null menjadi 0, rating Maps tercampur
rating rasa, harga tak berbukti, join cabang salah, filter/denominator keliru,
aksesibilitas keyboard/kontras, dan tes yang hilang.
Laporkan temuan berdasarkan tingkat risiko; jangan mengedit file kecuali diminta.
```

## F. Prompt untuk tugas TikTok yang patuh

```text
Buat rancangan/collector hanya untuk akun bisnis TikTok yang terverifikasi
sebagai milik POI dan untuk data yang boleh diakses sesuai API/izin.
Catat handle, URL, sumber pencocokan, confidence, waktu snapshot, bio/link,
angka profil yang memang terlihat, serta metadata video publik yang diizinkan.
Jangan mengambil komentar beserta akun komentator, follower list, konten privat,
atau melewati login/CAPTCHA/rate limit. Bila API tidak mengizinkan target ini,
beri tahu keterbatasannya dan tawarkan input manual.
```

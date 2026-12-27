# Paket dokumen Vibe Coding — DataFnB

Dokumen ini menjadi brief yang bisa diberikan ke coding agent (OpenCode, Codex, Claude Code, atau alat sejenis) ketika mulai membangun peta/dashboard DataFnB. Fokusnya menjaga konsistensi produk, data, dan UI sepanjang iterasi.

## Urutan baca

1. `AGENTS.md` — aturan kerja, privasi, sumber, dan cara memverifikasi perubahan.
2. `00-context.md` — kondisi repo dan invarian proyek.
3. `01-product-brief.md` — pengguna, masalah, fitur MVP, dan hal yang tidak akan dibuat.
4. `02-architecture.md` — struktur kode dan alur data saat ini/yang direncanakan.
5. `03-data-contracts.md` — batas field, sumber, null, tier, dan pemisahan internal/publik.
6. `04-ui-spec.md` bersama `DESIGN.md` — halaman, alur eksplorasi, dan bahasa visual.
7. `05-roadmap.md` — urutan implementasi dan acceptance criteria.
8. `06-agent-prompts.md` — prompt siap salin untuk implementasi, bug fix, dan review.
9. `07-google-sheets-workflow.md` — alur mobile input, Sheets, file lokal, dan GitHub.

## Dokumen kanonis

Paket ini **tidak menggantikan** dokumen riset/skema yang sudah ada. Untuk keputusan sumber, lisensi, dan publikasi, ikuti `docs/03-sumber-data.md`; untuk nama tabel/field ikuti `docs/04-skema-data.md`; untuk vocabulary speciality ikuti `docs/05-taksonomi-speciality.md`; untuk batas wilayah dan kategori ikuti `config/area.toml` dan `config/kategori.toml`.

Jika ada konflik: aturan privasi/publikasi dan skema kanonis menang. Ajukan perubahan dokumen sebelum mengubah kontrak data.

## Kondisi proyek saat dokumen dibuat

- Collector OSM serta collector Google Maps (daftar dan detail bisnis) sudah ada.
- Data Google Maps dan workbook kerja survei disimpan lokal/di-ignore Git.
- Belum ada dashboard/web app yang selesai. Hasil fase pertama yang direncanakan: tabel olahan, kartu kawasan, dan peta HTML; dashboard interaktif masuk setelah data pipeline stabil.
- Angka jumlah POI di file lokal berubah mengikuti snapshot dan tidak boleh dianggap sebagai target permanen.

## Cara memakai dengan AI

Mulai sesi dengan prompt di `06-agent-prompts.md`; sebutkan satu deliverable kecil, file yang boleh berubah, sumber data, dan acceptance criteria. Hindari prompt “buat semuanya sekaligus”. Setelah tiap vertical slice, jalankan tes dan cek tampilan/cakupan data.

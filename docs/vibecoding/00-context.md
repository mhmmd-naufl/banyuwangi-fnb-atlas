# Konteks cepat untuk sesi Vibe Coding

## Produk

DataFnB adalah atlas data FnB Banyuwangi Kota untuk membantu calon pemilik usaha membandingkan area dan niche. Fokus eksplorasi awal: coffee shop/kafe, tetapi model kategori mencakup semua FnB termasuk angkringan.

## Status repo

- Python package internal: `src/datafnb/`.
- CLI collector: OSM dan Google Maps; ada juga pengayaan detail bisnis Google Maps.
- Template kerja survei Excel berisi kandidat lokal dan snapshot Maps. File tersebut di-ignore Git.
- Belum ada aplikasi dashboard yang selesai. Arah fase pertama: dataset olahan + peta HTML/kartu kawasan; dashboard interaktif masuk setelah data pipeline stabil.
- `docs/02-rencana-1-bulan.md` adalah rencana historis/target; cek status Git dan output sebelum menganggap checklist sudah selesai.

## Tujuan antarmuka

Bantu pengguna menjawab: “Ada usaha apa di area ini?”, “Seberapa banyak bukti untuk niche ini?”, dan “Data mana yang masih harus diverifikasi?” Jangan keluarkan jawaban tunggal tentang omzet/lokasi terbaik.

## Invarian yang tidak boleh berubah tanpa keputusan eksplisit

1. Wilayah sementara mengikuti `config/area.toml`; BBox bukan batas kecamatan resmi.
2. Kategori mengikuti `config/kategori.toml`.
3. Tag speciality wajib bukti dan sumber.
4. Rating Google bukan rating rasa survei; jam Maps bukan jam kunjungan; label harga Maps bukan harga menu terverifikasi.
5. Hasil Google/TikTok tetap internal; OSM perlu atribusi ODbL.
6. Tidak ada nomor telepon, identitas reviewer/komentator, foto orang, atau data pribadi.
7. Null/kosong berarti belum diketahui; jangan diganti nol atau ditebak.

## Rujukan utama

- Produk & scope: `docs/vibecoding/01-product-brief.md`
- Struktur repo: `docs/vibecoding/02-architecture.md`
- Data: `docs/vibecoding/03-data-contracts.md` dan `docs/04-skema-data.md`
- UI: `DESIGN.md` dan `docs/vibecoding/04-ui-spec.md`
- Rencana vertikal: `docs/vibecoding/05-roadmap.md`
- Prompt agent: `docs/vibecoding/06-agent-prompts.md`

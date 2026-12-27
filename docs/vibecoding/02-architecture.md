# Arsitektur — DataFnB

## Prinsip

- **Data pipeline dulu, UI kemudian.** UI membaca tabel olahan, bukan men-scrape sumber saat halaman dibuka.
- Modul transformasi dibuat sebagai fungsi Python yang dapat dites; skrip CLI menangani argumen, file, dan logging.
- Simpan provenance: sumber, ID sumber, waktu pengambilan, serta tier.
- Pisahkan raw/internal/public secara fisik dan logis.
- Mulai dengan file lokal (JSONL/CSV); jangan menambah database/server sebelum volume dan kebutuhan kolaborasi membenarkannya.

## Arsitektur yang ada

```text
config/*.toml
    ├── area dan kategori
    └── kata kunci pencarian
         ↓
scripts/collect_*.py → src/datafnb/collect/*
         ↓
data/raw/*.jsonl                 (lokal, internal/raw)
         ↓
normalisasi + klasifikasi + dedupe (src/datafnb/*)
         ↓
data/staging/ → data/processed/  (lokal/internal)
         ↓
analisis agregat → output/         (HTML/laporan lokal)
         ↓
public/                            (hanya data yang lolos aturan publikasi)
```

Saat ini collector OSM dan Google Maps sudah tersedia. Scraper Google menghasilkan data internal; raw file dan workbook kerja tidak boleh masuk Git. Struktur aplikasi/dashboard belum dibuat.

## Target fase produk

### Fase 1 — dataset, analisis, peta

1. Kumpulkan OSM dan sumber internal secara bertanggal.
2. Normalisasi nama/kategori, dedupe lintas sumber, simpan `source_ids`.
3. Tetapkan kecamatan hanya jika spatial join dapat dibuktikan; sementara tandai cakupan bbox.
4. Bentuk tabel sesuai `docs/04-skema-data.md`.
5. Hitung metrik/kartu kawasan dari dataset yang lolos pemeriksaan.
6. Buat peta HTML statis (rencana: Folium) dan ringkasan Markdown/CSV.
7. Buat ekspor publik terpisah dari tabel internal.

### Fase 2 — dashboard

Mulai dashboard setelah tabel dan metrik stabil. Pilihan paling sederhana untuk tahap awal adalah Streamlit yang membaca file processed/public. Jangan menambah React/API/DB kecuali ada kebutuhan nyata yang tidak dapat dipenuhi cara sederhana.

## Batas modul

- `src/datafnb/config.py`: config dan path.
- `src/datafnb/normalize.py`: normalisasi nama/ID.
- `src/datafnb/classify.py`: kategori kanonik.
- `src/datafnb/metrics.py`: fungsi metrik murni.
- `src/datafnb/collect/`: adapter sumber; jangan gabungkan scraping dan analisis.
- `scripts/`: CLI tipis, dapat dijalankan manual dan dapat diulang.
- `docs/`: keputusan, kontrak, dan definisi output.

## Keputusan implementasi

- Raw scrape: JSONL UTF-8, satu objek per baris, `collected_at` UTC.
- Tabel olahan fase pertama: CSV UTF-8 dengan kamus kolom; Parquet/database ditunda.
- Cache/hasil Google dan TikTok tetap lokal/internal, tidak disajikan dalam peta publik.
- Pengambilan jaringan tidak boleh menjadi bagian dari render UI.
- Operasi mahal atau volume besar harus punya batas, jeda, checkpoint/resume, dan log status.

## Gagal aman

- CAPTCHA/blokir: hentikan kolektor, jangan bypass.
- Kunci API hilang: berikan pesan jelas dan jangan mencetak secret.
- Data tak cocok area/tier: tampilkan sebagai belum terpetakan/unknown, bukan mengarang kecamatan.
- Data internal masuk jalur publik: build/export harus gagal atau mengecualikannya secara eksplisit.

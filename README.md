# DataFnB — Peta Data FnB Banyuwangi Kota

Dataset & analisis usaha FnB (fokus awal: **coffee shop / kafe**) di **Banyuwangi Kota**,
untuk membantu siapa pun yang mau buka usaha atau riset pasar FnB di Banyuwangi.

> Status: **Fase 0 — fondasi proyek (scaffold)**. Belum ada data yang dikumpulkan.
> Rencana lengkap ada di [`docs/`](docs/).

## Ringkasan

- **Ruang lingkup fase 1:** Kecamatan Banyuwangi (inti) + penyangga urban Giri, Glagah,
  Kalipuro selatan, Kabat utara → lihat [`config/area.toml`](config/area.toml).
- **Kategori fokus:** `coffee_shop`, `cafe` (kategori lain ikut terkumpul sebagai pembanding)
  → lihat [`config/kategori.toml`](config/kategori.toml).
- **Sumber data:** OpenStreetMap (Overpass) sebagai fondasi, Google Places API untuk
  pelengkap, survei lapangan untuk validasi. Detail & catatan legal:
  [`docs/03-sumber-data.md`](docs/03-sumber-data.md).
- **Output yang dituju:** dataset POI + snapshot berkala, kartu kawasan per kecamatan,
  peta interaktif, dan ringkasan untuk calon pemilik usaha.

## Mulai cepat

Butuh **Python 3.11+** (sudah ada di mesin ini). Fase 1 tidak butuh paket tambahan.

```powershell
# 1. Cek lingkungan & konfigurasi
python scripts/check_setup.py

# 2. Lihat query OSM tanpa memanggil jaringan
python scripts/collect_osm.py --dry-run

# 3. Ambil POI FnB Banyuwangi Kota dari OpenStreetMap -> data/raw/osm_poi_YYYYMMDD.jsonl
python scripts/collect_osm.py

# 4. Jalankan tes
python -m unittest discover -s tests -v
```

Paket analisis (`pandas`, `folium`, `pytest`) baru dibutuhkan mulai tahap analisis:
`pip install -r requirements.txt`.

## Struktur repo

```
DataFnB/
├─ config/
│  ├─ area.toml            # ruang lingkup wilayah (kecamatan, kelurahan fokus, bbox)
│  └─ kategori.toml        # kategori kanonik FnB + aturan klasifikasi
├─ docs/
│  ├─ 01-rencana-riset.md  # pertanyaan riset, metrik, output, non-goals
│  ├─ 02-rencana-2-minggu.md
│  ├─ 03-sumber-data.md    # perbandingan sumber data + etika/legal
│  └─ 04-skema-data.md     # skema tabel & kamus data
├─ src/datafnb/
│  ├─ config.py            # loader config & path
│  ├─ normalize.py         # normalisasi nama, ID POI/ulasan
│  ├─ classify.py          # klasifikasi POI -> kategori kanonik
│  ├─ metrics.py           # metrik (median, review velocity)
│  └─ collect/osm.py       # collector OpenStreetMap / Overpass
├─ scripts/
│  ├─ check_setup.py       # smoke test lingkungan
│  └─ collect_osm.py       # CLI collector OSM
├─ tests/                  # unit test (stdlib unittest)
├─ data/
│  ├─ raw/                 # respons mentah (tidak di-commit)
│  ├─ staging/             # hasil normalisasi awal (tidak di-commit)
│  ├─ processed/           # tabel siap analisis (tidak di-commit)
│  └─ reference/           # data referensi kecil, mis. golden set (boleh di-commit)
├─ notebooks/              # eksplorasi (kosong)
└─ output/                 # peta & ringkasan hasil (tidak di-commit)
```

## Prinsip data & etika

1. **Tanpa data pribadi.** Tidak menyimpan nama/profil reviewer atau akun pribadi.
   Ulasan (fase 2) disimpan anonim dan ter-hash.
2. **Provenance.** Setiap baris menyimpan `source`, `source_id`, `collected_at`, dan
   `snapshot_date`.
3. **Publikasi aman.** Yang dibagikan hanya data OSM (atribusi © OpenStreetMap
   contributors, ODbL) + hasil survei sendiri + agregat. Dump mentah Google/sosmed
   tidak dipublikasikan.
4. **Sopan ke server.** Rate limit, user-agent jelas, tidak ada scraping agresif.
5. **Rahasia.** Kunci API hanya di `.env` (tidak di-commit).

## Dokumen

- [`docs/01-rencana-riset.md`](docs/01-rencana-riset.md) — mau menjawab apa & ukurannya
- [`docs/02-rencana-2-minggu.md`](docs/02-rencana-2-minggu.md) — rencana kerja hari per hari
- [`docs/03-sumber-data.md`](docs/03-sumber-data.md) — sumber data mana yang dipakai & risikonya
- [`docs/04-skema-data.md`](docs/04-skema-data.md) — bentuk tabel & kolomnya

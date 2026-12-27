# DataFnB — Peta Data FnB Banyuwangi Kota

Dataset & analisis usaha FnB di **Banyuwangi Kota** — semua kategori, fokus kopi —
untuk membantu calon pemilik usaha memilih **lokasi** dan **niche / speciality**.

> Status: Collector OpenStreetMap dan pengayaan profil Google Maps tersedia. Snapshot
> Google Maps dan workbook survei terisi tetap lokal/internal, tidak disimpan di repo ini.
> Dashboard belum dibuat.

## Ringkasan

- **Ruang lingkup:** 5 kecamatan Banyuwangi Kota (Banyuwangi inti + penyangga Giri, Glagah,
  Kalipuro selatan, Kabat utara) → `config/area.toml`.
- **Kategori:** semua FnB termasuk **angkringan**; fokus analisis `coffee_shop` & `cafe`
  → `config/kategori.toml` + taksonomi speciality di `docs/05-taksonomi-speciality.md`.
- **Sumber data:** OpenStreetMap (fondasi publik) + survei lapangan (ground truth) +
  scraping Google Maps (internal & jalur belajar; medsos opsional).
- **Target waktu:** 1 bulan (4 minggu) → `docs/02-rencana-1-bulan.md`.
- **Publikasi:** terbuka, dengan aturan 3 lapis (mentah / internal / publik) →
  `docs/03-sumber-data.md`.
- **Output yang dituju:** dataset publik, peta HTML, kartu kawasan per kecamatan,
  lalu dashboard (backlog setelah 1 bulan).

## Rencana 1 bulan sekilas

| Minggu | Fokus | Hasil |
|---|---|---|
| 1 | Fondasi + OSM penuh 5 kecamatan + mulai belajar scraping | `poi` v0, peta coverage |
| 2 | Scraping Google Maps → snapshot #1 (internal) | `poi_snapshot`, tier T1 |
| 3 | Menu kopi (semua item), harga acuan, speciality tags, input survei | `menu_item`, `poi_tag`, `poi_harga`, tier T2–T3 |
| 4 | Kartu kawasan, snapshot #2, peta HTML, publikasi dataset v1 | Output + dataset publik |

## Mulai cepat

Butuh **Python 3.11+**. Fitur workbook dan collector Google Maps memerlukan paket dari `requirements.txt`.

```powershell
# 1. Cek lingkungan & konfigurasi
python scripts/check_setup.py

# 2. Lihat query OSM tanpa memanggil jaringan
python scripts/collect_osm.py --dry-run

# 3. Ambil POI FnB Banyuwangi Kota dari OpenStreetMap -> data/raw/osm_poi_YYYYMMDD.jsonl
python scripts/collect_osm.py

# 4. Jalankan tes
python -m unittest discover -s tests -v

# 5. Scraping Google Maps (data INTERNAL, butuh playwright + Chrome/Edge terpasang)
python scripts/collect_gmaps.py --dry-run                      # lihat URL pencarian
python scripts/collect_gmaps.py --queries "coffee shop" --limit 20   # uji cepat
python scripts/collect_gmaps.py --headful                      # browser terlihat; hentikan jika ada CAPTCHA/pemblokiran
python scripts/collect_gmaps.py                                # semua query di config/queries.toml

# 6. Detail bisnis dari kandidat spreadsheet (internal; resumable, jeda >=2 detik)
python scripts/collect_gmaps_details.py --limit 5             # uji kecil
python scripts/collect_gmaps_details.py                       # lanjutkan semua detail yang belum diambil
python scripts/update_gmaps_workbook.py                       # buat survei_diisi_detail.xlsx tanpa menimpa file sumber

# 7. Impor hasil Google Sheets (ekspor .xlsx) ke salinan workbook lokal
python scripts/import_survei_google_sheets.py --export "C:/Users/HP/Downloads/survei_hp.xlsx"
```

Untuk memasang paket fitur workbook dan collector: `pip install -r requirements.txt`.
Playwright membutuhkan browser yang didukung; ikuti petunjuk instalasi resmi bila diperlukan.

## Survei dari HP

Panduan setup Google Sheets dan Apps Script ada di
[`docs/vibecoding/07-google-sheets-workflow.md`](docs/vibecoding/07-google-sheets-workflow.md).
Apps Script membuat `survei_id` dan mencatat progres di Google Sheets. Untuk membawa
hasil survei ke lokal, unduh Sheets sebagai `.xlsx`, lalu jalankan importer di atas.
Importer menjaga satu master lokal dan satu backup bergilir, mencocokkan berdasarkan `poi_id`
dan `survei_id`, serta tidak mengimpor kolom `gmaps_*`. Jangan unggah snapshot Google Maps ke Sheets tanpa
keputusan eksplisit; workbook terisi dan data mentah tidak masuk repo ini.

## Struktur repo

```
DataFnB/
├─ config/
│  ├─ area.toml            # ruang lingkup wilayah (kecamatan, kelurahan fokus, bbox)
│  ├─ kategori.toml        # kategori kanonik FnB (termasuk angkringan) + sinyal klasifikasi
│  └─ queries.toml         # kata kunci pencarian Google Maps
├─ docs/
│  ├─ 01-rencana-riset.md        # pengguna, pertanyaan riset, metrik, output, non-goals
│  ├─ 02-rencana-1-bulan.md      # rencana kerja 4 minggu (hari per hari)
│  ├─ 03-sumber-data.md          # sumber data, kebijakan 3 lapis, jalur belajar scraping
│  ├─ 04-skema-data.md           # skema tabel & kamus data
│  ├─ 05-taksonomi-speciality.md # vocab speciality, anchor harga kopi, template survei
│  └─ vibecoding/              # brief, arsitektur, kontrak data, UI, dan alur Google Sheets
├─ src/datafnb/
│  ├─ config.py            # loader config & path
│  ├─ normalize.py         # normalisasi nama, ID POI/ulasan
│  ├─ classify.py          # klasifikasi POI -> kategori kanonik
│  ├─ metrics.py           # metrik (median, review velocity, segmen harga)
│  └─ collect/
│     ├─ osm.py            # collector OpenStreetMap / Overpass (publik)
│     ├─ gmaps.py          # scraper Google Maps via Playwright (internal)
│     └─ gmaps_details.py  # detail profil usaha dengan whitelist field
├─ scripts/
│  ├─ check_setup.py       # smoke test lingkungan
│  ├─ collect_osm.py       # CLI collector OSM
│  ├─ collect_gmaps.py     # CLI scraper Google Maps (Playwright)
│  ├─ collect_gmaps_details.py # ambil detail halaman usaha secara resumable
│  ├─ update_gmaps_workbook.py # gabungkan data internal ke workbook lokal
│  ├─ import_survei_google_sheets.py # impor hasil Sheets tanpa menyentuh kolom gmaps_*
│  └─ google_sheets/Code.gs  # Apps Script untuk ID kunjungan dan progres
├─ tests/                  # unit test (stdlib unittest)
├─ data/
│  ├─ raw/                 # respons mentah (tidak di-commit)
│  ├─ staging/             # hasil normalisasi awal (tidak di-commit)
│  ├─ processed/           # tabel siap analisis (tidak di-commit)
│  └─ reference/           # data referensi kecil: template survei, golden set (di-commit)
├─ notebooks/              # eksplorasi (kosong)
└─ output/                 # peta & ringkasan hasil (tidak di-commit)
```

## Tiga lapis data

| Lapis | Isi | Dibagikan? |
|---|---|---|
| 0 — Mentah | dump HTML/JSON scraping, foto mentah, `.env`, API key | tidak pernah |
| 1 — Internal | data gabungan + field Google/scraping (rating, jumlah ulasan, jam buka), teks ulasan, harga dari platform | tidak keluar |
| 2 — Publik | OSM (atribusi © OpenStreetMap contributors, ODbL), survei sendiri, menu publik, speciality tag berbukti, agregat dari data publik | ya — ini yang dipublikasikan |

## Dokumen

- [`docs/01-rencana-riset.md`](docs/01-rencana-riset.md) — pengguna, pertanyaan riset, metrik, output
- [`docs/02-rencana-1-bulan.md`](docs/02-rencana-1-bulan.md) — rencana kerja 4 minggu
- [`docs/03-sumber-data.md`](docs/03-sumber-data.md) — sumber data, 3 lapis, belajar scraping
- [`docs/04-skema-data.md`](docs/04-skema-data.md) — tabel & kolom
- [`docs/05-taksonomi-speciality.md`](docs/05-taksonomi-speciality.md) — tag speciality, harga acuan kopi, survei
- [`AGENTS.md`](AGENTS.md) — instruksi untuk coding agent
- [`DESIGN.md`](DESIGN.md) — arahan visual/accessibility UI
- [`docs/vibecoding/README.md`](docs/vibecoding/README.md) — paket brief, arsitektur, kontrak data, UI, roadmap, dan prompt vibe coding
- [`docs/vibecoding/07-google-sheets-workflow.md`](docs/vibecoding/07-google-sheets-workflow.md) — input survei lewat HP dan impor kembali ke lokal

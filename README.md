# Simulasi Fermentasi Bahan Organik

Simulasi berbasis OOP (Python) untuk proses fermentasi dua bahan organik di dalam mesin inkubator:

- **Singkong → Tape**: fermentasi anaerob, butuh wadah kedap udara.
- **Kedelai → Tempe**: fermentasi aerob, butuh udara.

Setiap jam simulasi, bahan mengalami reaksi biologis yang mengubah pH, tekstur, dan statusnya.

## Fitur

- Simulasi per jam dengan status `MENTAH`, `FERMENTASI`, `MATANG`, dan `BUSUK`.
- Laporan berkala ke layar dengan interval yang bisa diatur.
- Ekspor hasil ke CSV, JSON, dan TXT di folder `hasil/`.
- Validasi input dan exception kustom.
- Unit test untuk kelas bahan, mesin, dan ekspor.

## Struktur Proyek

```
.
├── config.py                  # Konstanta simulasi (laju, batas pH, batas tekstur)
├── exceptions.py              # Exception kustom (FermentasiError, InputTidakValidError, EksporGagalError)
├── exporter.py                # Ekspor hasil ke CSV, JSON, dan TXT
├── main.py                    # Titik masuk program (dua skenario demo)
├── validasi.py                # Pengecekan input bersama
├── models/
│   ├── __init__.py
│   ├── bahan_organik.py       # Kelas abstrak BahanOrganik
│   ├── singkong.py            # Turunan: fermentasi tape
│   ├── kedelai.py             # Turunan: fermentasi tempe
│   └── mesin_inkubator.py     # Mesin yang menjalankan simulasi
├── tests/
│   ├── test_bahan_organik.py
│   ├── test_mesin_inkubator.py
│   └── test_exporter.py
└── requirements.txt           # Kosong, tidak ada dependensi eksternal
```

## Kebutuhan

Python 3.10 atau lebih baru. Tidak memerlukan library tambahan.

## Cara Menjalankan

Semua perintah dijalankan dari **folder root proyek** (folder yang berisi `main.py`).

### Menjalankan simulasi

```bash
python main.py
```

Program menjalankan dua skenario demo:

| Skenario | Bahan   | Berat | Suhu | Kedap udara | Durasi | Cetak tiap |
| -------- | ------- | ----- | ---- | ----------- | ------ | ---------- |
| tape     | Singkong | 2,5 kg | 31,0 | Ya          | 50 jam | 5 jam      |
| tempe    | Kedelai  | 1,0 kg | 30,0 | Tidak       | 100 jam | 10 jam     |

Contoh output awal untuk tape:

```
--- Memulai Inkubasi Singkong selama 50 Jam ---
Jam 05 | Status: FERMENTASI | pH: 6.75 | Tekstur: 95.0
Jam 10 | Status: FERMENTASI | pH: 6.50 | Tekstur: 90.0
...
```

Hasil ekspor tersimpan di folder `hasil/` dengan nama `tape.*` dan `tempe.*`.

### Menjalankan unit test

```bash
python -m unittest discover -s tests -v
```

Total ada 18 tes. Saat ini 17 lulus dan 1 gagal (`test_matang_setelah_48_jam`), lihat bagian [Known issues](#known-issues).

## Desain Class

| Class                       | Peran                | Atribut penting                                                                     | Method penting                                                                         |
| --------------------------- | -------------------- | ----------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------- |
| `BahanOrganik` _(abstract)_ | Induk semua bahan    | `_berat_awal`, `_waktu_jam`, `_status`, `_ph`, `_tekstur`                           | `tambah_jam_simulasi()`, `reaksi_biologis()` _(abstract)_, `get_ph()`, `get_tekstur()` |
| `Singkong`                  | Fermentasi tape      | `__glukosa`, `__kadar_etanol`                                                       | `reaksi_biologis()`, `get_kadar_etanol()`                                              |
| `Kedelai`                   | Fermentasi tempe     | `__kadar_miselium`, `__suhu_internal`                                               | `reaksi_biologis()`, `get_kadar_miselium()`, `get_suhu_internal()`                     |
| `MesinInkubator`            | Menjalankan simulasi | `suhu_lingkungan`, `kedap_udara`, `__bahan`, `__log`, `__riwayat`                   | `jalankan_simulasi()`, `cetak_laporan()`, `status_akhir()`, properti `log`, `riwayat`, `bahan` |
| `Config` _(utility)_        | Konstanta            | `LAJU_GLUKOSA`, `LAJU_PH`, `PH_MINIMUM_AMAN`, `TEKSTUR_MINIMUM`, `TEKSTUR_MAKSIMUM` | –                                                                                      |

Relasi:

- `Singkong` dan `Kedelai` **mewarisi** `BahanOrganik`.
- `MesinInkubator` **menampung** satu `BahanOrganik` (komposisi).
- `BahanOrganik` dan turunannya **memakai konstanta** dari `Config`.

## Aturan Simulasi

### Perubahan status

```
MENTAH ──► FERMENTASI ──► MATANG
   │            │            │
   └────────────┴────────────┴──► BUSUK  (reaksi berhenti)
```

| Aturan                   | Singkong (tape)                                      | Kedelai (tempe)                     |
| ------------------------ | ---------------------------------------------------- | ----------------------------------- |
| Kondisi udara yang benar | Kedap udara (`True`)                                 | Tidak kedap (`False`)               |
| Setiap jam               | Glukosa −0,5 → etanol +0,5, pH −0,05, tekstur −1     | Miselium +0,5, pH +0,05, tekstur −1 |
| Glukosa awal             | Berat × 100                                          | –                                   |
| Syarat MATANG            | Glukosa habis                                        | Miselium ≥ berat × 20               |
| Syarat BUSUK             | Udara salah, atau pH < 3,5                           | Udara salah                         |

### Batasan parameter

- `suhu_lingkungan` harus berada di rentang 0–60.
- `berat_awal` harus angka lebih dari 0.
- `jam` dan `interval_cetak` harus bilangan bulat lebih dari 0.
- `kedap_udara` harus `True` atau `False`.

## Konfigurasi

Nilai di `config.py` dapat diubah untuk eksperimen:

| Konstanta          | Nilai | Fungsi                                     |
| ------------------ | ----- | ------------------------------------------ |
| `LAJU_GLUKOSA`     | 0,5   | Glukosa terpakai / miselium tumbuh per jam |
| `LAJU_PH`          | 0,05  | Perubahan pH per jam                       |
| `PH_MINIMUM_AMAN`  | 3,5   | Di bawah nilai ini, tape menjadi BUSUK     |
| `TEKSTUR_MINIMUM`  | 10,0  | Batas bawah tekstur                        |
| `TEKSTUR_MAKSIMUM` | 100,0 | Tekstur awal bahan                         |

## Konsep OOP yang Diterapkan

| Konsep           | Penerapan                                                                             |
| ---------------- | ------------------------------------------------------------------------------------- |
| **Abstraksi**    | `BahanOrganik` adalah kelas abstrak dengan method abstrak `reaksi_biologis()`         |
| **Pewarisan**    | `Singkong` dan `Kedelai` mewarisi `BahanOrganik`                                      |
| **Polimorfisme** | Mesin memanggil `tambah_jam_simulasi()` yang sama; reaksinya berbeda per bahan        |
| **Enkapsulasi**  | Atribut private (`__glukosa`, `__kadar_etanol`, `__bahan`, dll.) diakses lewat getter |
| **Komposisi**    | `MesinInkubator` menyimpan objek `BahanOrganik`                                       |

## Known issues

1. **Tes `test_matang_setelah_48_jam` gagal.** Tes ini mengharapkan tape 2,5 kg MATANG pada jam 48, padahal dengan glukosa = berat × 100 dibutuhkan 500 jam.
2. **Tape hampir selalu BUSUK.** pH turun ke batas 3,5 pada jam ke-71, sehingga tape hanya bisa MATANG untuk berat di bawah kira-kira 0,35 kg.
3. **pH tempe tidak punya batas atas.** Pada simulasi panjang, pH bisa melewati 12.

## Rencana Pengembangan

Bagian ini belum ada di kode.

- **Singkong.get_glukosa()**: getter untuk glukosa tersisa.
- **CuacaAPI**: mengambil suhu lingkungan dari layanan cuaca untuk kota tertentu, sebagai pengganti input suhu manual. Gagal ambil data harus kembali ke input manual.
- **Mode langkah per jam** di `MesinInkubator`, sebagai prasyarat GUI (saat ini hanya ada `jalankan_simulasi()` yang sekaligus).
- **AplikasiSimulasi (GUI)**: tab, sidebar, dan kartu mesin, dengan kontrol mulai, jeda, dan ulang. Direncanakan memakai Tkinter.
- **DeteksiTempe**: menghitung area miselium dari foto dan menentukan status tempe. Direncanakan memakai OpenCV dan membutuhkan dataset foto.

## Lisensi

Belum ditentukan.

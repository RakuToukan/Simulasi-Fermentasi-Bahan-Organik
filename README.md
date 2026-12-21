# Simulasi Fermentasi Bahan Organik

## Eksperimen Usaha & HPP

Jalankan `python gui.py` lalu pilih **Usaha & HPP**. Masukkan biaya satu batch
dalam rupiah bulat tanpa titik, jumlah produk layak jual dan harga per pcs.
HPP dihitung dari total biaya dibagi jumlah produk. Tampilan membulatkan
ke rupiah terdekat. Omzet dan laba mengasumsikan semua produk terjual.
Setiap klik **Simpan batch** membuat catatan baru di `usaha.sqlite3` di folder
aplikasi. Data simulasi tidak otomatis menjadi catatan usaha.

### Menyambungkan n8n (opsional)

1. Buat Google Spreadsheet khusus eksperimen dengan tab bernama `Batch`.
   Tempel baris berikut di A1 sebagai judul kolom (pemisah tab).

   ```text
   id	waktu	produk	bahan	tambahan	utilitas	kemasan	tenaga	jumlah	harga	biaya	hpp	omzet	laba
   ```

2. Impor [workflow Ragee](workflows/ragee.json) ke n8n. Pada node **Catat**
   dan **Baca**, pilih kredensial Google Sheets dan ganti `GANTI_ID_SHEET`
   dengan ID spreadsheet. Pastikan **Catat** menggunakan Append or Update
   dengan kolom pencocokan `id`. Pertahankan waktu sebagai teks ISO 8601.
3. Pada **Info batch** dan **Laporan**, pilih kredensial bot Telegram
   dan ganti `GANTI_CHAT_ID` dengan ID chat uji yang sudah memulai bot.
4. Pada **Batch**, buat kredensial Header Auth dengan nama `X-Ragee-Token`
   dan nilai rahasia acak. Simpan dan aktifkan/publikasikan workflow.
5. Tutup Ragee. Dari PowerShell di folder proyek, jalankan perintah berikut
   menggunakan Production URL dari node **Batch**. Gunakan HTTPS untuk
   server jarak jauh. URL HTTP hanya berlaku di localhost.

   ```powershell
   $env:RAGEE_WEBHOOK = 'http://localhost:5678/webhook/ragee-batch'
   $env:RAGEE_TOKEN = [System.Net.NetworkCredential]::new('', (Read-Host 'Token n8n' -AsSecureString)).Password
   python gui.py
   ```

**Semua batch lokal yang masih antre akan dikirim saat integrasi diaktifkan**,
termasuk data uji lama. Sinkronisasi berjalan saat aplikasi dibuka, saat
menyimpan, setiap dua menit selama aplikasi aktif atau lewat **Sinkronkan**.
Untuk kembali ke mode lokal, buka terminal baru tanpa kedua variabel tersebut.

Coba simpan satu batch. Periksa baris Sheets, status Terkirim dan pesan Telegram.
Status Terkirim menandakan n8n mengonfirmasi ID setelah langkah Sheets.
Jika Telegram gagal, periksa Executions di n8n. Pengiriman ulang dengan ID
sama memperbarui baris, tetapi pesan Telegram bisa berulang.

Rekap pukul 20.00 WIB mencakup batch sejak pukul 20.00 kemarin hingga
sebelum pukul 20.00 hari ini menurut waktu pencatatan. Batch yang terlambat
disinkronkan tidak mengubah pesan yang sudah terkirim. n8n harus aktif
saat jadwal berjalan. Jika tab kosong, node Baca bisa tidak menghasilkan pesan.

Simulasi berbasis OOP (Python) untuk proses fermentasi dua bahan organik di dalam mesin inkubator:

- **Singkong → Tape** (fermentasi anaerob, butuh wadah kedap udara)
- **Kedelai → Tempe** (fermentasi aerob, butuh udara)

Setiap jam simulasi, bahan mengalami reaksi biologis yang mengubah pH dan statusnya. Parameter simulasi mengacu pada paper (lihat komentar di `config.py`).

---

## Struktur Proyek

```
.
├── config.py                  # Konstanta simulasi (laju, batas suhu, waktu matang/busuk)
├── main.py                    # Skenario demo tape & tempe, lalu ekspor hasil
├── gui.py                     # Antarmuka grafis (Tkinter)
├── komponen_ui.py             # Komponen UI kustom (kartu, tombol bulat)
├── ilustrasi.py               # Gambar ilustrasi bahan pada GUI
├── cuaca.py                   # Ambil suhu dari nama kota atau lokasi IP
├── exporter.py                # Ekspor hasil ke CSV, JSON, dan TXT
├── validasi.py                # Validasi tipe dan nilai input
├── exceptions.py              # Exception khusus proyek
├── models/
│   ├── bahan_organik.py       # Class abstract BahanOrganik
│   ├── singkong.py            # Turunan: fermentasi tape
│   ├── kedelai.py             # Turunan: fermentasi tempe
│   └── mesin_inkubator.py     # Mesin yang menjalankan simulasi
├── tests/
│   ├── test_bahan_organik.py
│   └── test_mesin_inkubator.py
└── hasil/                     # Output ekspor (dibuat oleh main.py)
```

---

## Cara Menjalankan

Kebutuhan: **Python 3.10+**. Simulasi inti dan test tidak memerlukan library tambahan. GUI memakai Tkinter, dan fitur cuaca memerlukan koneksi internet.

Semua perintah dijalankan dari **folder root proyek**.

### Simulasi lewat terminal

```bash
python main.py
```

Program menjalankan dua skenario (tape dan tempe), mencetak laporan per interval, lalu menyimpan hasilnya ke folder `hasil/`.

### Antarmuka grafis

```bash
python gui.py
```

### Unit test

```bash
python -m unittest discover -s tests -v
```

---

## Konfigurasi (`config.py`)

### Tape (singkong)

| Konstanta | Nilai | Fungsi |
|---|---|---|
| `GLUKOSA_AWAL_PER_KG` | 178.0 | Glukosa awal per kg singkong |
| `LAJU_GLUKOSA_PER_KG_JAM` | 1.63 | Glukosa yang dikonsumsi per kg per jam |
| `YIELD_ETANOL` | 0.27 | Rasio glukosa terpakai yang menjadi etanol |
| `PH_AWAL` | 5.0 | pH awal |
| `LAJU_PH_PER_JAM` | 0.02 | Penurunan pH per jam |
| `BUSUK_SETELAH_JAM` | 120 | Jam ketika tape pasti menjadi busuk |
| `SUHU_MIN` / `SUHU_MAKS` | 20.0 / 45.4 | Rentang suhu fermentasi |

### Tempe (kedelai)

| Konstanta | Nilai | Fungsi |
|---|---|---|
| `MATANG_JAM` | 32 | Jam ketika tempe menjadi matang |
| `BUSUK_SETELAH_JAM` | 100 | Jam ketika tempe pasti menjadi busuk |
| `PH_AWAL` | 6.3 | pH awal |
| `LAJU_PH_PER_JAM` | 0.01 | Kenaikan pH per jam |
| `SUHU_MIN` / `SUHU_MAKS` | 12.0 / 42.0 | Rentang suhu fermentasi |

### Batas input mesin

| Konstanta | Nilai | Fungsi |
|---|---|---|
| `SUHU_INKUBATOR_MIN` | 0.0 | Batas bawah suhu lingkungan yang diterima mesin |
| `SUHU_INKUBATOR_MAKS` | 100.0 | Batas atas suhu lingkungan yang diterima mesin |

---

## Aturan Perubahan Status

Status yang valid: `MENTAH`, `FERMENTASI`, `MATANG`, `BUSUK`. Status awal selalu `MENTAH` dan hanya terlihat sebelum simulasi berjalan.

### Singkong (tape)

Setiap jam, aturan dicek berurutan:

1. Jika **tidak kedap udara** → `BUSUK` seketika.
2. Jika suhu **di atas `SUHU_MAKS`** → `BUSUK` seketika.
3. Jika suhu **di bawah `SUHU_MIN`** → tidak ada reaksi, status tidak berubah.
4. Glukosa dikonsumsi, etanol bertambah, pH turun.
5. Jika jam ≥ `BUSUK_SETELAH_JAM` → `BUSUK`.
6. Jika glukosa habis → `MATANG`.
7. Selain itu → `FERMENTASI`.

Dengan config saat ini, glukosa habis di jam 110 dan tape menjadi busuk di jam 120, sehingga jendela `MATANG` hanya 10 jam.

### Tempe (kedelai)

Setiap jam, aturan dicek berurutan:

1. Jika **kedap udara** → `BUSUK` seketika.
2. Jika suhu **di atas `SUHU_MAKS`** → `BUSUK` seketika.
3. Jika suhu **di bawah `SUHU_MIN`** → tidak ada reaksi, status tidak berubah.
4. pH naik.
5. Jika jam ≥ `BUSUK_SETELAH_JAM` → `BUSUK`.
6. Jika jam ≥ `MATANG_JAM` → `MATANG`.
7. Selain itu → `FERMENTASI`.

Ringkasan urutan pada kondisi normal:

| | Singkong (tape) | Kedelai (tempe) |
|---|---|---|
| Kondisi benar | Kedap udara | Tidak kedap udara |
| Jam 0 | MENTAH | MENTAH |
| Fermentasi | jam 1–109 | jam 1–31 |
| Matang | jam 110–119 | jam 32–99 |
| Busuk | jam 120 ke atas | jam 100 ke atas |

Waktu matang dan busuk tidak bergantung pada berat bahan, karena konstanta dihitung per kg.

---

## Desain Class

| Class | Peran | Method penting |
|---|---|---|
| `BahanOrganik` *(abstract)* | Induk semua bahan, menyimpan berat, jam, status, dan pH | `tambah_jam_simulasi()`, `reaksi_biologis()` *(abstract)*, `get_ph()`, `status` |
| `Singkong` | Fermentasi tape | `reaksi_biologis()`, `get_kadar_etanol()` |
| `Kedelai` | Fermentasi tempe | `reaksi_biologis()` |
| `MesinInkubator` | Menjalankan simulasi dan menyimpan log serta riwayat | `jalankan_simulasi()`, `cetak_laporan()`, `status_akhir()`, `log`, `riwayat` |

Relasi:

- `Singkong` dan `Kedelai` **mewarisi** `BahanOrganik`.
- `MesinInkubator` **menampung** satu objek `BahanOrganik` (komposisi).
- Konstanta diambil dari `config.py`, sehingga mengubah config langsung mengubah perilaku simulasi.

---

## Validasi Input

| Input | Aturan | Sumber |
|---|---|---|
| `berat_awal` | Angka, lebih dari 0 | `BahanOrganik` |
| `suhu_lingkungan` | Angka, 0–100 °C | `MesinInkubator` |
| `kedap_udara` | `True` atau `False` | `MesinInkubator` |
| `jam`, `interval_cetak` | Bilangan bulat, lebih dari 0 | `validasi.py` |

Input yang tidak valid memunculkan `InputTidakValidError`, yang juga merupakan turunan `ValueError`.

---

## Ekspor Hasil

`exporter.py` menyimpan riwayat simulasi ke tiga format sekaligus:

- `.csv` untuk dibuka di spreadsheet
- `.json` untuk diolah program lain
- `.txt` untuk dibaca manusia

Jika salah satu format gagal disimpan, program melempar `EksporGagalError` yang menyertakan daftar file yang sudah berhasil tersimpan.

---

## Konsep OOP yang Diterapkan

| Konsep | Penerapan |
|---|---|
| **Abstraksi** | `BahanOrganik` memiliki method abstract `reaksi_biologis()` |
| **Pewarisan** | `Singkong` dan `Kedelai` mewarisi `BahanOrganik` |
| **Polimorfisme** | `MesinInkubator` memanggil `tambah_jam_simulasi()` yang sama untuk semua bahan, tetapi reaksinya berbeda |
| **Enkapsulasi** | Atribut privat (`__bahan`, `__log`, `__riwayat`) dan property yang mengembalikan salinan |
| **Komposisi** | `MesinInkubator` menyimpan objek `BahanOrganik` |

---

## Contoh Penggunaan

```python
from models.mesin_inkubator import MesinInkubator
from models.singkong import Singkong

mesin = MesinInkubator(suhu_lingkungan=31.0, kedap_udara=True, bahan=Singkong(berat_awal=1.0))
mesin.jalankan_simulasi(jam=115, interval_cetak=12)
print(mesin.status_akhir())  # MATANG
```

---

## Catatan Pengujian

Test yang ada saat ini memeriksa:

- Inisialisasi dan validasi input pada `BahanOrganik`
- Status awal `MENTAH`
- Tape tanpa kedap udara menjadi `BUSUK`
- Tempe tanpa kedap udara tetap `FERMENTASI`

Test untuk status `MATANG` pada tape dan tempe belum ada. Test tape memakai jam 115 agar berada di antara jam glukosa habis (110) dan jam busuk (120). Jika config diubah, sesuaikan jam tersebut.

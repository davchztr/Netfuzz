# NetFuzz

Sistem Cerdas Berbasis Logika Fuzzy untuk Penentuan Prioritas Alokasi Bandwidth Jaringan Lokal.

NetFuzz menghitung skor prioritas (0–100) tiap klien dari **latency**, **packet loss**, dan **utilisasi bandwidth** dengan model Mamdani dan Sugeno orde nol. Skor itu lalu dipakai untuk membagi bandwidth dalam simulasi. Logika fuzzy ditulis dari nol, tanpa library fuzzy.

## Menjalankan

Program utama dan tes hanya butuh Python 3.9 ke atas.

Masuk dulu ke folder yang berisi `main.py`, lalu:

```bash
python3 main.py               # semua pengujian, tabel disimpan ke hasil/
python3 main.py 120 4 82      # satu kasus beserta langkah hitungnya
python3 input_data.py         # ketik data sendiri satu per satu
python3 test_netfuzz.py       # tes validasi
```

Urutan tiga angka pada satu kasus: latency (ms), packet loss (%), utilisasi (%).

Di Windows, ganti `python3` dengan `python`. Di VS Code, buka `main.py` lalu klik tombol Run (segitiga di kanan atas).

Grafik dan pembanding library butuh paket tambahan:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python grafik.py             # gambar disimpan ke hasil/
.venv/bin/python banding_library.py    # dibandingkan dengan scikit-fuzzy
```

Di Windows, ganti `.venv/bin/python` dengan `.venv\Scripts\python`.

Untuk membandingkan hitungan manual dengan program, isi `data/studi_kasus.csv`, lalu:

```bash
python3 verifikasi.py         # hasilnya disimpan ke hasil/verifikasi.csv
```

### Seed

Semua proses acak memakai seed tetap: 0 sampai 199 untuk 200 simulasi tiap skenario, dan 0 untuk input acak. Hasilnya sama setiap dijalankan, kecuali waktu komputasi.

## Isi

| File | Isi |
|---|---|
| `fuzzifikasi.py` | Fungsi keanggotaan input |
| `inferensi.py` | 27 aturan, AND = min, agregasi = max |
| `defuzzifikasi.py` | Centroid (Mamdani) dan weighted average (Sugeno) |
| `sistem.py` | Merangkai ketiga tahap, plus aturan tegas sebagai pembanding |
| `alokasi.py` | Mengubah skor menjadi jatah bandwidth |
| `simulasi.py` | Trafik sintetis dan tiga skenario beban |
| `evaluasi.py` | Semua metrik |
| `verifikasi.py` | Membandingkan hitungan manual dengan program |
| `banding_library.py` | Membandingkan skor Mamdani dengan scikit-fuzzy |
| `grafik.py` | Gambar untuk laporan |
| `data/kasus_uji.csv` | 12 kasus uji, kolom `label_penilai` diisi penilai manusia |
| `data/studi_kasus.csv` | Hitungan manual kelompok |
| `test_netfuzz.py` | Tes, termasuk contoh beasiswa (slide kuliah) dan Sprinkler (Modul IV) |

## Kecocokan dengan materi kuliah

Mesin fuzzy yang sama dijalankan pada dua contoh yang jawabannya sudah ada di materi:

| Contoh | Mamdani di materi | Sugeno di materi | Program |
|---|---|---|---|
| Beasiswa, slide Sistem Fuzzy | 52,39 | 63,33 | cocok |
| Sprinkler, Modul IV i-Smile 2026 | 53,4 | 55,38 | cocok |

## Contoh langkah hitung

Contoh ini dihitung dengan bantuan AI, jadi hanya untuk ilustrasi. Kunci jawaban pengujian adalah hitungan kelompok di `data/studi_kasus.csv`.

Latency 120 ms, packet loss 4%, utilisasi 82%.

1. **Fuzzifikasi**
   - Latency: Sedang = (150−120)/50 = 0,6; Tinggi = (120−100)/50 = 0,4
   - Packet loss: Sedang = (5−4)/2 = 0,5; Besar = (4−3)/2 = 0,5
   - Utilisasi: Normal = (85−82)/15 = 0,2; Padat = (82−70)/15 = 0,8
2. **Inferensi:** 8 aturan aktif. Setelah min dan max: Menengah = 0,2; Tinggi = 0,5.
3. **Mamdani**, titik 10, 20, ..., 100:
   - Titik 30, 40, 50 bernilai 0,2; titik 60 bernilai 0,4; titik 70 sampai 100 bernilai 0,5
   - (120×0,2 + 60×0,4 + 340×0,5) / (3×0,2 + 0,4 + 4×0,5) = 218/3 = **72,67**
   - Program memakai 101 titik secara default, hasilnya 71,18
4. **Sugeno:** (0,2×50 + 0,5×80) / (0,2 + 0,5) = **71,43**

## Batasan

- Simulasi, tidak mengatur router sungguhan.
- Trafik sintetis: latency, packet loss, dan utilisasi diturunkan dari beban dengan rumus sederhana di `simulasi.py`.
- Input fuzzy tidak memuat jenis layanan. Prioritas layanan kritikal berasal dari pengali 2× di `alokasi.py`.
- Pada skenario Padat, skor fuzzy tidak lebih baik daripada bobot layanan saja (96,6% dibanding 98,3% layanan kritikal terpenuhi). Klien yang rakus bandwidth, seperti Download, mendapat skor tinggi karena jatahnya selalu penuh.
- Sebagian batas fungsi keanggotaan dan kebutuhan layanan masih asumsi rancangan.

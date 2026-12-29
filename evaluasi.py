"""Metrik evaluasi: perbandingan metode, Mamdani vs Sugeno, dan sensitivitas."""

import csv
import random
from statistics import mean
from timeit import timeit

from alokasi import PENGALI_KRITIKAL, alokasikan
from defuzzifikasi import centroid, kategori
from fuzzifikasi import HIMPUNAN, SEMESTA
from simulasi import PROFIL, buat_skenario
from sistem import fuzzy_output, skor_mamdani, skor_sugeno, skor_tegas

INPUT = ("latency", "packet_loss", "utilisasi")


def _nilai_input(klien):
    return [klien[nama] for nama in INPUT]


def _pengali(klien):
    return PENGALI_KRITIKAL if klien["kritikal"] else 1


# Bobot alokasi per metode. "Bobot layanan" memakai pengali kritikal tanpa skor
# apa pun, jadi selisihnya dengan tiga metode terakhir adalah pengaruh skor.
METODE = {
    "Bagi rata": lambda k: 1,
    "Bobot layanan": _pengali,
    "Aturan tegas": lambda k: _pengali(k) * skor_tegas(*_nilai_input(k)),
    "Mamdani": lambda k: _pengali(k) * skor_mamdani(*_nilai_input(k)),
    "Sugeno": lambda k: _pengali(k) * skor_sugeno(*_nilai_input(k)),
}


def jain(x):
    """Jain's Fairness Index, 1 berarti semua klien terpenuhi secara merata."""
    return sum(x) ** 2 / (len(x) * sum(v * v for v in x))


def bandingkan_metode(skenario, ulangan=200):
    """Rata-rata metrik tiap metode dari `ulangan` simulasi dengan seed 0, 1, 2, ..."""
    catatan = {metode: [] for metode in METODE}
    for seed in range(ulangan):
        klien, kapasitas = buat_skenario(skenario, seed)
        kebutuhan = [k["kebutuhan"] for k in klien]
        for metode, bobot in METODE.items():
            jatah = alokasikan(kebutuhan, [bobot(k) for k in klien], kapasitas)
            rasio = [j / b for j, b in zip(jatah, kebutuhan)]
            catatan[metode].append({
                "kritikal": [r for r, k in zip(rasio, klien) if k["kritikal"]],
                "kepuasan": mean(rasio),
                "jain": jain(rasio),
                "utilisasi_link": 100 * sum(jatah) / kapasitas,
            })
    tabel = []
    for metode, baris in catatan.items():
        kritikal = [r for b in baris for r in b["kritikal"]]
        tabel.append({
            "metode": metode,
            "kritikal_terpenuhi_%": 100 * mean(r > 0.999 for r in kritikal),
            "kepuasan_kritikal": mean(kritikal),
            "kepuasan_semua": mean(b["kepuasan"] for b in baris),
            "jain": mean(b["jain"] for b in baris),
            "utilisasi_link_%": mean(b["utilisasi_link"] for b in baris),
        })
    return tabel


def skor_per_layanan(skenario="Padat", ulangan=200):
    """Rata-rata skor Mamdani tiap jenis layanan, sebelum pengali kritikal."""
    skor = {layanan: [] for layanan in PROFIL}
    for seed in range(ulangan):
        for k in buat_skenario(skenario, seed)[0]:
            skor[k["layanan"]].append(skor_mamdani(*_nilai_input(k)))
    return [{"layanan": layanan, "kritikal": "ya" if PROFIL[layanan][2] else "tidak",
             "rata_rata_skor": mean(nilai)} for layanan, nilai in skor.items()]


def _peringkat(nilai):
    """Peringkat rata-rata, sehingga nilai kembar mendapat peringkat yang sama."""
    urut = sorted(nilai)
    return [urut.index(v) + (urut.count(v) + 1) / 2 for v in nilai]


def spearman(a, b):
    ra, rb = _peringkat(a), _peringkat(b)
    ma, mb = mean(ra), mean(rb)
    kov = sum((x - ma) * (y - mb) for x, y in zip(ra, rb))
    return kov / (sum((x - ma) ** 2 for x in ra) * sum((y - mb) ** 2 for y in rb)) ** 0.5


def input_acak(jumlah=500, seed=0):
    acak = random.Random(seed)
    return [[acak.uniform(*SEMESTA[nama]) for nama in INPUT] for _ in range(jumlah)]


def mamdani_vs_sugeno():
    data = input_acak()
    m = [round(skor_mamdani(*d), 6) for d in data]
    s = [round(skor_sugeno(*d), 6) for d in data]

    def mikrodetik(fungsi):
        return 1e6 * timeit(lambda: [fungsi(*d) for d in data], number=3) / (3 * len(data))

    return {
        "Spearman (kesamaan peringkat)": spearman(m, s),
        "Rata-rata selisih skor": mean(abs(x - y) for x, y in zip(m, s)),
        "Kategori sama (%)": 100 * mean(kategori(x) == kategori(y) for x, y in zip(m, s)),
        "Waktu Mamdani (mikrodetik)": mikrodetik(skor_mamdani),
        "Waktu Sugeno (mikrodetik)": mikrodetik(skor_sugeno),
    }


def pengaruh_titik_sampel(contoh=(120, 4, 82)):
    """Skor Mamdani dengan jumlah titik sampel berbeda, semuanya berjarak sama.

    Baris pertama memakai titik 10, 20, ..., 100 seperti di materi kuliah. Baris
    lainnya mulai dari 0. Acuan selisihnya adalah 1001 titik.
    """
    daftar = [("10, 20, ..., 100", range(10, 101, 10))]
    for selang in (10, 20, 50, 100, 1000):
        daftar.append((f"0 sampai 100, jarak {100 / selang:g}", [100 * i / selang for i in range(selang + 1)]))
    data = [fuzzy_output(*d) for d in input_acak(200)]
    acuan = [centroid(d, titik=daftar[-1][1]) for d in data]
    tabel = []
    for nama, titik in daftar:
        selisih = [abs(centroid(d, titik=titik) - a) for d, a in zip(data, acuan)]
        tabel.append({
            "titik": nama,
            "jumlah": len(titik),
            "skor_contoh": centroid(fuzzy_output(*contoh), titik=titik),
            "rata_rata_selisih": mean(selisih),
            "selisih_terbesar": max(selisih),
        })
    return tabel


def geser_himpunan(faktor):
    """Kalikan semua titik fungsi keanggotaan, kecuali yang berada di tepi semesta."""
    return {
        variabel: {
            label: tuple(t if t in SEMESTA[variabel] else t * faktor for t in titik)
            for label, titik in daftar.items()
        }
        for variabel, daftar in HIMPUNAN.items()
    }


def sensitivitas():
    """Perubahan skor saat batas himpunan input digeser -10% dan +10%."""
    data = input_acak()
    tabel = []
    for faktor in (0.9, 1.1):
        baru = geser_himpunan(faktor)
        for nama, fungsi in (("Mamdani", skor_mamdani), ("Sugeno", skor_sugeno)):
            selisih = [abs(fungsi(*d, baru) - fungsi(*d)) for d in data]
            tabel.append({
                "model": nama,
                "geser_%": round(100 * (faktor - 1)),
                "rata_rata_perubahan": mean(selisih),
                "perubahan_terbesar": max(selisih),
            })
    return tabel


def lompatan_di_batas():
    """Perubahan skor terbesar saat latency naik per 1 ms dari 80 ke 160 ms."""
    tabel = []
    for nama, f in (("Aturan tegas", skor_tegas), ("Mamdani", skor_mamdani), ("Sugeno", skor_sugeno)):
        skor = [f(latency, 3, 65) for latency in range(80, 161)]
        tabel.append({
            "metode": nama,
            "skor_awal": skor[0],
            "skor_akhir": skor[-1],
            "lompatan_terbesar": max(abs(b - a) for a, b in zip(skor, skor[1:])),
        })
    return tabel


def baca_kasus(path):
    with open(path, newline="", encoding="utf-8") as f:
        kasus = list(csv.DictReader(f))
    for k in kasus:
        for nama in INPUT:
            k[nama] = float(k[nama])
        k["label_penilai"] = k["label_penilai"].strip()
    return kasus


def akurasi_penilai(kasus):
    """Akurasi terhadap label penilai, atau None jika belum semua label diisi."""
    if not all(k["label_penilai"] for k in kasus):
        return None
    return {
        nama: 100 * mean(kategori(f(*_nilai_input(k))) == k["label_penilai"] for k in kasus)
        for nama, f in (("Aturan tegas", skor_tegas), ("Mamdani", skor_mamdani), ("Sugeno", skor_sugeno))
    }

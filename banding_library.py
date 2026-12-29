"""Bandingkan skor Mamdani buatan sendiri dengan library scikit-fuzzy.

Perlu library tambahan: python3 -m pip install -r requirements.txt
"""

import csv
from pathlib import Path
from statistics import mean

import numpy as np
import skfuzzy as fuzz
from skfuzzy import control as ctrl

from defuzzifikasi import HIMPUNAN_OUTPUT, centroid
from evaluasi import INPUT, baca_kasus, input_acak
from fuzzifikasi import HIMPUNAN, SEMESTA
from inferensi import ATURAN
from sistem import fuzzy_output

FOLDER = Path(__file__).parent
TITIK_RAPAT = [i / 10 for i in range(1001)]


def buat_sistem():
    """Himpunan dan 27 aturan yang sama, disusun ulang dengan scikit-fuzzy."""
    masukan = [ctrl.Antecedent(np.linspace(*SEMESTA[nama], 1001), nama) for nama in INPUT]
    skor = ctrl.Consequent(np.linspace(0, 100, 1001), "skor", defuzzify_method="centroid")
    for variabel in masukan:
        for label, titik in HIMPUNAN[variabel.label].items():
            variabel[label] = fuzz.trapmf(variabel.universe, titik)
    for label, titik in HIMPUNAN_OUTPUT.items():
        skor[label] = fuzz.trapmf(skor.universe, titik)
    aturan = [ctrl.Rule(masukan[0][a] & masukan[1][b] & masukan[2][c], skor[output])
              for (a, b, c), output in ATURAN.items()]
    return ctrl.ControlSystem(aturan)


def skor_library(sistem, nilai):
    simulasi = ctrl.ControlSystemSimulation(sistem)
    for nama, v in zip(INPUT, nilai):
        simulasi.input[nama] = v
    simulasi.compute()
    return float(simulasi.output["skor"])


def main():
    sistem = buat_sistem()
    kasus = baca_kasus(FOLDER / "data" / "kasus_uji.csv")
    data = [(k["kasus"], [k[n] for n in INPUT]) for k in kasus]
    data += [(f"acak {i}", d) for i, d in enumerate(input_acak(200), 1)]
    tabel = []
    for nama, d in data:
        hasil = fuzzy_output(*d)
        tabel.append((nama, centroid(hasil), centroid(hasil, titik=TITIK_RAPAT), skor_library(sistem, d)))
    with open(FOLDER / "hasil" / "banding_library.csv", "w", newline="", encoding="utf-8") as f:
        tulis = csv.writer(f)
        tulis.writerow(["kasus", "program_101_titik", "program_1001_titik", "scikit_fuzzy"])
        tulis.writerows([nama, *(f"{v:.4f}" for v in nilai)] for nama, *nilai in tabel)
    print(f"{len(tabel)} input dibandingkan (12 kasus uji dan 200 input acak)")
    for kolom, nama in ((1, "101 titik"), (2, "1001 titik")):
        selisih = [abs(b[kolom] - b[3]) for b in tabel]
        print(f"Program {nama}: rata-rata selisih {mean(selisih):.4f}, terbesar {max(selisih):.4f}")


if __name__ == "__main__":
    main()

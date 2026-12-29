"""Bandingkan hitungan manual kelompok dengan program: python3 verifikasi.py

Hitungan manual dibaca dari data/studi_kasus.csv. Isi file itu dulu sebelum
menjalankan program ini, supaya angka manual tidak terpengaruh hasil program.
Kolom alpha berisi aturan aktif, contoh formatnya: "R1:0.25;R2:0.75".
"""

import csv
import sys
from pathlib import Path

from defuzzifikasi import centroid, weighted_average
from fuzzifikasi import HIMPUNAN, fuzzifikasi
from inferensi import ATURAN, aturan_aktif, inferensi

FOLDER = Path(__file__).parent
TOLERANSI = 0.01  # selisih sampai 0,01 dianggap pembulatan


def baca_alpha(teks):
    pasangan = (bagian.split(":") for bagian in teks.split(";") if bagian.strip())
    return {aturan.strip(): float(nilai) for aturan, nilai in pasangan}


def bandingkan(baris):
    """Daftar (tahap, manual, program) untuk satu studi kasus."""
    derajat = [fuzzifikasi(nama, float(baris[nama])) for nama in HIMPUNAN]
    hasil = [(f"mu {nama} {label}", float(baris[f"{nama}_{label}"]), mu)
             for nama, d in zip(HIMPUNAN, derajat) for label, mu in d.items()]
    nomor = {label: f"R{i}" for i, label in enumerate(ATURAN, 1)}
    manual = baca_alpha(baris["alpha"])
    program = {nomor[label]: kekuatan for label, _, kekuatan in aturan_aktif(derajat)}
    for aturan in sorted({*manual, *program}, key=lambda r: int(r[1:])):
        hasil.append((f"alpha {aturan}", manual.get(aturan, 0.0), program.get(aturan, 0.0)))
    output = inferensi(derajat)
    for label in ("Rendah", "Menengah", "Tinggi"):
        hasil.append((f"agregasi {label}", float(baris[label]), output.get(label, 0.0)))
    hasil.append(("skor Mamdani (10 titik)", float(baris["mamdani_10_titik"]),
                  centroid(output, titik=range(10, 101, 10))))
    hasil.append(("skor Sugeno", float(baris["sugeno"]), weighted_average(output)))
    return hasil


def main(path=FOLDER / "data" / "studi_kasus.csv", tujuan=FOLDER / "hasil" / "verifikasi.csv"):
    with open(path, newline="", encoding="utf-8") as f:
        kasus = list(csv.DictReader(f))
    if not kasus:
        sys.exit("data/studi_kasus.csv masih kosong. Isi dulu dengan hitungan manual kelompok.")
    tabel = [["studi_kasus", "tahap", "manual", "program", "selisih", "status"]]
    for baris in kasus:
        for tahap, manual, program in bandingkan(baris):
            selisih = abs(manual - program)
            tabel.append([baris["studi_kasus"], tahap, f"{manual:.4f}", f"{program:.4f}", f"{selisih:.4f}",
                          "cocok" if selisih <= TOLERANSI else "BEDA"])
    for b in tabel:
        print("  ".join(sel.ljust(w) for sel, w in zip(b, (11, 26, 9, 9, 9, 6))))
    with open(tujuan, "w", newline="", encoding="utf-8") as f:
        csv.writer(f).writerows(tabel)


if __name__ == "__main__":
    main()

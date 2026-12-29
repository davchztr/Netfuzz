"""Tahap 3 - Defuzzifikasi: mengubah fuzzy output menjadi skor crisp 0-100."""

from fuzzifikasi import trapesium

# Output Mamdani: fungsi keanggotaan skor prioritas.
HIMPUNAN_OUTPUT = {
    "Rendah": (0, 0, 25, 50),
    "Menengah": (25, 50, 50, 75),
    "Tinggi": (50, 75, 100, 100),
}

# Output Sugeno orde nol: satu konstanta per label. Nilainya mendekati titik berat
# tiap himpunan Mamdani di atas (19,4 / 50 / 80,6) supaya kedua model sebanding.
SINGLETON = {"Rendah": 20, "Menengah": 50, "Tinggi": 80}

TITIK_SAMPEL = range(0, 101)


def mu_agregasi(y, fuzzy_output, himpunan=HIMPUNAN_OUTPUT):
    """Tinggi area gabungan di titik y: clipping (min) lalu agregasi (max)."""
    return max(min(derajat, trapesium(y, *himpunan[label]))
               for label, derajat in fuzzy_output.items())


def centroid(fuzzy_output, himpunan=HIMPUNAN_OUTPUT, titik=TITIK_SAMPEL):
    """Mamdani: y* = jumlah(y * mu(y)) / jumlah(mu(y))"""
    mu = [mu_agregasi(y, fuzzy_output, himpunan) for y in titik]
    return sum(y * m for y, m in zip(titik, mu)) / sum(mu)


def weighted_average(fuzzy_output, singleton=SINGLETON):
    """Sugeno: y* = jumlah(w * z) / jumlah(w)"""
    pembilang = sum(w * singleton[label] for label, w in fuzzy_output.items())
    return pembilang / sum(fuzzy_output.values())


def kategori(skor):
    """Label dengan derajat keanggotaan terbesar untuk sebuah skor."""
    return max(HIMPUNAN_OUTPUT, key=lambda label: trapesium(skor, *HIMPUNAN_OUTPUT[label]))

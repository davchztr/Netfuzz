"""Tahap 1 - Fuzzifikasi: mengubah nilai crisp menjadi derajat keanggotaan."""

# Setiap himpunan ditulis sebagai trapesium (a, b, c, d):
#   naik dari a ke b, bernilai 1 dari b ke c, turun dari c ke d.
#   Segitiga adalah trapesium dengan b == c.
#   Bahu kiri memakai a == b, bahu kanan memakai c == d.
#
# TODO kelompok: angka di bawah masih rancangan awal. Cocokkan dengan referensi
# (misalnya rekomendasi latency dan packet loss untuk VoIP/video call), lalu
# cantumkan sumbernya di laporan.
HIMPUNAN = {
    "latency": {  # ms
        "Rendah": (0, 0, 40, 80),
        "Sedang": (40, 80, 100, 150),
        "Tinggi": (100, 150, 200, 200),
    },
    "packet_loss": {  # persen
        "Kecil": (0, 0, 1, 3),
        "Sedang": (1, 3, 3, 5),
        "Besar": (3, 5, 10, 10),
    },
    "utilisasi": {  # persen jatah bandwidth klien yang sedang terpakai
        "Longgar": (0, 0, 40, 60),
        "Normal": (40, 60, 70, 85),
        "Padat": (70, 85, 100, 100),
    },
}

SEMESTA = {
    "latency": (0, 200),
    "packet_loss": (0, 10),
    "utilisasi": (0, 100),
}


def trapesium(x, a, b, c, d):
    """Derajat keanggotaan x pada trapesium (a, b, c, d)."""
    if b <= x <= c:
        return 1.0
    if a < x < b:
        return (x - a) / (b - a)
    if c < x < d:
        return (d - x) / (d - c)
    return 0.0


def fuzzifikasi(variabel, nilai, himpunan=HIMPUNAN):
    """Contoh: fuzzifikasi("latency", 120) -> {"Rendah": 0, "Sedang": 0.6, "Tinggi": 0.4}

    Nilai di luar semesta dibatasi ke tepi, misalnya latency 350 ms dihitung 200 ms.
    """
    bawah, atas = SEMESTA[variabel]
    x = min(max(nilai, bawah), atas)
    return {label: trapesium(x, *titik) for label, titik in himpunan[variabel].items()}

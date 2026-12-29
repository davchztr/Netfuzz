"""Tahap 2 - Inferensi: basis aturan IF-THEN, AND = min, agregasi = max."""

from itertools import product

# Gagasan aturan:
# - Latency dan packet loss memburuk -> klien makin membutuhkan prioritas.
# - Utilisasi Padat   -> jatah klien memang kurang, prioritas dinaikkan.
# - Utilisasi Longgar -> jatah belum habis, jadi gangguan kemungkinan bukan karena
#   kurang bandwidth; prioritas tidak pernah sampai Tinggi.
#
# Dibaca: MATRIKS[utilisasi][latency] = output untuk packet loss (Kecil, Sedang, Besar)
# TODO kelompok: tinjau 27 aturan ini satu per satu, semua anggota harus bisa
# menjelaskan alasannya.
MATRIKS = {
    "Longgar": {
        "Rendah": ("Rendah", "Rendah", "Menengah"),
        "Sedang": ("Rendah", "Rendah", "Menengah"),
        "Tinggi": ("Rendah", "Menengah", "Menengah"),
    },
    "Normal": {
        "Rendah": ("Rendah", "Menengah", "Menengah"),
        "Sedang": ("Menengah", "Menengah", "Tinggi"),
        "Tinggi": ("Menengah", "Tinggi", "Tinggi"),
    },
    "Padat": {
        "Rendah": ("Menengah", "Menengah", "Tinggi"),
        "Sedang": ("Menengah", "Tinggi", "Tinggi"),
        "Tinggi": ("Tinggi", "Tinggi", "Tinggi"),
    },
}

# Diratakan menjadi {(latency, packet_loss, utilisasi): prioritas} -> 27 aturan.
ATURAN = {
    (latency, loss, utilisasi): output
    for utilisasi, baris in MATRIKS.items()
    for latency, kolom in baris.items()
    for loss, output in zip(("Kecil", "Sedang", "Besar"), kolom)
}


def aturan_aktif(derajat_input, aturan=ATURAN):
    """Daftar aturan dengan kekuatan > 0: [(label_input, output, kekuatan), ...]

    derajat_input berisi satu dict hasil fuzzifikasi per variabel, dengan urutan
    yang sama seperti kunci pada `aturan`.
    """
    aktif = []
    for label in product(*derajat_input):
        kekuatan = min(mu[l] for mu, l in zip(derajat_input, label))  # AND = min
        if kekuatan > 0:
            aktif.append((label, aturan[label], kekuatan))
    return aktif


def inferensi(derajat_input, aturan=ATURAN):
    """Fuzzy output, misalnya {"Menengah": 0.2, "Tinggi": 0.5}."""
    hasil = {}
    for _, output, kekuatan in aturan_aktif(derajat_input, aturan):
        hasil[output] = max(hasil.get(output, 0.0), kekuatan)  # OR = max
    return hasil

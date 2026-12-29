"""Merangkai ketiga tahap fuzzy, ditambah metode aturan tegas sebagai pembanding."""

from defuzzifikasi import SINGLETON, centroid, weighted_average
from fuzzifikasi import HIMPUNAN, fuzzifikasi
from inferensi import ATURAN, inferensi


def fuzzy_output(latency, packet_loss, utilisasi, himpunan=HIMPUNAN):
    return inferensi([
        fuzzifikasi("latency", latency, himpunan),
        fuzzifikasi("packet_loss", packet_loss, himpunan),
        fuzzifikasi("utilisasi", utilisasi, himpunan),
    ])


def skor_mamdani(latency, packet_loss, utilisasi, himpunan=HIMPUNAN):
    return centroid(fuzzy_output(latency, packet_loss, utilisasi, himpunan))


def skor_sugeno(latency, packet_loss, utilisasi, himpunan=HIMPUNAN):
    return weighted_average(fuzzy_output(latency, packet_loss, utilisasi, himpunan))


def _label_tegas(nilai, batas, label):
    return label[sum(nilai >= b for b in batas)]


def skor_tegas(latency, packet_loss, utilisasi):
    """Pembanding non-fuzzy: 27 aturan yang sama, tetapi batasnya if-else.

    Batas diambil dari titik potong antar himpunan fuzzy (mu = 0,5), jadi yang
    dibandingkan benar-benar hanya fuzzy vs tegas.
    """
    label = (
        _label_tegas(latency, (60, 125), ("Rendah", "Sedang", "Tinggi")),
        _label_tegas(packet_loss, (2, 4), ("Kecil", "Sedang", "Besar")),
        _label_tegas(utilisasi, (50, 77.5), ("Longgar", "Normal", "Padat")),
    )
    return SINGLETON[ATURAN[label]]

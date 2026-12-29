"""Membuat data trafik sintetis untuk pengujian."""

import random

# jenis layanan: (kebutuhan minimum Mbps, maksimum Mbps, kritikal?)
# Sumber: VoIP 17-106 kbps per panggilan (Valentine, CCNA Voice Quick Reference, 2008);
# streaming 3 Mbps untuk 720p dan 5 Mbps untuk 1080p (Netflix Help Center).
# Layanan lain adalah asumsi rancangan, belum ada sumbernya.
PROFIL = {
    "VoIP": (0.1, 0.1, True),
    "Video call": (1.5, 4.0, True),
    "Ujian daring": (1.0, 3.0, True),
    "Game online": (0.5, 0.5, False),
    "Streaming": (4.0, 6.0, False),
    "Browsing": (1.0, 2.0, False),
    "Download": (10.0, 25.0, False),
}

# nama skenario: (jumlah klien, kapasitas link Mbps)
SKENARIO = {
    "Normal": (5, 50),
    "Padat": (10, 20),
    "Sangat padat": (20, 20),
}


def buat_klien(jumlah, kapasitas, acak):
    """Buat daftar klien beserta kondisi jaringannya saat bandwidth dibagi rata.

    Asumsi yang disederhanakan (tulis di batasan masalah laporan):
    beban = kebutuhan / jatah rata. Makin besar beban, makin tinggi utilisasi,
    latency, dan packet loss, ditambah gangguan acak kecil.
    """
    jatah_rata = kapasitas / jumlah
    klien = []
    for _ in range(jumlah):
        layanan = acak.choice(list(PROFIL))
        minimum, maksimum, kritikal = PROFIL[layanan]
        kebutuhan = acak.uniform(minimum, maksimum)
        beban = kebutuhan / jatah_rata
        klien.append({
            "layanan": layanan,
            "kritikal": kritikal,
            "kebutuhan": kebutuhan,
            "latency": min(200, acak.uniform(10, 40) + 80 * max(0, beban - 0.5)),
            "packet_loss": min(10, acak.uniform(0, 1) + 3 * max(0, beban - 1)),
            "utilisasi": 100 * min(1, beban),
        })
    return klien


def buat_skenario(nama, seed):
    jumlah, kapasitas = SKENARIO[nama]
    return buat_klien(jumlah, kapasitas, random.Random(seed)), kapasitas

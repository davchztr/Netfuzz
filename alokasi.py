"""Mengubah bobot prioritas menjadi jatah bandwidth (weighted max-min fair)."""

# Ketiga input fuzzy hanya menggambarkan kondisi jaringan, bukan jenis layanan.
# Layanan kritikal (video call, VoIP, ujian daring) karena itu diberi pengali di sini.
# Ini kebijakan admin jaringan, bukan bagian dari sistem fuzzy.
PENGALI_KRITIKAL = 2


def alokasikan(kebutuhan, bobot, kapasitas):
    """Bagi kapasitas sebanding bobot tanpa melebihi kebutuhan tiap klien (Mbps).

    Sisa jatah dari klien yang sudah terpenuhi dibagikan ulang ke klien lain.
    """
    hasil = [0.0] * len(kebutuhan)
    aktif = set(range(len(kebutuhan)))
    sisa = kapasitas
    while aktif:
        per_bobot = sisa / sum(bobot[i] for i in aktif)
        terpenuhi = {i for i in aktif if kebutuhan[i] <= per_bobot * bobot[i]}
        if not terpenuhi:
            for i in aktif:
                hasil[i] = per_bobot * bobot[i]
            break
        for i in terpenuhi:
            hasil[i] = kebutuhan[i]
            sisa -= kebutuhan[i]
        aktif -= terpenuhi
    return hasil

"""Grafik untuk laporan dan video. Perlu matplotlib: python3 grafik.py"""

from pathlib import Path

import matplotlib.pyplot as plt

from defuzzifikasi import HIMPUNAN_OUTPUT, TITIK_SAMPEL, centroid, mu_agregasi
from fuzzifikasi import HIMPUNAN, SEMESTA, trapesium
from sistem import fuzzy_output, skor_mamdani, skor_sugeno, skor_tegas

HASIL = Path(__file__).parent / "hasil"
SATUAN = {"latency": "ms", "packet_loss": "%", "utilisasi": "%"}


def gambar_himpunan(ax, himpunan, bawah, atas, judul):
    x = [bawah + (atas - bawah) * i / 400 for i in range(401)]
    for label, titik in himpunan.items():
        ax.plot(x, [trapesium(v, *titik) for v in x], label=label)
    ax.set(title=judul, ylabel="Derajat keanggotaan", ylim=(0, 1.05))
    ax.legend()


def fungsi_keanggotaan():
    fig, sumbu = plt.subplots(2, 2, figsize=(11, 7))
    for ax, nama in zip(sumbu.flat, HIMPUNAN):
        gambar_himpunan(ax, HIMPUNAN[nama], *SEMESTA[nama], f"{nama.replace('_', ' ')} ({SATUAN[nama]})")
    gambar_himpunan(sumbu[1][1], HIMPUNAN_OUTPUT, 0, 100, "skor prioritas (output)")
    fig.tight_layout()
    fig.savefig(HASIL / "fungsi_keanggotaan.png", dpi=150)
    # Satu gambar per variabel untuk laporan.
    daftar = [(nama, HIMPUNAN[nama], SEMESTA[nama], f"{nama.replace('_', ' ').capitalize()} ({SATUAN[nama]})")
              for nama in HIMPUNAN]
    daftar.append(("output", HIMPUNAN_OUTPUT, (0, 100), "Skor prioritas"))
    for nama, himpunan, semesta, label_x in daftar:
        fig, ax = plt.subplots(figsize=(6, 2.6))
        gambar_himpunan(ax, himpunan, *semesta, "")
        ax.set_xlabel(label_x)
        fig.tight_layout()
        fig.savefig(HASIL / f"keanggotaan_{nama}.png", dpi=200)
        plt.close(fig)


def area_clipping(latency, packet_loss, utilisasi):
    hasil = fuzzy_output(latency, packet_loss, utilisasi)
    skor = centroid(hasil)
    fig, ax = plt.subplots(figsize=(8, 4))
    gambar_himpunan(ax, HIMPUNAN_OUTPUT, 0, 100,
                    f"Agregasi Mamdani: latency {latency}, loss {packet_loss}, utilisasi {utilisasi}")
    ax.fill_between(TITIK_SAMPEL, [mu_agregasi(y, hasil) for y in TITIK_SAMPEL], color="gray", alpha=0.4)
    ax.axvline(skor, color="black", linestyle="--", label=f"Centroid = {skor:.2f}")
    ax.set_xlabel("Skor prioritas")
    ax.legend()
    fig.tight_layout()
    fig.savefig(HASIL / "area_clipping.png", dpi=150)


def respons_di_batas():
    x = list(range(80, 161))
    fig, ax = plt.subplots(figsize=(8, 4))
    for nama, f in (("Aturan tegas", skor_tegas), ("Mamdani", skor_mamdani), ("Sugeno", skor_sugeno)):
        ax.plot(x, [f(latency, 3, 65) for latency in x], label=nama)
    ax.set(title="Respons skor di batas latency (loss 3%, utilisasi 65%)",
           xlabel="Latency (ms)", ylabel="Skor prioritas")
    ax.legend()
    fig.tight_layout()
    fig.savefig(HASIL / "respons_batas.png", dpi=150)


if __name__ == "__main__":
    HASIL.mkdir(exist_ok=True)
    fungsi_keanggotaan()
    area_clipping(120, 4, 82)
    respons_di_batas()
    print(f"Grafik tersimpan di {HASIL}")

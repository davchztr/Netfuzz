"""NetFuzz - jalankan semua pengujian: python3 main.py

Untuk satu kasus dengan langkah hitungnya:
    python3 main.py <latency ms> <packet loss %> <utilisasi %>
"""

import csv
import sys
from pathlib import Path

import evaluasi
from defuzzifikasi import centroid, kategori, weighted_average
from fuzzifikasi import fuzzifikasi
from inferensi import ATURAN, aturan_aktif, inferensi
from simulasi import SKENARIO
from sistem import skor_mamdani, skor_sugeno, skor_tegas

FOLDER = Path(__file__).parent
HASIL = FOLDER / "hasil"


def cetak(judul, tabel, nama_file):
    """Tampilkan tabel di terminal dan simpan ke hasil/<nama_file>."""
    print(f"\n=== {judul} ===")
    teks = [[f"{v:.3f}" if isinstance(v, float) else str(v) for v in baris.values()] for baris in tabel]
    kolom = list(tabel[0])
    lebar = [max(len(b[i]) for b in [kolom, *teks]) for i in range(len(kolom))]
    for baris in [kolom, *teks]:
        print("  ".join(sel.ljust(w) for sel, w in zip(baris, lebar)))
    HASIL.mkdir(exist_ok=True)
    with open(HASIL / nama_file, "w", newline="", encoding="utf-8") as f:
        csv.writer(f).writerows([kolom, *teks])


def jelaskan(latency, packet_loss, utilisasi):
    """Cetak setiap langkah hitung, untuk dicocokkan dengan hitungan manual."""
    print("1. Fuzzifikasi")
    derajat = []
    for nama, nilai in (("latency", latency), ("packet_loss", packet_loss), ("utilisasi", utilisasi)):
        mu = fuzzifikasi(nama, nilai)
        derajat.append(mu)
        print(f"   {nama} = {nilai:g}: " + ", ".join(f"{l} ({m:.3f})" for l, m in mu.items() if m > 0))
    nomor = {label: i for i, label in enumerate(ATURAN, 1)}
    print("2. Inferensi (AND = min)")
    for (l, p, u), output, kekuatan in aturan_aktif(derajat):
        mu = ", ".join(f"{d[label]:.3f}" for d, label in zip(derajat, (l, p, u)))
        print(f"   R{nomor[l, p, u]}: IF latency={l} AND loss={p} AND utilisasi={u} THEN {output}: min({mu}) = {kekuatan:.3f}")
    hasil = inferensi(derajat)
    print("   Agregasi (max): " + ", ".join(f"{l} ({m:.3f})" for l, m in hasil.items()))
    print("3. Defuzzifikasi")
    for nama, skor in (
        ("Mamdani, centroid 101 titik", centroid(hasil)),
        ("Mamdani, centroid titik 10, 20, ..., 100", centroid(hasil, titik=range(10, 101, 10))),
        ("Sugeno, weighted average", weighted_average(hasil)),
    ):
        print(f"   {nama}: {skor:.2f} ({kategori(skor)})")


def main():
    kasus = evaluasi.baca_kasus(FOLDER / "data" / "kasus_uji.csv")
    tabel = []
    for k in kasus:
        x = (k["latency"], k["packet_loss"], k["utilisasi"])
        m, s = skor_mamdani(*x), skor_sugeno(*x)
        tabel.append({
            "kasus": k["kasus"], "latency": x[0], "loss": x[1], "utilisasi": x[2],
            "tegas": skor_tegas(*x), "mamdani": m, "sugeno": s,
            "kategori_mamdani": kategori(m), "kategori_sugeno": kategori(s),
        })
    cetak("Kasus uji", tabel, "kasus_uji.csv")

    akurasi = evaluasi.akurasi_penilai(kasus)
    if akurasi is None:
        print("\nAkurasi belum dihitung: isi kolom label_penilai di data/kasus_uji.csv "
              "(Rendah/Menengah/Tinggi).")
    else:
        cetak("Akurasi terhadap label penilai (%)",
              [{"metode": n, "akurasi_%": a} for n, a in akurasi.items()], "akurasi.csv")

    for nama in SKENARIO:
        cetak(f"Skenario {nama} (rata-rata 200 simulasi)", evaluasi.bandingkan_metode(nama),
              f"skenario_{nama.lower().replace(' ', '_')}.csv")

    cetak("Rata-rata skor Mamdani per layanan, skenario Padat", evaluasi.skor_per_layanan(),
          "skor_per_layanan.csv")
    cetak("Pengaruh jumlah titik sampel centroid (contoh 120/4/82 dan 200 input acak)",
          evaluasi.pengaruh_titik_sampel(), "titik_sampel.csv")
    cetak("Mamdani vs Sugeno (500 input acak)",
          [{"metrik": n, "nilai": v} for n, v in evaluasi.mamdani_vs_sugeno().items()],
          "mamdani_vs_sugeno.csv")
    cetak("Sensitivitas fungsi keanggotaan", evaluasi.sensitivitas(), "sensitivitas.csv")
    cetak("Lompatan skor di batas (latency 80-160 ms, loss 3%, utilisasi 65%)",
          evaluasi.lompatan_di_batas(), "lompatan_batas.csv")
    print(f"\nTabel tersimpan di {HASIL}")


if __name__ == "__main__":
    if len(sys.argv) == 4:
        jelaskan(*map(float, sys.argv[1:]))
    elif len(sys.argv) == 1:
        main()
    else:
        sys.exit(__doc__)

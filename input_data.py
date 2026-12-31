"""Masukkan data sendiri: python3 input_data.py"""

from fuzzifikasi import SEMESTA
from main import jelaskan

PERTANYAAN = (
    ("latency", "Latency (ms)"),
    ("packet_loss", "Packet loss (%)"),
    ("utilisasi", "Utilisasi bandwidth (%)"),
)


def tanya(nama, label):
    """Ulangi pertanyaan sampai jawabannya angka di dalam semesta."""
    bawah, atas = SEMESTA[nama]
    while True:
        teks = input(f"{label}, {bawah}-{atas}: ").strip().replace(",", ".")
        try:
            nilai = float(teks)
        except ValueError:
            print("  Masukkan angka, misalnya 2.5")
            continue
        if bawah <= nilai <= atas:
            return nilai
        print(f"  Nilai harus antara {bawah} dan {atas}")


def main():
    print("NetFuzz - hitung prioritas dari data sendiri (Ctrl+C untuk keluar)")
    while True:
        print()
        jelaskan(*(tanya(nama, label) for nama, label in PERTANYAAN))
        if input("\nHitung lagi? (y/t): ").strip().lower() != "y":
            break


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print()

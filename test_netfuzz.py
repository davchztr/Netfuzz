"""Tes validasi. Jalankan file ini langsung: python3 test_netfuzz.py"""

import unittest

from alokasi import alokasikan
from defuzzifikasi import centroid, weighted_average
from evaluasi import geser_himpunan, input_acak, jain, spearman
from fuzzifikasi import HIMPUNAN, SEMESTA, fuzzifikasi, trapesium
from inferensi import ATURAN, inferensi
from sistem import fuzzy_output, skor_mamdani, skor_sugeno

TITIK_MANUAL = range(10, 101, 10)  # 10 titik sampel seperti di slide


class TestSlideBeasiswa(unittest.TestCase):
    """Contoh dosen (slide Fuzzy sesi 2): IPK 3,00 dan gaji orang tua 10 juta.

    Jawabannya berasal dari slide, jadi ini menguji mesin fuzzy secara independen.
    """

    def setUp(self):
        ipk = {"Buruk": (0, 0, 2, 2.75), "Cukup": (2, 2.75, 2.75, 3.25), "Bagus": (2.75, 3.25, 4, 4)}
        gaji = {"Kecil": (0, 0, 1, 3), "Sedang": (1, 3, 4, 6), "Besar": (4, 6, 7, 12),
                "Sangat Besar": (7, 12, 99, 99)}
        tinggi = {("Cukup", "Kecil"), ("Bagus", "Kecil"), ("Bagus", "Sedang"), ("Bagus", "Besar")}
        aturan = {(i, g): "Tinggi" if (i, g) in tinggi else "Rendah" for i in ipk for g in gaji}
        self.output = inferensi([
            {label: trapesium(3.0, *t) for label, t in ipk.items()},
            {label: trapesium(10, *t) for label, t in gaji.items()},
        ], aturan)

    def test_inferensi(self):
        self.assertAlmostEqual(self.output["Tinggi"], 0.4)
        self.assertAlmostEqual(self.output["Rendah"], 0.5)

    def test_mamdani(self):
        nk = {"Rendah": (0, 0, 50, 80), "Tinggi": (50, 80, 100, 100)}
        self.assertAlmostEqual(centroid(self.output, nk, TITIK_MANUAL), 52.39, places=2)

    def test_sugeno(self):
        self.assertAlmostEqual(weighted_average(self.output, {"Rendah": 50, "Tinggi": 80}), 63.33, places=2)


class TestModulSprinkler(unittest.TestCase):
    """Contoh Modul IV i-Smile 2026: suhu 37 derajat C dan kelembapan 12%.

    Jawabannya berasal dari modul praktikum, sama seperti contoh beasiswa di atas.
    """

    def setUp(self):
        suhu = {"Dingin": (-99, -99, 0, 3), "Sejuk": (0, 3, 12, 15), "Normal": (12, 15, 24, 27),
                "Hangat": (24, 27, 36, 39), "Panas": (36, 39, 99, 99)}
        kelembapan = {"Kering": (0, 0, 10, 20), "Lembab": (10, 20, 40, 50), "Basah": (40, 50, 100, 100)}
        aturan = {}
        for s in suhu:
            aturan[s, "Kering"] = "Lama"
            aturan[s, "Lembab"] = "Singkat" if s in ("Dingin", "Sejuk") else "Sedang"
            aturan[s, "Basah"] = "Singkat"
        self.input = [
            {label: trapesium(37, *t) for label, t in suhu.items()},
            {label: trapesium(12, *t) for label, t in kelembapan.items()},
        ]
        self.output = inferensi(self.input, aturan)

    def test_fuzzifikasi(self):
        suhu, kelembapan = self.input
        self.assertAlmostEqual(suhu["Hangat"], 2 / 3)
        self.assertAlmostEqual(suhu["Panas"], 1 / 3)
        self.assertAlmostEqual(kelembapan["Kering"], 4 / 5)
        self.assertAlmostEqual(kelembapan["Lembab"], 1 / 5)

    def test_inferensi(self):
        self.assertEqual(set(self.output), {"Lama", "Sedang"})
        self.assertAlmostEqual(self.output["Lama"], 2 / 3)
        self.assertAlmostEqual(self.output["Sedang"], 1 / 5)

    def test_mamdani(self):
        durasi = {"Singkat": (0, 0, 20, 28), "Sedang": (20, 28, 40, 48), "Lama": (40, 48, 90, 90)}
        self.assertAlmostEqual(centroid(self.output, durasi, range(25, 71, 5)), 53.4, places=1)

    def test_sugeno(self):
        singleton = {"Singkat": 20, "Sedang": 40, "Lama": 60}
        self.assertAlmostEqual(weighted_average(self.output, singleton), 55.38, places=2)


class TestContohReadme(unittest.TestCase):
    """Contoh latency 120, loss 4, utilisasi 82 di README.

    Dihitung dengan bantuan AI, jadi bukan kunci jawaban independen. Kunci jawaban
    laporan adalah hitungan kelompok di data/studi_kasus.csv (lihat verifikasi.py).
    """

    def test_fuzzifikasi(self):
        self.assertAlmostEqual(fuzzifikasi("latency", 120)["Sedang"], 0.6)
        self.assertAlmostEqual(fuzzifikasi("latency", 120)["Tinggi"], 0.4)
        self.assertAlmostEqual(fuzzifikasi("packet_loss", 4)["Besar"], 0.5)
        self.assertAlmostEqual(fuzzifikasi("utilisasi", 82)["Padat"], 0.8)

    def test_skor(self):
        hasil = fuzzy_output(120, 4, 82)
        self.assertAlmostEqual(hasil["Menengah"], 0.2)
        self.assertAlmostEqual(hasil["Tinggi"], 0.5)
        self.assertAlmostEqual(centroid(hasil, titik=TITIK_MANUAL), 218 / 3)
        self.assertAlmostEqual(weighted_average(hasil), 50 / 0.7)


class TestRancangan(unittest.TestCase):
    def test_aturan_lengkap(self):
        self.assertEqual(len(ATURAN), 27)

    def test_aturan_monoton(self):
        """Kondisi yang lebih buruk tidak boleh menurunkan prioritas."""
        urutan = [list(HIMPUNAN[v]) for v in ("latency", "packet_loss", "utilisasi")]
        tingkat = {"Rendah": 0, "Menengah": 1, "Tinggi": 2}
        for label, output in ATURAN.items():
            for i, daftar in enumerate(urutan):
                posisi = daftar.index(label[i])
                if posisi < 2:
                    lebih_buruk = label[:i] + (daftar[posisi + 1],) + label[i + 1:]
                    self.assertGreaterEqual(tingkat[ATURAN[lebih_buruk]], tingkat[output], label)

    def test_semua_input_punya_skor(self):
        """Tidak ada celah antar himpunan, termasuk di tepi, luar semesta, dan saat digeser."""
        tepi = [[SEMESTA[v][i] for v in SEMESTA] for i in (0, 1)]
        for himpunan in (HIMPUNAN, geser_himpunan(0.9), geser_himpunan(1.1)):
            for x in [*tepi, [-5, -1, -1], [999, 50, 150], *input_acak(200)]:
                for skor in (skor_mamdani, skor_sugeno):
                    self.assertTrue(0 <= skor(*x, himpunan) <= 100)


class TestAlokasiDanMetrik(unittest.TestCase):
    def test_sisa_dibagi_ulang(self):
        self.assertEqual(alokasikan([1, 10, 10], [1, 1, 1], 9), [1, 4, 4])

    def test_bobot(self):
        self.assertEqual(alokasikan([10, 10], [2, 1], 9), [6, 3])

    def test_kapasitas_cukup(self):
        self.assertEqual(alokasikan([1, 2], [1, 5], 50), [1, 2])

    def test_jain(self):
        self.assertAlmostEqual(jain([0.5, 0.5]), 1)
        self.assertAlmostEqual(jain([1, 0]), 0.5)

    def test_spearman(self):
        self.assertAlmostEqual(spearman([1, 2, 3], [10, 20, 30]), 1)
        self.assertAlmostEqual(spearman([1, 2, 3], [3, 2, 1]), -1)


if __name__ == "__main__":
    unittest.main()

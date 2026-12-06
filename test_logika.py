"""
test_logika.py - Pengujian otomatis untuk logika.py

Penulis:
  - Arkan : TestPenilaianOOP, TestPengaturan
  - Kemal : TestRekursifDanFilter, TestCsv

Jalankan dengan:  python -m unittest test_logika -v
"""

import copy
import unittest

from logika import (
    PENGATURAN_DEFAULT,
    Penilaian,
    PenilaianPraktikum,
    csv_ke_data,
    data_ke_csv,
    filter_data_nilai,
    hitung_distribusi_grade,
    hitung_rata_rata,
    hitung_total_rekursif,
    validasi_input,
    validasi_pengaturan,
)


class TestPenilaianOOP(unittest.TestCase):
    """Bagian Arkan: validasi, class Penilaian, dan inheritance."""

    def test_validasi_valid(self):
        valid, _ = validasi_input("001", "Budi", {"Tugas": 80, "UTS": 70, "UAS": 90})
        self.assertTrue(valid)

    def test_validasi_nilai_di_luar_rentang(self):
        valid, pesan = validasi_input("001", "Budi", {"Tugas": 150})
        self.assertFalse(valid)
        self.assertIn("0 sampai 100", pesan)

    def test_validasi_nilai_negatif(self):
        valid, _ = validasi_input("001", "Budi", {"UTS": -5})
        self.assertFalse(valid)

    def test_validasi_nama_atau_nim_kosong(self):
        self.assertFalse(validasi_input("", "Budi", {"UAS": 80})[0])
        self.assertFalse(validasi_input("001", "   ", {"UAS": 80})[0])

    def test_nilai_akhir_teori(self):
        p = Penilaian("001", "Budi", tugas=80, uts=70, uas=90)
        self.assertAlmostEqual(p.hitung_nilai_akhir(), 81.0)  # 24 + 21 + 36
        self.assertEqual(p.tentukan_grade(), "B")
        self.assertEqual(p.tentukan_status(), "Lulus")

    def test_batas_grade(self):
        self.assertEqual(Penilaian("1", "A", 85, 85, 85).tentukan_grade(), "A")
        self.assertEqual(Penilaian("2", "B", 84, 84, 84).tentukan_grade(), "B")
        self.assertEqual(Penilaian("3", "E", 10, 10, 10).tentukan_grade(), "E")

    def test_status_mengulang(self):
        p = Penilaian("001", "Budi", 40, 40, 40)
        self.assertEqual(p.tentukan_status(), "Mengulang")

    def test_inheritance_praktikum(self):
        p = PenilaianPraktikum("002", "Sari", tugas=80, uts=70, uas=90, proyek=100)
        self.assertIsInstance(p, Penilaian)                   # praktikum IS-A penilaian
        self.assertAlmostEqual(p.hitung_nilai_akhir(), 87.0)  # 16 + 14 + 27 + 30
        self.assertEqual(p.tentukan_grade(), "A")             # method warisan

    def test_ke_dict(self):
        d = Penilaian("001", "Budi", 80, 70, 90).ke_dict()
        self.assertEqual(d["jenis"], "Teori")
        self.assertEqual(d["grade"], "B")


class TestPengaturan(unittest.TestCase):
    """Bagian Arkan: aturan penilaian yang bisa diubah guru."""

    def setUp(self):
        self.p = copy.deepcopy(PENGATURAN_DEFAULT)  # salinan, jangan ubah aslinya

    def test_pengaturan_bawaan_valid(self):
        self.assertEqual(validasi_pengaturan(PENGATURAN_DEFAULT), (True, ""))

    def test_total_bobot_bukan_100(self):
        self.p["bobot_teori"]["tugas"] = 0.50
        valid, pesan = validasi_pengaturan(self.p)
        self.assertFalse(valid)
        self.assertIn("100%", pesan)

    def test_bobot_negatif(self):
        self.p["bobot_praktikum"]["proyek"] = -0.10
        self.p["bobot_praktikum"]["tugas"] = 0.60
        valid, pesan = validasi_pengaturan(self.p)
        self.assertFalse(valid)
        self.assertIn("negatif", pesan)

    def test_batas_grade_tidak_menurun(self):
        self.p["batas_grade"]["B"] = 90  # B lebih tinggi dari A
        valid, pesan = validasi_pengaturan(self.p)
        self.assertFalse(valid)
        self.assertIn("menurun", pesan)

    def test_batas_lulus_di_luar_rentang(self):
        self.p["batas_lulus"] = 120
        self.assertFalse(validasi_pengaturan(self.p)[0])

    def test_bobot_teori_diubah(self):
        self.p["bobot_teori"] = {"tugas": 0.50, "uts": 0.25, "uas": 0.25}
        n = Penilaian("1", "Budi", 80, 60, 100, self.p)
        self.assertAlmostEqual(n.hitung_nilai_akhir(), 80.0)  # 40 + 15 + 25
        self.assertEqual(n.tentukan_grade(), "B")

    def test_batas_grade_diubah(self):
        # nilai 87 -> A pada aturan bawaan, tetapi B kalau A mulai dari 90
        self.assertEqual(Penilaian("1", "Budi", 87, 87, 87).tentukan_grade(), "A")
        self.p["batas_grade"]["A"] = 90
        self.assertEqual(Penilaian("1", "Budi", 87, 87, 87, self.p).tentukan_grade(), "B")

    def test_batas_lulus_diubah(self):
        self.assertEqual(Penilaian("1", "Budi", 70, 70, 70).tentukan_status(), "Lulus")
        self.p["batas_lulus"] = 75
        self.assertEqual(Penilaian("1", "Budi", 70, 70, 70, self.p).tentukan_status(), "Mengulang")

    def test_bobot_praktikum_diubah(self):
        self.p["bobot_praktikum"] = {"tugas": 0.0, "uts": 0.0, "uas": 0.0, "proyek": 1.0}
        n = PenilaianPraktikum("1", "Budi", 10, 20, 30, 95, self.p)
        self.assertAlmostEqual(n.hitung_nilai_akhir(), 95.0)  # hanya nilai proyek

    def test_pengaturan_bawaan_tidak_berubah(self):
        Penilaian("1", "Budi", 80, 80, 80, self.p)
        self.assertEqual(PENGATURAN_DEFAULT["bobot_teori"]["tugas"], 0.30)
        self.assertEqual(PENGATURAN_DEFAULT["batas_grade"]["A"], 85)


class TestRekursifDanFilter(unittest.TestCase):
    """Bagian Kemal (dan fungsi rekursif Nafis): rekursi, filter, distribusi."""

    def setUp(self):
        self.data = [
            {"nim": "001", "nama": "Budi", "jenis": "Teori", "nilai_akhir": 90, "grade": "A", "status": "Lulus"},
            {"nim": "002", "nama": "Sari", "jenis": "Teori", "nilai_akhir": 78, "grade": "B", "status": "Lulus"},
            {"nim": "003", "nama": "Budiman", "jenis": "Praktikum", "nilai_akhir": 40, "grade": "E", "status": "Mengulang"},
        ]

    def test_total_rekursif(self):
        self.assertEqual(hitung_total_rekursif([10, 20, 30]), 60)

    def test_total_rekursif_kosong(self):
        self.assertEqual(hitung_total_rekursif([]), 0)

    def test_rata_rata(self):
        self.assertEqual(hitung_rata_rata([80, 90, 100]), 90.0)

    def test_rata_rata_kosong(self):
        self.assertEqual(hitung_rata_rata([]), 0.0)

    def test_filter_semua(self):
        self.assertEqual(len(filter_data_nilai(self.data)), 3)

    def test_filter_grade(self):
        hasil = filter_data_nilai(self.data, grade="A")
        self.assertEqual([h["nama"] for h in hasil], ["Budi"])

    def test_filter_kata_kunci_tidak_peduli_huruf_besar(self):
        hasil = filter_data_nilai(self.data, kata_kunci="BUDI")
        self.assertEqual(len(hasil), 2)  # Budi dan Budiman

    def test_filter_nim(self):
        hasil = filter_data_nilai(self.data, kata_kunci="002")
        self.assertEqual(hasil[0]["nama"], "Sari")

    def test_filter_gabungan(self):
        hasil = filter_data_nilai(self.data, grade="E", kata_kunci="budi")
        self.assertEqual(len(hasil), 1)

    def test_distribusi_grade(self):
        d = hitung_distribusi_grade(self.data)
        self.assertEqual(d, {"A": 1, "B": 1, "C": 0, "D": 0, "E": 1})


class TestCsv(unittest.TestCase):
    """Bagian Kemal: unduh dan muat rekap CSV."""

    def setUp(self):
        self.data = [
            {"nim": "001", "nama": "Budi", "jenis": "Teori", "nilai_akhir": 90.0, "grade": "A", "status": "Lulus"},
            {"nim": "002", "nama": "Sari, S.", "jenis": "Praktikum", "nilai_akhir": 40.5, "grade": "E", "status": "Mengulang"},
        ]
        self.header = "nim,nama,jenis,nilai_akhir,grade,status\n"

    def test_bolak_balik(self):
        hasil, pesan = csv_ke_data(data_ke_csv(self.data))
        self.assertEqual(pesan, "")
        self.assertEqual(hasil, self.data)  # nama berisi koma tetap utuh

    def test_data_kosong_hanya_header(self):
        hasil, pesan = csv_ke_data(data_ke_csv([]))
        self.assertEqual((hasil, pesan), ([], ""))

    def test_file_kosong(self):
        hasil, pesan = csv_ke_data("")
        self.assertEqual(hasil, [])
        self.assertIn("kosong", pesan)

    def test_kolom_tidak_lengkap(self):
        hasil, pesan = csv_ke_data("nim,nama\n001,Budi\n")
        self.assertEqual(hasil, [])
        self.assertIn("Kolom", pesan)

    def test_nilai_bukan_angka(self):
        hasil, pesan = csv_ke_data(self.header + "001,Budi,Teori,abc,A,Lulus\n")
        self.assertEqual(hasil, [])
        self.assertIn("angka", pesan)

    def test_nilai_di_luar_rentang(self):
        hasil, pesan = csv_ke_data(self.header + "001,Budi,Teori,150,A,Lulus\n")
        self.assertEqual(hasil, [])
        self.assertIn("0 sampai 100", pesan)

    def test_grade_tidak_valid(self):
        hasil, pesan = csv_ke_data(self.header + "001,Budi,Teori,90,Z,Lulus\n")
        self.assertEqual(hasil, [])
        self.assertIn("grade", pesan)

    def test_nim_ganda(self):
        isi = self.header + "001,Budi,Teori,90,A,Lulus\n001,Sari,Teori,80,B,Lulus\n"
        hasil, pesan = csv_ke_data(isi)
        self.assertEqual(hasil, [])
        self.assertIn("lebih dari sekali", pesan)

    def test_bom_di_awal_file(self):
        hasil, pesan = csv_ke_data("﻿" + data_ke_csv(self.data))
        self.assertEqual(pesan, "")
        self.assertEqual(len(hasil), 2)


if __name__ == "__main__":
    unittest.main()
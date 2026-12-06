"""
logika.py - Logika inti GradeCalc App (tanpa Streamlit).

Pembagian penulis (sesuai Bab III proposal):
  - Arkan  : validasi_input(), validasi_pengaturan(), class Penilaian, class PenilaianPraktikum
  - Nafis  : hitung_total_rekursif(), hitung_rata_rata()
  - Kemal  : filter_data_nilai(), hitung_distribusi_grade()
  - Tambahan (usulan: Kemal): data_ke_csv(), csv_ke_data()

Format satu catatan nilai (dictionary) yang dipakai di seluruh aplikasi:
  {"nim": "...", "nama": "...", "jenis": "Teori"/"Praktikum",
   "nilai_akhir": 81.0, "grade": "B", "status": "Lulus"/"Mengulang"}
"""

import csv
import io

DAFTAR_GRADE = ["A", "B", "C", "D", "E"]

# Aturan penilaian bawaan. Guru bisa mengubahnya lewat sidebar aplikasi,
# lalu dikirim ke class Penilaian sebagai parameter `pengaturan`.
PENGATURAN_DEFAULT = {
    "bobot_teori": {"tugas": 0.30, "uts": 0.30, "uas": 0.40},
    "bobot_praktikum": {"tugas": 0.20, "uts": 0.20, "uas": 0.30, "proyek": 0.30},
    # Nilai minimal untuk tiap grade; di bawah batas D otomatis grade E
    "batas_grade": {"A": 85, "B": 75, "C": 65, "D": 50},
    # Nilai akhir minimal agar berstatus Lulus
    "batas_lulus": 65,
}


# =====================================================================
# BAGIAN ARKAN: validasi + OOP (class dan inheritance)
# =====================================================================

def validasi_input(nim, nama, nilai):
    """
    Memeriksa kelengkapan teks dan rentang nilai.

    nilai : dictionary, contoh {"Tugas": 80, "UTS": 70, "UAS": 90}
    return: (True, "") jika valid, atau (False, "pesan kesalahan")
    """
    if not str(nim).strip():
        return False, "NIM tidak boleh kosong."
    if not str(nama).strip():
        return False, "Nama tidak boleh kosong."

    for label, angka in nilai.items():
        if not isinstance(angka, (int, float)):
            return False, f"Nilai {label} harus berupa angka."
        if angka < 0 or angka > 100:
            return False, f"Nilai {label} harus di antara 0 sampai 100."

    return True, ""


def validasi_pengaturan(pengaturan):
    """
    Memeriksa aturan penilaian buatan pengguna.

    return: (True, "") jika valid, atau (False, "pesan kesalahan")
    """
    for nama_kelas, kunci in (("Teori", "bobot_teori"), ("Praktikum", "bobot_praktikum")):
        bobot = pengaturan[kunci]
        if any(b < 0 for b in bobot.values()):
            return False, f"Bobot {nama_kelas} tidak boleh negatif."
        total = sum(bobot.values())
        if abs(total - 1.0) > 0.0001:
            return False, f"Total bobot {nama_kelas} harus 100% (sekarang {round(total * 100)}%)."

    b = pengaturan["batas_grade"]
    if not (100 >= b["A"] > b["B"] > b["C"] > b["D"] >= 0):
        return False, "Batas grade harus menurun: A > B > C > D (antara 0 sampai 100)."

    if not 0 <= pengaturan["batas_lulus"] <= 100:
        return False, "Batas lulus harus di antara 0 sampai 100."

    return True, ""


class Penilaian:
    """Kelas TEORI: nilai akhir dari tugas, UTS, dan UAS."""

    JENIS = "Teori"

    def __init__(self, nim, nama, tugas, uts, uas, pengaturan=None):
        self.nim = nim
        self.nama = nama
        self.tugas = tugas
        self.uts = uts
        self.uas = uas
        # Jika tidak diberi aturan khusus, pakai aturan bawaan
        self.pengaturan = pengaturan if pengaturan is not None else PENGATURAN_DEFAULT

    def hitung_nilai_akhir(self):
        bobot = self.pengaturan["bobot_teori"]
        nilai = (
            self.tugas * bobot["tugas"]
            + self.uts * bobot["uts"]
            + self.uas * bobot["uas"]
        )
        return round(nilai, 2)

    def tentukan_grade(self):
        """Konversi nilai akhir ke huruf mutu A-E (percabangan if-elif-else)."""
        nilai = self.hitung_nilai_akhir()
        batas = self.pengaturan["batas_grade"]
        if nilai >= batas["A"]:
            return "A"
        elif nilai >= batas["B"]:
            return "B"
        elif nilai >= batas["C"]:
            return "C"
        elif nilai >= batas["D"]:
            return "D"
        else:
            return "E"

    def tentukan_status(self):
        lulus = self.hitung_nilai_akhir() >= self.pengaturan["batas_lulus"]
        return "Lulus" if lulus else "Mengulang"

    def ke_dict(self):
        """Mengubah objek menjadi dictionary agar mudah disimpan di list."""
        return {
            "nim": self.nim,
            "nama": self.nama,
            "jenis": self.JENIS,
            "nilai_akhir": self.hitung_nilai_akhir(),
            "grade": self.tentukan_grade(),
            "status": self.tentukan_status(),
        }


class PenilaianPraktikum(Penilaian):
    """
    Kelas PRAKTIKUM: turunan (inheritance) dari Penilaian,
    dengan tambahan nilai proyek dan bobot yang berbeda.
    """

    JENIS = "Praktikum"

    def __init__(self, nim, nama, tugas, uts, uas, proyek, pengaturan=None):
        # super() memanggil __init__ milik kelas induk (Penilaian)
        super().__init__(nim, nama, tugas, uts, uas, pengaturan)
        self.proyek = proyek  # atribut baru khusus praktikum

    # Method overriding: menimpa method milik induk
    def hitung_nilai_akhir(self):
        bobot = self.pengaturan["bobot_praktikum"]
        nilai = (
            self.tugas * bobot["tugas"]
            + self.uts * bobot["uts"]
            + self.uas * bobot["uas"]
            + self.proyek * bobot["proyek"]
        )
        return round(nilai, 2)

    # tentukan_grade(), tentukan_status(), dan ke_dict() TIDAK ditulis ulang:
    # otomatis diwarisi dari Penilaian dan memakai hitung_nilai_akhir() versi ini.


# =====================================================================
# BAGIAN NAFIS: rekursi
# =====================================================================

def hitung_total_rekursif(daftar_nilai, indeks=0):
    """
    Menjumlahkan semua elemen daftar_nilai dengan rekursi.

    Base case     : indeks sudah melewati elemen terakhir -> kembalikan 0
    Recursive case: elemen sekarang + total elemen sisanya
    """
    if indeks >= len(daftar_nilai):          # base case
        return 0
    return daftar_nilai[indeks] + hitung_total_rekursif(daftar_nilai, indeks + 1)


def hitung_rata_rata(daftar_nilai):
    """Rata-rata = total / jumlah peserta. Daftar kosong -> 0.0 (hindari bagi nol)."""
    if len(daftar_nilai) == 0:
        return 0.0
    return round(hitung_total_rekursif(daftar_nilai) / len(daftar_nilai), 2)


# =====================================================================
# BAGIAN KEMAL: filter dan distribusi grade
# =====================================================================

def filter_data_nilai(data, grade="Semua", kata_kunci=""):
    """
    Menyaring list of dictionary berdasarkan grade dan/atau kata kunci
    (nama atau NIM, huruf besar-kecil tidak dibedakan).
    """
    kata = kata_kunci.strip().lower()
    hasil = []

    for item in data:
        if grade != "Semua" and item["grade"] != grade:
            continue
        if kata and kata not in item["nama"].lower() and kata not in item["nim"].lower():
            continue
        hasil.append(item)

    return hasil


def hitung_distribusi_grade(data):
    """Menghitung jumlah tiap grade, contoh {"A": 2, "B": 3, "C": 0, "D": 1, "E": 0}."""
    distribusi = {g: 0 for g in DAFTAR_GRADE}
    for item in data:
        distribusi[item["grade"]] += 1
    return distribusi


# =====================================================================
# TAMBAHAN: unduh / muat rekap dalam bentuk CSV (usulan pemilik: Kemal)
# =====================================================================

KOLOM_CSV = ["nim", "nama", "jenis", "nilai_akhir", "grade", "status"]
JENIS_VALID = ("Teori", "Praktikum")
STATUS_VALID = ("Lulus", "Mengulang")


def data_ke_csv(data):
    """Mengubah list of dictionary menjadi teks CSV (header + satu baris per peserta)."""
    penampung = io.StringIO()
    penulis = csv.DictWriter(penampung, fieldnames=KOLOM_CSV)
    penulis.writeheader()
    for item in data:
        penulis.writerow({kolom: item[kolom] for kolom in KOLOM_CSV})
    return penampung.getvalue()


def csv_ke_data(teks):
    """
    Membaca teks CSV hasil unduhan menjadi list of dictionary.

    return: (data, "")      jika semua baris valid
            ([], "pesan")   jika ada kesalahan (tidak ada data yang dimuat sebagian)
    """
    teks = teks.lstrip("﻿")  # buang tanda BOM yang kadang ditambahkan Excel
    pembaca = csv.DictReader(io.StringIO(teks))

    if pembaca.fieldnames is None:
        return [], "File CSV kosong."
    kurang = [k for k in KOLOM_CSV if k not in pembaca.fieldnames]
    if kurang:
        return [], "Kolom CSV harus lengkap: " + ", ".join(KOLOM_CSV) + "."

    data = []
    nim_terpakai = set()
    for nomor, baris in enumerate(pembaca, start=2):  # baris 1 = header
        nim = (baris.get("nim") or "").strip()
        nama = (baris.get("nama") or "").strip()
        jenis = (baris.get("jenis") or "").strip()
        grade = (baris.get("grade") or "").strip()
        status = (baris.get("status") or "").strip()

        if not nim or not nama:
            return [], f"Baris {nomor}: NIM dan nama tidak boleh kosong."
        if nim in nim_terpakai:
            return [], f"Baris {nomor}: NIM {nim} muncul lebih dari sekali."
        try:
            nilai = float(baris.get("nilai_akhir"))
        except (TypeError, ValueError):
            return [], f"Baris {nomor}: nilai_akhir harus berupa angka."
        if nilai < 0 or nilai > 100:
            return [], f"Baris {nomor}: nilai_akhir harus di antara 0 sampai 100."
        if jenis not in JENIS_VALID:
            return [], f"Baris {nomor}: jenis harus Teori atau Praktikum."
        if grade not in DAFTAR_GRADE:
            return [], f"Baris {nomor}: grade harus salah satu dari A, B, C, D, E."
        if status not in STATUS_VALID:
            return [], f"Baris {nomor}: status harus Lulus atau Mengulang."

        nim_terpakai.add(nim)
        data.append({
            "nim": nim,
            "nama": nama,
            "jenis": jenis,
            "nilai_akhir": nilai,
            "grade": grade,
            "status": status,
        })

    return data, ""
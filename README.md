# GradeCalc App

Sistem Input dan Konversi Grade Digital: aplikasi web berbasis Python dan Streamlit
untuk mencatat nilai kelas teori maupun praktikum, menghitung nilai akhir, menentukan
grade (A-E), dan menampilkan rekap kelas. Cocok untuk menggantikan pencatatan nilai
manual di kertas, baik untuk dosen maupun guru di sekolah.

Proyek Akhir Dasar-Dasar Pemrograman, Kelompok 3, TI02 Pagi, STT Terpadu Nurul Fikri.

## Link Aplikasi
<!-- TODO (Nafis/Angga): isi link Streamlit Cloud setelah deploy -->

## Fitur
1. Input dan validasi nilai (rentang 0-100, NIM tidak boleh ganda)
2. Perhitungan nilai akhir dan grade untuk kelas teori dan praktikum
3. **Pengaturan penilaian yang bisa diubah:** bobot tiap komponen, batas tiap grade,
   dan batas lulus, supaya cocok dengan aturan sekolah atau mata pelajaran masing-masing
4. Rekap kelas: jumlah peserta, rata-rata, nilai tertinggi, persentase lulus
5. Filter berdasarkan grade dan pencarian nama/NIM
6. Grafik sebaran grade
7. Unduh rekap sebagai CSV, dan muat kembali lewat sidebar
8. Total dan rata-rata kelas dihitung dengan fungsi rekursif

## Cara Memakai (untuk guru)
1. Buka tombol **⚙️ Pengaturan penilaian** di sidebar, lalu sesuaikan bobot dan batas grade
   (total bobot harus 100%). Kalau tidak diubah, aturan bawaan di bawah yang dipakai.
2. Di tab **Input Nilai**, pilih jenis kelas, isi NIM, nama, dan nilai, lalu klik **Simpan**.
3. Di tab **Rekap Kelas**, lihat ringkasan, cari atau saring peserta, dan lihat grafik.
4. Klik **Unduh rekap (CSV)** untuk menyimpan data di laptop. Lain kali, muat kembali
   lewat sidebar (**Muat rekap dari CSV**).

## Privasi
Aplikasi tidak menyimpan data ke database. Data hanya ada selama halaman terbuka dan
hilang saat halaman ditutup, jadi unduh CSV sebelum menutup halaman. Gunakan NIS atau
inisial bila perlu.

## Aturan Bawaan
| Komponen | Teori | Praktikum |
|---|---|---|
| Tugas | 30% | 20% |
| UTS | 30% | 20% |
| UAS | 40% | 30% |
| Proyek | - | 30% |

| Nilai akhir | Grade | Status |
|---|---|---|
| 85 - 100 | A | Lulus |
| 75 - 84.99 | B | Lulus |
| 65 - 74.99 | C | Lulus |
| 50 - 64.99 | D | Mengulang |
| 0 - 49.99 | E | Mengulang |

## Cara Menjalankan
```
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```
Lalu buka http://localhost:8501

## Menjalankan Pengujian
```
python -m unittest test_logika -v
```

## Struktur Proyek
```
GradeCalc/
├── .streamlit/config.toml   # tema dan tampilan
├── docs/                    # proposal dan dokumentasi
├── presentasi/              # slide presentasi
├── app.py                   # antarmuka Streamlit
├── logika.py                # logika inti (validasi, class, rekursi, filter, CSV)
├── test_logika.py           # pengujian otomatis
├── requirements.txt         # daftar library
└── README.md
```

## Anggota Kelompok
<!-- TODO (Nafis): isi nama, NIM, dan peran -->
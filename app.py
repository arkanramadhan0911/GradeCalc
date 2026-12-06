"""
app.py - Antarmuka web GradeCalc App (Streamlit).

Penulis: Angga (main, tampilkan_sidebar, tampilkan_form_input, tampilkan_tabel_rekap)
Jalankan dengan:  streamlit run app.py
"""

import pandas as pd
import streamlit as st

from logika import (
    DAFTAR_GRADE,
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

WARNA_UTAMA = "#4F46E5"

# CSS kecil: spanduk judul dengan gradasi. Selebihnya memakai tema dari .streamlit/config.toml
CSS = """
<style>
.block-container { padding-top: 2.2rem; }
.hero {
    background: linear-gradient(135deg, #4F46E5 0%, #7C3AED 100%);
    color: #FFFFFF;
    padding: 1.5rem 1.8rem;
    border-radius: 16px;
    margin-bottom: 1.2rem;
}
.hero .judul { font-size: 2rem; font-weight: 700; line-height: 1.2; }
.hero .sub { margin-top: .35rem; opacity: .92; font-size: 1rem; }
</style>
"""

# Daftar kolom pengaturan: (kunci widget, kelompok di PENGATURAN_DEFAULT, nama bobot, label)
BOBOT_TEORI = [
    ("bt_tugas", "bobot_teori", "tugas", "Tugas"),
    ("bt_uts", "bobot_teori", "uts", "UTS"),
    ("bt_uas", "bobot_teori", "uas", "UAS"),
]
BOBOT_PRAKTIKUM = [
    ("bp_tugas", "bobot_praktikum", "tugas", "Tugas"),
    ("bp_uts", "bobot_praktikum", "uts", "UTS"),
    ("bp_uas", "bobot_praktikum", "uas", "UAS"),
    ("bp_proyek", "bobot_praktikum", "proyek", "Proyek"),
]
BATAS_GRADE = [("bg_A", "A"), ("bg_B", "B"), ("bg_C", "C"), ("bg_D", "D")]


def _persen(x):
    return int(round(x * 100))


def isi_pengaturan_bawaan(timpa=False):
    """Mengisi nilai awal widget pengaturan di session_state (timpa=True untuk reset)."""
    nilai_awal = {}
    for kunci, kelompok, nama, _ in BOBOT_TEORI + BOBOT_PRAKTIKUM:
        nilai_awal[kunci] = _persen(PENGATURAN_DEFAULT[kelompok][nama])
    for kunci, huruf in BATAS_GRADE:
        nilai_awal[kunci] = PENGATURAN_DEFAULT["batas_grade"][huruf]
    nilai_awal["batas_lulus"] = PENGATURAN_DEFAULT["batas_lulus"]

    for kunci, nilai in nilai_awal.items():
        if timpa or kunci not in st.session_state:
            st.session_state[kunci] = nilai


def baca_pengaturan():
    """Menyusun dictionary pengaturan dari isian di sidebar."""
    s = st.session_state
    pengaturan = {
        "bobot_teori": {},
        "bobot_praktikum": {},
        "batas_grade": {},
        "batas_lulus": s["batas_lulus"],
    }
    for kunci, kelompok, nama, _ in BOBOT_TEORI + BOBOT_PRAKTIKUM:
        pengaturan[kelompok][nama] = s[kunci] / 100  # persen -> pecahan
    for kunci, huruf in BATAS_GRADE:
        pengaturan["batas_grade"][huruf] = s[kunci]
    return pengaturan


def tampilkan_pengaturan():
    """Isian bobot dan batas grade, supaya aplikasi cocok dengan aturan tiap sekolah."""
    with st.expander("⚙️ Pengaturan penilaian"):
        st.caption("Sesuaikan dengan aturan sekolah atau mata pelajaran. "
                   "Perubahan berlaku untuk data yang diinput sesudahnya.")

        for judul, daftar in (("Bobot kelas Teori (%)", BOBOT_TEORI),
                              ("Bobot kelas Praktikum (%)", BOBOT_PRAKTIKUM)):
            st.markdown(f"**{judul}**")
            for kunci, _, _, label in daftar:
                st.number_input(label, min_value=0, max_value=100, step=5, key=kunci)
            total = sum(st.session_state[k] for k, _, _, _ in daftar)
            st.caption(("✅" if total == 100 else "⚠️") + f" Total bobot: {total}% (harus 100%)")

        st.markdown("**Nilai minimal tiap grade**")
        for kunci, huruf in BATAS_GRADE:
            st.number_input(f"Grade {huruf} mulai dari", min_value=0, max_value=100,
                            step=5, key=kunci)
        st.number_input("Nilai minimal untuk Lulus", min_value=0, max_value=100,
                        step=5, key="batas_lulus")

        st.button("↩️ Kembalikan ke bawaan", on_click=isi_pengaturan_bawaan, args=(True,))


def tampilkan_sidebar():
    """Info aplikasi, pengaturan penilaian, serta muat/hapus data."""
    with st.sidebar:
        st.header("ℹ️ Tentang Aplikasi")
        st.write(
            "GradeCalc membantu mencatat, mengonversi, dan merekap nilai kelas "
            "tanpa perlu menghitung manual di kertas."
        )
        st.caption("Kelompok 3 • TI02 Pagi • STT Terpadu Nurul Fikri")

        tampilkan_pengaturan()

        st.divider()
        st.subheader("📂 Data")

        berkas = st.file_uploader(
            "Muat rekap dari CSV",
            type="csv",
            help="Gunakan file hasil tombol 'Unduh rekap' agar kolomnya sesuai.",
        )
        if berkas is not None and st.button("Muat ke rekap"):
            try:
                teks = berkas.getvalue().decode("utf-8-sig")
            except UnicodeDecodeError:
                st.error("File harus berupa teks CSV (UTF-8).")
            else:
                data_baru, pesan = csv_ke_data(teks)
                if pesan:
                    st.error(pesan)
                else:
                    sudah_ada = {item["nim"] for item in st.session_state.data_nilai}
                    tambahan = [d for d in data_baru if d["nim"] not in sudah_ada]
                    st.session_state.data_nilai.extend(tambahan)
                    dilewati = len(data_baru) - len(tambahan)
                    st.success(f"{len(tambahan)} data dimuat, {dilewati} dilewati (NIM sudah ada).")

        if st.session_state.data_nilai and st.button("🗑️ Hapus semua data"):
            st.session_state.data_nilai = []
            st.toast("Semua data dihapus.")

        st.info(
            "🔒 **Privasi:** aplikasi ini tidak menyimpan data ke database. Data hanya ada "
            "selama halaman terbuka, jadi **unduh CSV sebelum menutup halaman**. "
            "Gunakan NIS atau inisial bila perlu."
        )


def tampilkan_form_input():
    """Form input nilai. Hasilnya disimpan di st.session_state.data_nilai."""
    st.subheader("Input Nilai Peserta")

    # Pengaturan harus benar dulu sebelum nilai boleh dihitung
    pengaturan = baca_pengaturan()
    valid_pengaturan, pesan_pengaturan = validasi_pengaturan(pengaturan)
    if not valid_pengaturan:
        st.error(f"Pengaturan penilaian belum benar: {pesan_pengaturan} "
                 "Perbaiki di sidebar (⚙️ Pengaturan penilaian).")
        return

    # Radio ditaruh DI LUAR form supaya kolom proyek bisa muncul/hilang langsung.
    jenis = st.radio("Jenis kelas", ["Teori", "Praktikum"], horizontal=True)

    with st.form("form_nilai", clear_on_submit=True):
        kolom_kiri, kolom_kanan = st.columns(2)
        nim = kolom_kiri.text_input("NIM", placeholder="contoh: 2024001")
        nama = kolom_kanan.text_input("Nama", placeholder="nama lengkap peserta")

        k1, k2, k3 = st.columns(3)
        tugas = k1.number_input("Nilai Tugas", value=0.0, step=1.0)
        uts = k2.number_input("Nilai UTS", value=0.0, step=1.0)
        uas = k3.number_input("Nilai UAS", value=0.0, step=1.0)

        proyek = None
        if jenis == "Praktikum":
            proyek = st.number_input("Nilai Proyek", value=0.0, step=1.0)

        kirim = st.form_submit_button("💾 Simpan", type="primary")

    if not kirim:
        return

    nilai = {"Tugas": tugas, "UTS": uts, "UAS": uas}
    if proyek is not None:
        nilai["Proyek"] = proyek

    valid, pesan = validasi_input(nim, nama, nilai)
    if not valid:
        st.warning(pesan)
        return

    # Cegah NIM ganda
    if any(item["nim"] == nim.strip() for item in st.session_state.data_nilai):
        st.warning("NIM tersebut sudah tercatat.")
        return

    if jenis == "Praktikum":
        peserta = PenilaianPraktikum(nim.strip(), nama.strip(), tugas, uts, uas, proyek, pengaturan)
    else:
        peserta = Penilaian(nim.strip(), nama.strip(), tugas, uts, uas, pengaturan)

    hasil = peserta.ke_dict()
    st.session_state.data_nilai.append(hasil)
    st.success(
        f"Tersimpan: {hasil['nama']} • nilai akhir {hasil['nilai_akhir']} "
        f"• grade {hasil['grade']} • {hasil['status']}"
    )


def tampilkan_tabel_rekap():
    """Ringkasan kelas, filter, tabel rekap, sebaran grade, dan unduh CSV."""
    data = st.session_state.data_nilai

    if not data:
        st.info("Belum ada data nilai. Mulai dari tab **📝 Input Nilai**, "
                "atau muat file CSV lewat sidebar.")
        return

    # Ringkasan memakai fungsi rekursif dari logika.py
    daftar_nilai = [item["nilai_akhir"] for item in data]
    jumlah_lulus = sum(1 for item in data if item["status"] == "Lulus")

    with st.container(border=True):
        m1, m2, m3, m4 = st.columns(4)
        m1.metric("👥 Peserta", len(data))
        m2.metric("📈 Rata-rata kelas", hitung_rata_rata(daftar_nilai))
        m3.metric("🏆 Nilai tertinggi", max(daftar_nilai))
        m4.metric("✅ Lulus", f"{round(jumlah_lulus / len(data) * 100)}%")
        st.caption(
            f"Total nilai seluruh peserta: {round(hitung_total_rekursif(daftar_nilai), 2)} "
            "(dihitung dengan fungsi rekursif)"
        )

    # Filter
    f1, f2 = st.columns([1, 2])
    grade = f1.selectbox("Filter grade", ["Semua"] + DAFTAR_GRADE)
    kata_kunci = f2.text_input("🔍 Cari nama / NIM", placeholder="ketik nama atau NIM")

    terfilter = filter_data_nilai(data, grade, kata_kunci)
    st.caption(f"Menampilkan {len(terfilter)} dari {len(data)} peserta")

    if terfilter:
        tabel = pd.DataFrame(terfilter)
        tabel["status"] = tabel["status"].map({"Lulus": "✅ Lulus", "Mengulang": "⚠️ Mengulang"})
        st.dataframe(
            tabel,
            hide_index=True,
            column_config={
                "nim": "NIM",
                "nama": "Nama",
                "jenis": "Jenis",
                "nilai_akhir": st.column_config.ProgressColumn(
                    "Nilai Akhir", min_value=0, max_value=100, format="%.1f"
                ),
                "grade": "Grade",
                "status": "Status",
            },
        )
    else:
        st.info("Tidak ada data yang cocok dengan filter.")

    st.download_button(
        "⬇️ Unduh rekap (CSV)",
        data=data_ke_csv(data),
        file_name="rekap_nilai.csv",
        mime="text/csv",
    )

    st.subheader("📊 Sebaran grade")
    st.bar_chart(pd.Series(hitung_distribusi_grade(data)), color=WARNA_UTAMA)


def main():
    st.set_page_config(page_title="GradeCalc App", page_icon="🎓", layout="wide")
    st.markdown(CSS, unsafe_allow_html=True)

    # session_state menyimpan data selama sesi; tanpa ini data hilang tiap klik.
    if "data_nilai" not in st.session_state:
        st.session_state.data_nilai = []
    isi_pengaturan_bawaan()

    tampilkan_sidebar()

    st.markdown(
        '<div class="hero">'
        '<div class="judul">🎓 GradeCalc App</div>'
        '<div class="sub">Sistem Input dan Konversi Grade Digital: catat nilai, '
        "tentukan grade, dan rekap kelas dalam hitungan detik.</div>"
        "</div>",
        unsafe_allow_html=True,
    )

    tab_input, tab_rekap = st.tabs(["📝 Input Nilai", "📊 Rekap Kelas"])
    with tab_input:
        tampilkan_form_input()
    with tab_rekap:
        tampilkan_tabel_rekap()


main()
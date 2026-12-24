"""Titik masuk utama aplikasi web Deteksi Kehadiran Penghuni Ruangan Berdasarkan Sensor Lingkungan.

Aplikasi Streamlit ini menggunakan model Random Forest teroptimasi dari dataset
Occupancy Detection (UCI ID 357) untuk mendeteksi apakah sebuah ruangan sedang
terisi (1) atau tidak terisi (0) berdasarkan lima pembacaan sensor lingkungan.
"""

from __future__ import annotations

import streamlit as st

from src.styles import terapkan_css_global
from src.views.about_dataset import tampilkan_tentang_dataset
from src.views.analytics import tampilkan_analisis
from src.views.history import tampilkan_riwayat
from src.views.landing import tampilkan_halaman_awal
from src.views.overview import tampilkan_ringkasan
from src.views.prediction import tampilkan_prediksi
from src.views.sensor_monitoring import tampilkan_pemantauan_sensor


# Konfigurasi dasar halaman browser Streamlit
st.set_page_config(
    page_title="Deteksi Kehadiran Penghuni Ruangan Berdasarkan Sensor Lingkungan",
    page_icon="📡",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Peta kunci halaman menuju label navigasi sidebar dan fungsi tampilannya
DAFTAR_HALAMAN = {
    "Ringkasan": ("I · Ringkasan", tampilkan_ringkasan),
    "Pemantauan Sensor": ("II · Pemantauan Sensor", tampilkan_pemantauan_sensor),
    "Prediksi Kehadiran": ("III · Prediksi Kehadiran", tampilkan_prediksi),
    "Riwayat": ("IV · Riwayat Prediksi", tampilkan_riwayat),
    "Analisis": ("V · Analisis & Evaluasi", tampilkan_analisis),
    "Tentang Dataset": ("VI · Dataset & Metodologi", tampilkan_tentang_dataset),
}


def inisialisasi_state() -> None:
    """Menyiapkan nilai awal penyimpanan sesi (session_state) pengguna."""
    if "entered_dashboard" not in st.session_state:
        st.session_state["entered_dashboard"] = False

    if "active_page" not in st.session_state:
        st.session_state["active_page"] = "Ringkasan"

    if "history" not in st.session_state:
        st.session_state["history"] = []


def tampilkan_sidebar() -> str:
    """Menampilkan menu navigasi halaman dan ringkasan model aktif pada sidebar."""
    with st.sidebar:
        st.markdown(
            """
            <div style="padding: 0.4rem 0 0.8rem 0; border-bottom: 1px solid rgba(198,167,123,0.25); margin-bottom: 1rem;">
                <div class="rs-chapter-kicker" style="margin-bottom:0.2rem;">Navigasi Utama</div>
                <div class="rs-display" style="font-size: 1.05rem; letter-spacing: 0.06em; line-height: 1.3;">
                    Deteksi Kehadiran Penghuni Ruangan
                </div>
                <div style="font-family:'Cormorant Garamond',serif; font-style:italic; color:#C6A77B; font-size:0.95rem; margin-top: 0.15rem;">
                    Berdasarkan Sensor Lingkungan
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        kunci_halaman = list(DAFTAR_HALAMAN.keys())
        if (
            "nav_radio" not in st.session_state
            or st.session_state["nav_radio"] not in kunci_halaman
        ):
            st.session_state["nav_radio"] = (
                st.session_state["active_page"]
                if st.session_state["active_page"] in kunci_halaman
                else "Ringkasan"
            )

        halaman_dipilih = st.radio(
            "Pilih Halaman",
            options=kunci_halaman,
            key="nav_radio",
            format_func=lambda k: DAFTAR_HALAMAN[k][0],
            label_visibility="collapsed",
        )
        st.session_state["active_page"] = halaman_dipilih

        st.markdown("<div style='height: 1.1rem;'></div>", unsafe_allow_html=True)

        if st.button("Kembali ke Beranda", type="secondary", width="stretch"):
            st.session_state["entered_dashboard"] = False
            st.rerun()

        st.session_state["sidebar_riwayat_ph"] = st.empty()
        perbarui_info_sidebar()

    return halaman_dipilih


def perbarui_info_sidebar() -> None:
    """Memperbarui ringkasan jumlah riwayat sesi di sidebar secara langsung."""
    placeholder = st.session_state.get("sidebar_riwayat_ph")
    if placeholder is None:
        return
    jumlah = len(st.session_state.get("history", []))
    html_sb = (
        '<div style="margin-top: 1.5rem; padding-top: 0.9rem; border-top: 1px solid rgba(198,167,123,0.22); font-size: 0.78rem; color: #B0A490; line-height: 1.65;">'
        '<span style="color:#C6A77B;">✦ Model Aktif:</span> Random Forest (300 pohon)<br/>'
        '<span style="color:#C6A77B;">✦ Input:</span> 5 Sensor Lingkungan<br/>'
        '<span style="color:#C6A77B;">✦ Output:</span> Terisi (1) / Tidak terisi (0)<br/>'
        f'<span style="color:#C6A77B;">✦ Riwayat Sesi:</span> {jumlah} prediksi'
        '</div>'
    )
    placeholder.markdown(html_sb, unsafe_allow_html=True)


def jalankan_aplikasi() -> None:
    """Mengatur alur perpindahan antara beranda awal dan halaman dashboard."""
    inisialisasi_state()

    # Tampilkan beranda pengantar sebelum pengguna masuk ke dashboard utama
    if not st.session_state["entered_dashboard"]:
        terapkan_css_global(sembunyikan_sidebar=True)
        tampilkan_halaman_awal()
        return

    # Tampilkan dashboard lengkap dengan sidebar navigasi
    terapkan_css_global(sembunyikan_sidebar=False)
    halaman_dipilih = tampilkan_sidebar()
    _, fungsi_halaman = DAFTAR_HALAMAN[halaman_dipilih]
    fungsi_halaman()


if __name__ == "__main__":
    jalankan_aplikasi()

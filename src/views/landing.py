"""Halaman awal (beranda) aplikasi ROOMSENSE untuk deteksi kehadiran penghuni ruangan."""

from __future__ import annotations

import streamlit as st

from src.ml_engine import DIREKTORI_ASSET, muat_gambar_base64


def tampilkan_halaman_awal() -> None:
    """Menampilkan halaman pembuka dengan ringkasan tujuan, input–output, dan ilustrasi."""
    lokasi_gambar = DIREKTORI_ASSET / "hero_occupancy.jpg"
    gambar_b64 = muat_gambar_base64(str(lokasi_gambar)) if lokasi_gambar.exists() else ""

    st.markdown("<div style='height: 1.4rem;'></div>", unsafe_allow_html=True)

    kolom_kiri, kolom_kanan = st.columns([1.08, 1.0], gap="large")

    with kolom_kiri:
        st.markdown(
            """
            <div class="rs-animate" style="padding-top: 0.4rem;">
                <div class="rs-chapter-kicker">Proyek Akhir Machine Learning · UCI Occupancy Detection (ID 357)</div>
                <h1 class="rs-display" style="font-size: clamp(2.6rem, 4.8vw, 4.0rem); margin: 0.25rem 0 0.35rem 0; line-height: 1.04;">
                    ROOMSENSE
                </h1>
                <p style="font-family: 'Cormorant Garamond', serif; font-style: italic; font-size: 1.5rem; color: #C6A77B; margin: 0 0 1.2rem 0;">
                    Deteksi Kehadiran Penghuni Ruangan Berdasarkan Sensor Lingkungan
                </p>
                <div class="rs-divider" style="margin: 0.9rem 0 1.25rem 0;">
                    <div class="rs-divider-line"></div>
                    <div class="rs-divider-sigil">✦ ❖ ✦</div>
                    <div class="rs-divider-line"></div>
                </div>
                <p style="font-size: 1.0rem; line-height: 1.7; color: #E5D9C5; margin-bottom: 1.1rem;">
                    Aplikasi klasifikasi biner ini mengevaluasi status kehadiran penghuni ruangan tanpa kamera
                    untuk menjaga privasi dan mendukung efisiensi energi (lampu &amp; AC).
                    <strong>Catatan:</strong> sistem ini merupakan <em>simulasi berbasis dataset historis UCI 357</em>
                    (bukan pembacaan sensor IoT secara real-time), namun arsitekturnya dapat dikembangkan
                    ke perangkat IoT di masa depan.
                </p>
                <div class="rs-parchment-note" style="margin-bottom: 1.2rem; font-size: 0.9rem;">
                    <strong>Alur Input → Proses → Output:</strong><br/>
                    • <strong>Input:</strong> 5 data sensor lingkungan (<code>Temperature</code> °C,
                    <code>Humidity</code> %, <code>Light</code> Lux, <code>CO₂</code> ppm,
                    <code>HumidityRatio</code> kg/kg).<br/>
                    • <strong>Proses:</strong> Validasi masukan &amp; klasifikasi dengan model
                    <strong>Random Forest Classifier</strong> teroptimasi (300 pohon).<br/>
                    • <strong>Output:</strong> Status ruangan <strong>Terisi (1)</strong> atau
                    <strong>Tidak terisi (0)</strong> beserta probabilitas prediksi.
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        tombol_jelajah, tombol_prediksi = st.columns([0.55, 0.55], gap="small")
        with tombol_jelajah:
            if st.button("Jelajahi ROOMSENSE", type="primary", width="stretch"):
                st.session_state["entered_dashboard"] = True
                st.session_state["active_page"] = "Ringkasan"
                st.session_state["nav_radio"] = "Ringkasan"
                st.rerun()
        with tombol_prediksi:
            if st.button("Langsung Prediksi", type="secondary", width="stretch"):
                st.session_state["entered_dashboard"] = True
                st.session_state["active_page"] = "Prediksi Kehadiran"
                st.session_state["nav_radio"] = "Prediksi Kehadiran"
                st.rerun()

        st.markdown(
            """
            <div style="margin-top: 1.35rem; display: flex; gap: 1.4rem; flex-wrap: wrap; color: #B0A490; font-size: 0.83rem;">
                <div><span style="color:#C6A77B;">✦</span> 5 Sensor Lingkungan</div>
                <div><span style="color:#C6A77B;">✦</span> 20.560 Observasi Historis UCI</div>
                <div><span style="color:#C6A77B;">✦</span> Privasi Tanpa Kamera</div>
            </div>
            <div style="margin-top: 0.8rem; font-size: 0.78rem; color: #9C917F; line-height: 1.55;">
                <strong>Batas penggunaan:</strong> Model dilatih pada data historis ruang kantor (2–18 Feb 2015)
                sehingga hasil prediksi hanya representatif untuk karakteristik sensor dan ruangan serupa.
            </div>
            """,
            unsafe_allow_html=True,
        )

    with kolom_kanan:
        if gambar_b64:
            st.markdown(
                f"""
                <div class="rs-animate rs-cover-frame">
                    <img src="data:image/jpeg;base64,{gambar_b64}" alt="Ilustrasi deteksi kehadiran penghuni ruangan berbasis sensor lingkungan non-kamera" />
                    <div class="rs-cover-caption">
                        Ilustrasi konsep: data suhu, kelembapan, cahaya, CO₂, dan rasio kelembapan dianalisis model ML untuk mengenali keberadaan penghuni (dataset historis UCI 357).
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )
        else:
            st.markdown(
                """
                <div class="rs-folio-card" style="text-align:center; padding: 3rem;">
                    <div class="rs-folio-label">Ilustrasi Aplikasi</div>
                    <div class="rs-folio-value">ROOMSENSE</div>
                    <div class="rs-folio-sub">Deteksi Kehadiran Penghuni Ruangan</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

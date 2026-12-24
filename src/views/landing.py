"""Halaman awal (beranda) aplikasi Deteksi Kehadiran Penghuni Ruangan Berdasarkan Sensor Lingkungan."""

from __future__ import annotations

import streamlit as st

from src.ml_engine import DIREKTORI_ASSET, muat_gambar_base64
from src.styles import render_html


def tampilkan_halaman_awal() -> None:
    """Menampilkan halaman pembuka dengan dua tombol utama langsung terlihat tanpa scroll."""
    lokasi_gambar = DIREKTORI_ASSET / "hero_occupancy.jpg"
    gambar_b64 = muat_gambar_base64(str(lokasi_gambar)) if lokasi_gambar.exists() else ""

    st.markdown("<div style='height: 0.4rem;'></div>", unsafe_allow_html=True)

    kolom_kiri, kolom_kanan = st.columns([1.08, 1.0], gap="large")

    with kolom_kiri:
        # Judul dan deskripsi dibuat ringkas agar dua tombol aksi langsung terlihat saat pertama load
        render_html(
            """
            <div class="rs-animate" style="padding-top: 0.25rem;">
                <div class="rs-chapter-kicker">Proyek Akhir Machine Learning · UCI Occupancy Detection (ID 357)</div>
                <h1 class="rs-display" style="font-size: clamp(1.75rem, 2.75vw, 2.45rem); margin: 0.25rem 0 0.45rem 0; line-height: 1.18; letter-spacing: 0.04em;">
                    Deteksi Kehadiran Penghuni Ruangan Berdasarkan Sensor Lingkungan
                </h1>
                <p style="font-family: 'Cormorant Garamond', serif; font-style: italic; font-size: 1.24rem; color: #C6A77B; margin: 0 0 0.9rem 0;">
                    Sistem Klasifikasi Biner Non-Kamera Berbasis Random Forest
                </p>
                <div class="rs-divider" style="margin: 0.65rem 0 1rem 0;">
                    <div class="rs-divider-line"></div>
                    <div class="rs-divider-sigil">✦ ❖ ✦</div>
                    <div class="rs-divider-line"></div>
                </div>
                <p style="font-size: 0.96rem; line-height: 1.65; color: #E5D9C5; margin-bottom: 1.2rem;">
                    Aplikasi klasifikasi biner ini mengevaluasi status kehadiran penghuni ruangan tanpa kamera
                    untuk menjaga privasi dan mendukung efisiensi energi (lampu &amp; AC).
                    <strong>Catatan:</strong> sistem ini merupakan <em>simulasi berbasis dataset historis UCI 357</em>
                    (bukan pembacaan sensor IoT secara real-time), namun arsitekturnya dapat dikembangkan ke IoT.
                </p>
            </div>
            """
        )

        # Dua tombol utama ditempatkan langsung di atas lipatan layar (above the fold)
        tombol_jelajah, tombol_prediksi = st.columns([1.0, 1.0], gap="small")
        with tombol_jelajah:
            if st.button("Jelajahi Dashboard", type="primary", width="stretch"):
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

        render_html(
            """
            <div style="margin-top: 1.15rem; display: flex; gap: 1.2rem; flex-wrap: wrap; color: #B0A490; font-size: 0.82rem;">
                <div><span style="color:#C6A77B;">✦</span> 5 Sensor Lingkungan</div>
                <div><span style="color:#C6A77B;">✦</span> 20.560 Observasi Historis UCI</div>
                <div><span style="color:#C6A77B;">✦</span> Privasi Tanpa Kamera</div>
            </div>
            <div style="margin-top: 0.7rem; font-size: 0.78rem; color: #9C917F; line-height: 1.55;">
                <strong>Batas penggunaan:</strong> Model dilatih pada data historis ruang kantor (2–18 Feb 2015)
                sehingga hasil prediksi hanya representatif untuk karakteristik sensor dan ruangan serupa.
            </div>
            """
        )

    with kolom_kanan:
        if gambar_b64:
            render_html(
                f"""
                <div class="rs-animate rs-cover-frame">
                    <img src="data:image/jpeg;base64,{gambar_b64}" alt="Ilustrasi deteksi kehadiran penghuni ruangan berbasis sensor lingkungan non-kamera" style="max-height: 300px; object-fit: cover;" />
                    <div class="rs-cover-caption" style="padding: 0.5rem 0.9rem; font-size: 0.88rem;">
                        Ilustrasi konsep: data suhu, kelembapan, cahaya, CO₂, dan rasio kelembapan dianalisis model ML (dataset historis UCI 357).
                    </div>
                </div>
                """
            )
        else:
            render_html(
                """
                <div class="rs-folio-card" style="text-align:center; padding: 2.2rem;">
                    <div class="rs-folio-label">Ilustrasi Aplikasi</div>
                    <div class="rs-folio-value" style="font-size: 1.5rem; line-height: 1.25;">Deteksi Kehadiran Penghuni Ruangan</div>
                    <div class="rs-folio-sub">Berdasarkan Sensor Lingkungan</div>
                </div>
                """
            )

        # Kotak Alur Input → Proses → Output dipindah ke kolom kanan agar kolom kiri tidak turun
        render_html(
            """
            <div class="rs-parchment-note" style="margin-top: 0.85rem; padding: 0.82rem 1.05rem; font-size: 0.85rem; line-height: 1.55;">
                <strong>Alur Input → Proses → Output:</strong><br/>
                • <strong>Input:</strong> 5 data sensor (<code>Temperature</code> °C, <code>Humidity</code> %,
                <code>Light</code> Lux, <code>CO₂</code> ppm, <code>HumidityRatio</code> kg/kg).<br/>
                • <strong>Proses:</strong> Validasi masukan &amp; klasifikasi <strong>Random Forest</strong> (300 pohon).<br/>
                • <strong>Output:</strong> Status ruangan <strong>Terisi (1)</strong> / <strong>Tidak terisi (0)</strong> beserta probabilitas.
            </div>
            """
        )

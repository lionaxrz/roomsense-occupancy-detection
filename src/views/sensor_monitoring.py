"""Halaman Pemantauan Sensor: ringkasan statistik dan grafik waktu lima fitur sensor."""

from __future__ import annotations

import streamlit as st

from src.charts import grafik_dinamika_sensor
from src.ml_engine import (
    FITUR_SENSOR,
    INFORMASI_SENSOR,
    format_desimal_id,
    format_ribuan_id,
    muat_dataset,
)
from src.styles import render_html, tampilkan_header_halaman, tampilkan_pemisah_dekoratif


def _desimal_fitur(fitur: str) -> int:
    """Menentukan jumlah angka desimal yang sesuai untuk tiap fitur."""
    if fitur == "HumidityRatio":
        return 6
    if fitur in ("Light", "CO2"):
        return 1
    return 2


def tampilkan_pemantauan_sensor() -> None:
    """Menampilkan statistik dan dinamika waktu kelima sensor lingkungan UCI 357."""
    tampilkan_header_halaman(
        "Bagian II · Pemantauan Sensor",
        "Pemantauan Sensor Lingkungan",
        "Visualisasi data historis lima sensor input model (Suhu, Kelembapan, Cahaya, CO₂, dan Rasio Kelembapan) terhadap waktu dengan auto-scale sumbu Y.",
    )

    pembagian_data = muat_dataset()
    kolom_pilih, kolom_info = st.columns([1.0, 2.0], gap="medium")
    with kolom_pilih:
        nama_split = st.selectbox(
            "Pilih Berkas Kronologi Dataset",
            options=["Test 2", "Training", "Test 1"],
            index=0,
            help="Test 2 mencakup periode sesudah pelatihan (11–18 Feb 2015), sedangkan Test 1 sebelum pelatihan (2–4 Feb 2015).",
        )
    df = pembagian_data[nama_split]

    with kolom_info:
        st.markdown(
            f"""
            <div class="rs-parchment-note" style="padding: 0.78rem 1.05rem; font-size: 0.9rem;">
                Menampilkan <strong>{format_ribuan_id(len(df))}</strong> pembacaan historis dari berkas <strong>{nama_split}</strong>
                ({df['date'].min().strftime('%d %b %Y %H:%M')} s.d. {df['date'].max().strftime('%d %b %Y %H:%M')} · waktu pencatatan dataset UCI).
                Kolom <code>date</code> hanya dipakai untuk urutan waktu dan bukan fitur input model.
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown("<div style='height: 0.9rem;'></div>", unsafe_allow_html=True)

    # Gunakan CSS Grid responsif 5 kartu agar sama tinggi dan wrap rapi di layar tablet/HP
    baris_terakhir = df.iloc[-1]
    waktu_terakhir = baris_terakhir["date"].strftime("%d %b %Y %H:%M")
    st.caption(
        f"Angka besar pada kelima kartu merupakan **pembacaan baris terakhir** berkas **{nama_split}** "
        f"(waktu pencatatan: **{waktu_terakhir}**)."
    )
    potongan_kartu = []
    for fitur in FITUR_SENSOR:
        info = INFORMASI_SENSOR[fitur]
        dec = _desimal_fitur(fitur)
        nilai_terakhir = format_desimal_id(baris_terakhir[fitur], dec)
        nilai_rerata = format_desimal_id(df[fitur].mean(), dec)
        nilai_min = format_desimal_id(df[fitur].min(), dec)
        nilai_maks = format_desimal_id(df[fitur].max(), dec)
        potongan_kartu.append(
            f"""
            <div class="rs-folio-card" style="padding: 1rem;">
                <div>
                    <div class="rs-folio-label" style="font-size:0.66rem;">{fitur} · Terakhir</div>
                    <div class="rs-folio-value rs-mono" style="font-size: 1.4rem;">
                        {nilai_terakhir} <span style="font-size:0.82rem; color:#C6A77B;">{info['unit']}</span>
                    </div>
                </div>
                <div class="rs-folio-sub" style="font-size:0.78rem;">
                    <strong>{info['indo']}</strong><br/>
                    Rata-rata: {nilai_rerata} {info['unit']}<br/>
                    Min–Maks: {nilai_min}–{nilai_maks}
                </div>
            </div>
            """
        )

    render_html(f'<div class="rs-grid-5">{"".join(potongan_kartu)}</div>')

    tampilkan_pemisah_dekoratif("✦")

    st.markdown("#### Grafik Perubahan Nilai Tiap Sensor (Auto-Scale Sumbu Y)")
    sensor_dipilih = st.multiselect(
        "Pilih sensor yang ingin ditampilkan",
        options=FITUR_SENSOR,
        default=FITUR_SENSOR,
    )

    if not sensor_dipilih:
        st.info("Pilih minimal satu fitur sensor untuk menampilkan grafik perubahan nilai.")
        return

    for indeks in range(0, len(sensor_dipilih), 2):
        pasangan_fitur = sensor_dipilih[indeks : indeks + 2]
        kolom_grafik = st.columns(len(pasangan_fitur), gap="medium")
        for kolom_ui, fitur in zip(kolom_grafik, pasangan_fitur):
            with kolom_ui:
                grafik = grafik_dinamika_sensor(df, fitur, INFORMASI_SENSOR[fitur]["unit"])
                st.altair_chart(grafik, width="stretch")

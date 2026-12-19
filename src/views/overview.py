"""Halaman Ringkasan: status hunian terkini, metrik model, dan profil lima sensor."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from src.ml_engine import (
    FITUR_SENSOR,
    INFORMASI_SENSOR,
    ambil_ringkasan_dataset,
    muat_dataset,
    prediksi_status_ruangan,
)
from src.styles import tampilkan_header_halaman, tampilkan_pemisah_dekoratif


def tampilkan_ringkasan() -> None:
    """Menampilkan ringkasan status kehadiran, statistik data, dan kinerja model aktif."""
    tampilkan_header_halaman(
        "Bagian I · Ringkasan",
        "Ringkasan Kondisi Ruangan",
        "Gambaran umum status kehadiran penghuni, jumlah observasi yang diuji, dan ringkasan lima sensor lingkungan.",
    )

    ringkasan = ambil_ringkasan_dataset()
    pembagian_data = muat_dataset()
    df_uji2 = pembagian_data["Test 2"]
    riwayat = st.session_state.get("history", [])

    # Gunakan prediksi terbaru pengguna jika tersedia; jika belum, gunakan baris terakhir Test 2
    if riwayat:
        terbaru = riwayat[0]
        label_sekarang = terbaru["Hasil"]
        prob_sekarang = terbaru["Prob_Occupied"]
        sumber_sekarang = f"Prediksi terbaru pengguna ({terbaru['Waktu']})"
        sensor_terkini = terbaru["Inputs"]
    else:
        baris_terbaru = df_uji2.iloc[-1]
        sampel_input = {kolom: float(baris_terbaru[kolom]) for kolom in FITUR_SENSOR}
        hasil_sampel = prediksi_status_ruangan(sampel_input)
        label_sekarang = hasil_sampel["label"]
        prob_sekarang = hasil_sampel["prob_occupied"]
        sumber_sekarang = (
            f"Observasi terakhir Test 2 ({baris_terbaru['date'].strftime('%Y-%m-%d %H:%M')})"
        )
        sensor_terkini = sampel_input

    sedang_terisi = label_sekarang == "Occupied"
    kelas_badge = "rs-badge-occupied" if sedang_terisi else "rs-badge-unoccupied"
    status_teks = "Terisi (1)" if sedang_terisi else "Tidak terisi (0)"

    # Rekap hasil prediksi pada data uji dan sesi interaktif pengguna
    sesi_terisi = sum(1 for item in riwayat if item["Hasil"] == "Occupied")
    sesi_kosong = sum(1 for item in riwayat if item["Hasil"] == "Unoccupied")
    uji_terisi = ringkasan["total_test_pred_occ"]
    uji_kosong = ringkasan["total_test_pred_unocc"]
    total_diproses = ringkasan["total_rows"] + len(riwayat)

    k1, k2, k3, k4 = st.columns(4, gap="medium")

    with k1:
        teks_prob = (
            f"Peluang terisi: {prob_sekarang * 100:.1f}%"
            if prob_sekarang is not None
            else ""
        )
        st.markdown(
            f"""
            <div class="rs-folio-card" style="height: 100%;">
                <div class="rs-folio-label">Status Hunian Terkini</div>
                <div style="margin: 0.45rem 0 0.65rem 0;">
                    <span class="rs-badge {kelas_badge}">● {status_teks}</span>
                </div>
                <div class="rs-folio-sub">{teks_prob}<br/>{sumber_sekarang}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with k2:
        st.markdown(
            f"""
            <div class="rs-folio-card" style="height: 100%;">
                <div class="rs-folio-label">Total Data Diproses</div>
                <div class="rs-folio-value rs-mono">{total_diproses:,}</div>
                <div class="rs-folio-sub">
                    {ringkasan['total_rows']:,} observasi UCI + {len(riwayat)} prediksi sesi pengguna.
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with k3:
        st.markdown(
            f"""
            <div class="rs-folio-card" style="height: 100%;">
                <div class="rs-folio-label">Prediksi Terisi (1)</div>
                <div class="rs-folio-value rs-mono" style="color: #A8DBBA;">{uji_terisi + sesi_terisi:,}</div>
                <div class="rs-folio-sub">
                    {uji_terisi:,} pada Test 1 &amp; Test 2 · {sesi_terisi} pada sesi ini.
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with k4:
        st.markdown(
            f"""
            <div class="rs-folio-card" style="height: 100%;">
                <div class="rs-folio-label">Prediksi Tidak Terisi (0)</div>
                <div class="rs-folio-value rs-mono" style="color: #E7B2A5;">{uji_kosong + sesi_kosong:,}</div>
                <div class="rs-folio-sub">
                    {uji_kosong:,} pada Test 1 &amp; Test 2 · {sesi_kosong} pada sesi ini.
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    tampilkan_pemisah_dekoratif("✦ ❖ ✦")

    st.markdown(
        """
        <div class="rs-chapter-kicker">Skema Input Sistem</div>
        <h3 style="margin-top:0;">Lima Sensor Lingkungan Pendeteksi Kehadiran</h3>
        """,
        unsafe_allow_html=True,
    )

    df_latih = pembagian_data["Training"]
    median_terisi = ringkasan["class_medians"][1]
    median_kosong = ringkasan["class_medians"][0]

    kolom_sensor = st.columns(5, gap="small")
    for kolom_ui, fitur in zip(kolom_sensor, FITUR_SENSOR):
        info = INFORMASI_SENSOR[fitur]
        nilai_fmt = info["fmt"].format(sensor_terkini[fitur])
        nilai_min = info["fmt"].format(df_latih[fitur].min())
        nilai_maks = info["fmt"].format(df_latih[fitur].max())
        with kolom_ui:
            st.markdown(
                f"""
                <div class="rs-folio-card" style="padding: 1rem;">
                    <div class="rs-folio-label" style="font-size:0.66rem;">{info['label']}</div>
                    <div class="rs-folio-value rs-mono" style="font-size: 1.45rem;">
                        {nilai_fmt} <span style="font-size:0.82rem; color:#C6A77B;">{info['unit']}</span>
                    </div>
                    <div class="rs-folio-sub" style="font-size:0.78rem;">
                        {info['indo']}<br/>
                        Rentang latih: {nilai_min}–{nilai_maks}
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    st.markdown("<div style='height: 1.1rem;'></div>", unsafe_allow_html=True)

    kolom_kiri, kolom_kanan = st.columns([1.25, 1.0], gap="large")
    with kolom_kiri:
        st.markdown("#### Perbandingan Median Sensor per Kelas (Data Latih)")
        baris_banding = []
        for fitur in FITUR_SENSOR:
            info = INFORMASI_SENSOR[fitur]
            baris_banding.append(
                {
                    "Fitur (Input X)": f"{fitur} ({info['unit']})",
                    "Median Tidak terisi (0)": info["fmt"].format(median_kosong[fitur]),
                    "Median Terisi (1)": info["fmt"].format(median_terisi[fitur]),
                    "Keterangan": info["desc"],
                }
            )
        st.dataframe(pd.DataFrame(baris_banding), width="stretch", hide_index=True)

    with kolom_kanan:
        st.markdown("#### Ringkasan Model & Output Prediksi")
        df_eval = ringkasan["eval_table"].set_index("Split")
        t1 = df_eval.loc["Test 1"]
        t2 = df_eval.loc["Test 2"]
        st.markdown(
            f"""
            <div class="rs-parchment-note">
                <strong>Model Final:</strong> <code>RandomForestClassifier</code><br/>
                (<code>n_estimators=300</code>, <code>max_depth=5</code>, <code>min_samples_leaf=5</code>)<br/><br/>
                <strong>Output Prediksi (Target y: Occupancy):</strong><br/>
                • <code>0</code> = Tidak terisi (tidak ada penghuni)<br/>
                • <code>1</code> = Terisi (ada penghuni)<br/><br/>
                <strong>Kinerja pada Berkas Uji Terpisah:</strong><br/>
                • <strong>Test 1</strong> (sebelum latih): F1 <strong>{t1['F1']*100:.2f}%</strong> · Recall <strong>{t1['Recall']*100:.2f}%</strong><br/>
                • <strong>Test 2</strong> (sesudah latih): F1 <strong>{t2['F1']*100:.2f}%</strong> · Recall <strong>{t2['Recall']*100:.2f}%</strong> · Acc <strong>{t2['Accuracy']*100:.2f}%</strong>
            </div>
            """,
            unsafe_allow_html=True,
        )

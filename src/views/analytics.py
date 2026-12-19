"""Halaman Analisis & Evaluasi: perbandingan kelas, hubungan fitur, dan metrik uji."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from src.charts import (
    grafik_hubungan_cahaya_co2,
    grafik_pengaruh_fitur,
    grafik_perbandingan_status,
    grafik_proporsi_prediksi,
    grafik_sebaran_sensor,
)
from src.ml_engine import (
    FITUR_SENSOR,
    INFORMASI_SENSOR,
    ambil_ringkasan_dataset,
    muat_dataset,
    muat_model,
)
from src.styles import tampilkan_header_halaman, tampilkan_pemisah_dekoratif


def tampilkan_analisis() -> None:
    """Menampilkan visualisasi EDA, perbandingan kandidat CV, dan evaluasi model final."""
    tampilkan_header_halaman(
        "Bagian V · Analisis & Evaluasi",
        "Analisis Data & Evaluasi Model",
        "Perbandingan distribusi kelas, hubungan fitur sensor terhadap kehadiran, hasil validasi silang, dan evaluasi terpisah tiap berkas.",
    )

    ringkasan = ambil_ringkasan_dataset()
    paket_model = muat_model()
    df_latih = muat_dataset()["Training"]
    df_split = ringkasan["split_table"]

    total_terisi = int(df_split["Terisi (1)"].sum())
    total_kosong = int(df_split["Tidak terisi (0)"].sum())

    # Bagian 1: Distribusi kelas per berkas dataset
    kolom_kiri, kolom_kanan = st.columns([1.35, 1.0], gap="large")
    with kolom_kiri:
        st.altair_chart(grafik_perbandingan_status(df_split), width="stretch")
    with kolom_kanan:
        st.altair_chart(grafik_proporsi_prediksi(total_terisi, total_kosong), width="stretch")

    st.dataframe(df_split, width="stretch", hide_index=True)

    tampilkan_pemisah_dekoratif("✦ ❖ ✦")

    # Bagian 2: Hubungan sensor dengan status kehadiran
    st.markdown("#### Hubungan Fitur Sensor terhadap Status Kehadiran (Data Latih)")
    kolom_scatter, kolom_kontribusi = st.columns([1.35, 1.0], gap="large")
    with kolom_scatter:
        st.altair_chart(grafik_hubungan_cahaya_co2(df_latih), width="stretch")
    with kolom_kontribusi:
        st.altair_chart(grafik_pengaruh_fitur(ringkasan["feature_importances"]), width="stretch")
        st.markdown(
            """
            <div class="rs-parchment-note" style="font-size:0.86rem;">
                Fitur <strong>Light</strong> dan <strong>CO₂</strong> memberikan kontribusi terbesar
                dalam membedakan ruangan terisi dan tidak terisi. Pola korelasi ini menunjukkan hubungan
                statistik pada data latih, bukan sebab-akibat langsung.
            </div>
            """,
            unsafe_allow_html=True,
        )

    pilihan_fitur = st.selectbox(
        "Pilih fitur sensor untuk melihat sebaran per kelas (Box Plot Data Latih)",
        options=FITUR_SENSOR,
        index=2,
    )
    st.altair_chart(
        grafik_sebaran_sensor(df_latih, pilihan_fitur, INFORMASI_SENSOR[pilihan_fitur]["unit"]),
        width="stretch",
    )

    tampilkan_pemisah_dekoratif("✦")

    # Bagian 3: Perbandingan validasi silang 3 algoritma (jika tersimpan di paket model)
    if "cv_comparison" in paket_model:
        st.markdown("#### Perbandingan 3 Algoritma (TimeSeriesSplit 5-Fold pada Data Latih)")
        df_cv = pd.DataFrame(paket_model["cv_comparison"]).copy()
        for kol in ["F1_Rerata", "F1_SD", "Recall_Rerata", "Precision_Rerata", "Accuracy_Rerata", "ROC_AUC_Rerata"]:
            if kol in df_cv.columns:
                df_cv[kol] = df_cv[kol].map(lambda v: f"{v:.4f}")
        st.dataframe(df_cv, width="stretch", hide_index=True)

        if "cv_final" in paket_model:
            cv_f = paket_model["cv_final"]
            st.markdown(
                f"""
                <div class="rs-parchment-note" style="margin-top:0.6rem; font-size:0.88rem;">
                    <strong>Random Forest Setelah Optimasi Terkunci</strong>
                    (<code>n_estimators=300</code>, <code>max_depth=5</code>, <code>min_samples_leaf=5</code>):
                    F1 Validasi Silang = <strong>{cv_f['F1_Rerata']:.4f} ± {cv_f['F1_SD']:.4f}</strong> |
                    Skor F1 tiap fold: <code>{cv_f['F1_Tiap_Fold']}</code>.<br/>
                    <em>Catatan:</em> Pada <code>TimeSeriesSplit(n_splits=5)</code>, salah satu fold jatuh pada
                    rentang waktu tanpa observasi kelas <code>Terisi (1)</code> (ruangan kosong terus-menerus),
                    sehingga skor F1 pada fold tersebut bernilai <code>0.0</code>. Pada 4 fold yang mengandung
                    kedua kelas, rerata F1 mencapai <strong>{sum(v for v in cv_f['F1_Tiap_Fold'] if v > 0) / max(1, sum(1 for v in cv_f['F1_Tiap_Fold'] if v > 0)):.4f}</strong>.
                </div>
                """,
                unsafe_allow_html=True,
            )

        tampilkan_pemisah_dekoratif("✦")

    # Bagian 4: Evaluasi model final pada setiap berkas secara terpisah
    st.markdown("#### Evaluasi Model Final pada Tiap Berkas (Kelas Positif: 1 / Terisi)")
    df_eval_tampil = ringkasan["eval_table"].copy()
    for kol in ["Accuracy", "Precision", "Recall", "F1", "ROC-AUC", "PR-AP"]:
        df_eval_tampil[kol] = df_eval_tampil[kol].map(lambda v: f"{v:.4f}")
    st.dataframe(df_eval_tampil, width="stretch", hide_index=True)

    kamus_cm = ringkasan["confusion_matrices"]
    cm1, cm2 = st.columns(2, gap="medium")
    for kolom_ui, nama_split, ket_waktu in [
        (cm1, "Test 1", "Periode sebelum latih: 2–4 Feb 2015"),
        (cm2, "Test 2", "Periode sesudah latih: 11–18 Feb 2015"),
    ]:
        cm = kamus_cm[nama_split]
        df_cm = pd.DataFrame(
            cm,
            index=["Aktual Tidak terisi (0)", "Aktual Terisi (1)"],
            columns=["Prediksi Tidak terisi (0)", "Prediksi Terisi (1)"],
        )
        with kolom_ui:
            st.markdown(f"**Confusion Matrix — {nama_split}** ({ket_waktu})")
            st.dataframe(df_cm, width="stretch")

    # Bagian 4b: Contoh kesalahan nyata model pada data uji Test 2 (panduan hal. 5 & 13)
    df_uji2 = muat_dataset()["Test 2"].copy()
    model_final = paket_model["model"]
    kolom_fitur = paket_model["kolom"]
    df_uji2["Prediksi"] = model_final.predict(df_uji2[kolom_fitur])
    df_uji2["Prob_Terisi"] = model_final.predict_proba(df_uji2[kolom_fitur])[:, 1]
    df_salah = df_uji2[df_uji2["Occupancy"] != df_uji2["Prediksi"]].copy()

    tampilkan_pemisah_dekoratif("✦")
    st.markdown("#### Analisis Contoh Kesalahan Nyata pada Test 2")
    st.caption(
        f"Total kesalahan prediksi pada Test 2: {len(df_salah)} dari {len(df_uji2):,} baris "
        f"({len(df_salah) / len(df_uji2) * 100:.2f}%). Ditampilkan hingga 6 contoh nyata "
        "(False Positive & False Negative)."
    )

    sampel_fp = df_salah[(df_salah["Occupancy"] == 0) & (df_salah["Prediksi"] == 1)].head(3)
    sampel_fn = df_salah[(df_salah["Occupancy"] == 1) & (df_salah["Prediksi"] == 0)].head(3)
    df_contoh_salah = pd.concat([sampel_fp, sampel_fn])

    if len(df_contoh_salah) > 0:
        baris_salah = []
        for _, row in df_contoh_salah.iterrows():
            jenis = (
                "False Positive (ditebak Terisi padahal kosong)"
                if row["Occupancy"] == 0
                else "False Negative (ditebak Tidak terisi padahal ada orang)"
            )
            dampak = (
                "Lampu/AC berisiko tetap menyala saat ruangan kosong."
                if row["Occupancy"] == 0
                else "Lampu/AC berisiko mati saat ruangan masih dipakai."
            )
            baris_salah.append(
                {
                    "Waktu (Test 2)": row["date"].strftime("%Y-%m-%d %H:%M"),
                    "Aktual": "Tidak terisi (0)" if row["Occupancy"] == 0 else "Terisi (1)",
                    "Prediksi": "Tidak terisi (0)" if row["Prediksi"] == 0 else "Terisi (1)",
                    "Prob. Terisi (%)": round(float(row["Prob_Terisi"]) * 100, 2),
                    "Light (Lux)": round(float(row["Light"]), 1),
                    "CO2 (ppm)": round(float(row["CO2"]), 1),
                    "Temp (°C)": round(float(row["Temperature"]), 2),
                    "Jenis Kesalahan": jenis,
                    "Dampak": dampak,
                }
            )
        st.dataframe(pd.DataFrame(baris_salah), width="stretch", hide_index=True)

    # Ringkasan sesi interaktif jika pengguna sudah mencoba prediksi
    riwayat = st.session_state.get("history", [])
    if riwayat:
        tampilkan_pemisah_dekoratif("✦")
        st.markdown("#### Statistik Prediksi Sesi Interaktif Pengguna")
        df_r = pd.DataFrame(riwayat)
        r_terisi = int((df_r["Hasil"] == "Occupied").sum())
        r_kosong = int((df_r["Hasil"] == "Unoccupied").sum())
        rerata_prob = df_r["Prob_Occupied"].dropna().mean() * 100
        st.markdown(
            f"""
            <div class="rs-parchment-note">
                Pada sesi ini telah dijalankan <strong>{len(df_r)}</strong> prediksi interaktif:
                <strong>{r_terisi} Terisi</strong> dan <strong>{r_kosong} Tidak terisi</strong>,
                dengan rata-rata probabilitas terisi <strong>{rerata_prob:.2f}%</strong>.
            </div>
            """,
            unsafe_allow_html=True,
        )

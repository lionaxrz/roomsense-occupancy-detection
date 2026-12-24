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
    format_desimal_id,
    format_ribuan_id,
    muat_dataset,
    muat_model,
)
from src.styles import tampilkan_header_halaman, tampilkan_pemisah_dekoratif


def _format_metrik_aman(nilai: object, desimal: int = 4) -> str:
    """Memformat metrik angka Indonesia dan mencegah tampilan NaN pada tabel."""
    try:
        angka = float(nilai)
    except (TypeError, ValueError):
        return "-"
    if pd.isna(angka):
        return "-"
    return format_desimal_id(angka, desimal)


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

    # Bagian 1: Distribusi kelas per berkas dataset (legenda donat di bawah)
    kolom_kiri, kolom_kanan = st.columns([1.3, 1.0], gap="large")
    with kolom_kiri:
        st.altair_chart(grafik_perbandingan_status(df_split), width="stretch")
    with kolom_kanan:
        st.altair_chart(grafik_proporsi_prediksi(total_terisi, total_kosong), width="stretch")

    st.caption(
        "Tip grafik: Setelah menekan ikon **Show data** (tabel) di pojok kanan atas grafik, klik ikon **Show chart** di posisi yang sama untuk kembali ke tampilan diagram. Tip tabel: Gunakan ikon **Show/hide columns** di pojok kanan atas tabel untuk menampilkan kolom yang disembunyikan."
    )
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
        "Pilih fitur sensor untuk melihat sebaran per kelas (Box Plot Data Latih · Auto-Scale)",
        options=FITUR_SENSOR,
        index=2,
    )
    st.altair_chart(
        grafik_sebaran_sensor(df_latih, pilihan_fitur, INFORMASI_SENSOR[pilihan_fitur]["unit"]),
        width="stretch",
    )

    tampilkan_pemisah_dekoratif("✦")

    # Bagian 3: Perbandingan validasi silang 3 algoritma (bebas NaN via np.nanmean)
    if "cv_comparison" in paket_model:
        st.markdown("#### Perbandingan 3 Algoritma (TimeSeriesSplit 5-Fold pada Data Latih)")
        df_cv = pd.DataFrame(paket_model["cv_comparison"]).copy()
        for kol in ["F1_Rerata", "F1_SD", "Recall_Rerata", "Precision_Rerata", "Accuracy_Rerata", "ROC_AUC_Rerata"]:
            if kol in df_cv.columns:
                df_cv[kol] = df_cv[kol].map(_format_metrik_aman)
        st.dataframe(df_cv, width="stretch", hide_index=True)

        if "cv_final" in paket_model:
            cv_f = paket_model["cv_final"]
            fold_valid = [v for v in cv_f["F1_Tiap_Fold"] if v > 0]
            rerata_4fold = sum(fold_valid) / max(1, len(fold_valid))
            st.markdown(
                f"""
                <div class="rs-parchment-note" style="margin-top:0.6rem; font-size:0.88rem;">
                    <strong>Random Forest Setelah Optimasi Terkunci</strong>
                    (<code>n_estimators=300</code>, <code>max_depth=5</code>, <code>min_samples_leaf=5</code>):
                    F1 Validasi Silang = <strong>{format_desimal_id(cv_f['F1_Rerata'], 4)} ± {format_desimal_id(cv_f['F1_SD'], 4)}</strong> |
                    Skor F1 tiap fold: <code>{cv_f['F1_Tiap_Fold']}</code>.<br/>
                    <em>Catatan Fold 3 &amp; ROC-AUC:</em> Pada <code>TimeSeriesSplit(n_splits=5)</code>, Fold 3 jatuh pada
                    akhir pekan (7–8 Feb 2015) yang berisi 100% ruangan kosong (<code>0</code>), sehingga F1 bernilai
                    <code>0,0</code> dan ROC-AUC tidak terdefinisi pada fold tersebut. Nilai <code>ROC_AUC_Rerata</code>
                    dihitung menggunakan <code>np.nanmean</code> dari <strong>4 fold valid</strong> yang memiliki kedua kelas.
                    Pada 4 fold tersebut, rerata F1 model final mencapai <strong>{format_desimal_id(rerata_4fold, 4)}</strong>.
                </div>
                """,
                unsafe_allow_html=True,
            )

        tampilkan_pemisah_dekoratif("✦")

    # Bagian 4: Evaluasi model final pada setiap berkas secara terpisah
    st.markdown("#### Evaluasi Model Final pada Tiap Berkas (Kelas Positif: 1 / Terisi)")
    df_eval_tampil = ringkasan["eval_table"].copy()
    for kol in ["Accuracy", "Precision", "Recall", "F1", "ROC-AUC", "PR-AP"]:
        df_eval_tampil[kol] = df_eval_tampil[kol].map(_format_metrik_aman)
    st.dataframe(df_eval_tampil, width="stretch", hide_index=True)

    st.markdown(
        """
        <div class="rs-parchment-note" style="margin:0.6rem 0 1rem 0; font-size:0.87rem;">
            <strong>Panduan Membaca Metrik Evaluasi:</strong><br/>
            • <strong>Precision:</strong> Seberapa akurat alarm <em>Terisi (1)</em>. Precision rendah berarti banyak salah alarm (ruangan kosong tetapi lampu/AC menyala).<br/>
            • <strong>Recall:</strong> Seberapa banyak ruangan yang benar-benar terisi berhasil terdeteksi. Recall rendah berarti ada penghuni yang terlewat (lampu/AC berisiko mati).<br/>
            • <strong>F1-Score:</strong> Rata-rata harmonik Precision dan Recall sebagai metrik utama keseimbangan kedua kesalahan.<br/>
            • <strong>PR-AP (Precision–Recall Average Precision):</strong> Mengukur ketepatan deteksi kelas minoritas <strong>Terisi (1)</strong> tanpa terkecoh oleh dominasi data ruang kosong (<code>0</code>) pada dataset.
        </div>
        """,
        unsafe_allow_html=True,
    )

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
        f"Total kesalahan prediksi pada Test 2: {format_ribuan_id(len(df_salah))} dari "
        f"{format_ribuan_id(len(df_uji2))} baris ({format_desimal_id(len(df_salah) / len(df_uji2) * 100, 2)}%). "
        "Ditampilkan hingga 6 contoh nyata (False Positive & False Negative)."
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
                    "Prob. Terisi (%)": format_desimal_id(float(row["Prob_Terisi"]) * 100, 2),
                    "Light (Lux)": format_desimal_id(float(row["Light"]), 1),
                    "CO2 (ppm)": format_desimal_id(float(row["CO2"]), 1),
                    "Temp (°C)": format_desimal_id(float(row["Temperature"]), 2),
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
                Pada sesi ini telah dijalankan <strong>{format_ribuan_id(len(df_r))}</strong> prediksi interaktif:
                <strong>{format_ribuan_id(r_terisi)} Terisi</strong> dan <strong>{format_ribuan_id(r_kosong)} Tidak terisi</strong>,
                dengan rata-rata probabilitas terisi <strong>{format_desimal_id(rerata_prob, 2)}%</strong>.
            </div>
            """,
            unsafe_allow_html=True,
        )

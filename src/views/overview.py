"""Halaman Ringkasan: status observasi terakhir, metrik model, dan profil lima sensor."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from src.ml_engine import (
    FITUR_SENSOR,
    INFORMASI_SENSOR,
    ambil_ringkasan_dataset,
    format_desimal_id,
    format_ribuan_id,
    muat_dataset,
    prediksi_status_ruangan,
)
from src.styles import render_html, tampilkan_header_halaman, tampilkan_pemisah_dekoratif


def _desimal_fitur(fitur: str) -> int:
    """Menentukan jumlah angka di belakang koma per jenis sensor."""
    if fitur == "HumidityRatio":
        return 6
    if fitur in ("Light", "CO2"):
        return 1
    return 2


def tampilkan_ringkasan() -> None:
    """Menampilkan ringkasan status kehadiran, rincian jumlah data, dan kinerja model aktif."""
    tampilkan_header_halaman(
        "Bagian I · Ringkasan",
        "Ringkasan Kondisi Ruangan",
        "Gambaran umum status observasi terakhir, rincian data latih dan data uji, serta profil lima sensor lingkungan.",
    )

    ringkasan = ambil_ringkasan_dataset()
    pembagian_data = muat_dataset()
    df_latih = pembagian_data["Training"]
    df_uji1 = pembagian_data["Test 1"]
    df_uji2 = pembagian_data["Test 2"]
    riwayat = st.session_state.get("history", [])

    # Gunakan prediksi terbaru pengguna jika tersedia; jika belum, tampilkan baris terakhir Test 2
    if riwayat:
        terbaru = riwayat[0]
        judul_kartu1 = "Status Prediksi Terakhir"
        label_sekarang = terbaru["Hasil"]
        prob_sekarang = terbaru["Prob_Occupied"]
        sumber_sekarang = f"Prediksi terbaru pengguna ({terbaru['Waktu']})"
        sensor_terkini = terbaru["Inputs"]
    else:
        baris_terbaru = df_uji2.iloc[-1]
        sampel_input = {kolom: float(baris_terbaru[kolom]) for kolom in FITUR_SENSOR}
        hasil_sampel = prediksi_status_ruangan(sampel_input)
        judul_kartu1 = "Status Observasi Terakhir"
        label_sekarang = hasil_sampel["label"]
        prob_sekarang = hasil_sampel["prob_occupied"]
        sumber_sekarang = (
            f"Observasi terakhir Test 2 ({baris_terbaru['date'].strftime('%Y-%m-%d %H:%M')} · data UCI)"
        )
        sensor_terkini = sampel_input

    sedang_terisi = label_sekarang == "Occupied"
    kelas_badge = "rs-badge-occupied" if sedang_terisi else "rs-badge-unoccupied"
    status_teks = "Terisi (1)" if sedang_terisi else "Tidak terisi (0)"

    # Rincian jumlah data yang transparan agar jumlah kartu 3 + 4 tidak membingungkan
    jml_latih = len(df_latih)
    jml_uji1 = len(df_uji1)
    jml_uji2 = len(df_uji2)
    jml_total_uji = jml_uji1 + jml_uji2
    jml_sesi = len(riwayat)
    total_diproses = ringkasan["total_rows"] + jml_sesi

    sesi_terisi = sum(1 for item in riwayat if item["Hasil"] == "Occupied")
    sesi_kosong = sum(1 for item in riwayat if item["Hasil"] == "Unoccupied")
    uji_terisi = ringkasan["total_test_pred_occ"]
    uji_kosong = ringkasan["total_test_pred_unocc"]

    teks_prob = (
        f"Peluang terisi: {format_desimal_id(prob_sekarang * 100, 1)}%"
        if prob_sekarang is not None
        else ""
    )

    # Gunakan render_html agar indentasi HTML tidak dianggap blok kode Markdown
    render_html(
        f"""
        <div class="rs-grid-4">
            <div class="rs-folio-card">
                <div>
                    <div class="rs-folio-label">{judul_kartu1}</div>
                    <div style="margin: 0.45rem 0 0.65rem 0;">
                        <span class="rs-badge {kelas_badge}">● {status_teks}</span>
                    </div>
                </div>
                <div class="rs-folio-sub">{teks_prob}<br/>{sumber_sekarang}</div>
            </div>
            <div class="rs-folio-card">
                <div>
                    <div class="rs-folio-label">Total Observasi Dataset + Sesi</div>
                    <div class="rs-folio-value rs-mono">{format_ribuan_id(total_diproses)}</div>
                </div>
                <div class="rs-folio-sub">
                    {format_ribuan_id(jml_latih)} data latih + {format_ribuan_id(jml_total_uji)} data uji
                    (Test 1: {format_ribuan_id(jml_uji1)}, Test 2: {format_ribuan_id(jml_uji2)})
                    + {format_ribuan_id(jml_sesi)} prediksi sesi.
                </div>
            </div>
            <div class="rs-folio-card">
                <div>
                    <div class="rs-folio-label">Prediksi Terisi (1) · Uji + Sesi</div>
                    <div class="rs-folio-value rs-mono" style="color: #A8DBBA;">{format_ribuan_id(uji_terisi + sesi_terisi)}</div>
                </div>
                <div class="rs-folio-sub">
                    {format_ribuan_id(uji_terisi)} dari {format_ribuan_id(jml_total_uji)} data uji
                    · {format_ribuan_id(sesi_terisi)} pada sesi ini
                    (tidak termasuk {format_ribuan_id(jml_latih)} data latih).
                </div>
            </div>
            <div class="rs-folio-card">
                <div>
                    <div class="rs-folio-label">Prediksi Tidak Terisi (0) · Uji + Sesi</div>
                    <div class="rs-folio-value rs-mono" style="color: #E7B2A5;">{format_ribuan_id(uji_kosong + sesi_kosong)}</div>
                </div>
                <div class="rs-folio-sub">
                    {format_ribuan_id(uji_kosong)} dari {format_ribuan_id(jml_total_uji)} data uji
                    · {format_ribuan_id(sesi_kosong)} pada sesi ini
                    (tidak termasuk {format_ribuan_id(jml_latih)} data latih).
                </div>
            </div>
        </div>
        """
    )

    tampilkan_pemisah_dekoratif("✦ ❖ ✦")

    st.markdown(
        """
        <div class="rs-chapter-kicker">Skema Input Sistem</div>
        <h3 style="margin-top:0;">Lima Sensor Lingkungan Pendeteksi Kehadiran</h3>
        """,
        unsafe_allow_html=True,
    )
    st.caption(f"Sumber angka pada kelima kartu: **{sumber_sekarang}**.")

    median_terisi = ringkasan["class_medians"][1]
    median_kosong = ringkasan["class_medians"][0]

    # Gunakan CSS Grid responsif 5 kartu agar tetap sejajar dan otomatis wrap di tablet/HP
    potongan_kartu_sensor = []
    for fitur in FITUR_SENSOR:
        info = INFORMASI_SENSOR[fitur]
        dec = _desimal_fitur(fitur)
        nilai_fmt = format_desimal_id(sensor_terkini[fitur], dec)
        nilai_min = format_desimal_id(df_latih[fitur].min(), dec)
        nilai_maks = format_desimal_id(df_latih[fitur].max(), dec)
        potongan_kartu_sensor.append(
            f"""
            <div class="rs-folio-card" style="padding: 1rem;">
                <div>
                    <div class="rs-folio-label" style="font-size:0.66rem;">{info['label']}</div>
                    <div class="rs-folio-value rs-mono" style="font-size: 1.4rem;">
                        {nilai_fmt} <span style="font-size:0.82rem; color:#C6A77B;">{info['unit']}</span>
                    </div>
                </div>
                <div class="rs-folio-sub" style="font-size:0.78rem;">
                    {info['indo']}<br/>
                    Rentang latih: {nilai_min}–{nilai_maks}
                </div>
            </div>
            """
        )

    render_html(f'<div class="rs-grid-5">{"".join(potongan_kartu_sensor)}</div>')

    st.markdown("<div style='height: 1.2rem;'></div>", unsafe_allow_html=True)

    kolom_kiri, kolom_kanan = st.columns([1.22, 1.0], gap="large")
    with kolom_kiri:
        st.markdown("#### Perbandingan Median Sensor per Kelas (Data Latih)")
        baris_banding = []
        for fitur in FITUR_SENSOR:
            info = INFORMASI_SENSOR[fitur]
            dec = _desimal_fitur(fitur)
            baris_banding.append(
                {
                    "Fitur (Input X)": f"{fitur} ({info['unit']})",
                    "Median Tidak terisi (0)": format_desimal_id(median_kosong[fitur], dec),
                    "Median Terisi (1)": format_desimal_id(median_terisi[fitur], dec),
                    "Keterangan": info["desc"],
                }
            )
        st.dataframe(pd.DataFrame(baris_banding), width="stretch", hide_index=True)
        st.caption(
            "Tip: Jika menyembunyikan kolom via Hide column, arahkan kursor ke pojok kanan atas tabel lalu klik ikon **Show/hide columns** untuk menampilkannya kembali."
        )

    with kolom_kanan:
        st.markdown("#### Ringkasan Model & Output Prediksi")
        df_eval = ringkasan["eval_table"].set_index("Split")
        t1 = df_eval.loc["Test 1"]
        t2 = df_eval.loc["Test 2"]
        st.markdown(
            f"""
            <div class="rs-parchment-note" style="font-size: 0.9rem;">
                <strong>Model Final:</strong> <code>RandomForestClassifier</code><br/>
                (<code>n_estimators=300</code>, <code>max_depth=5</code>, <code>min_samples_leaf=5</code>)<br/><br/>
                <strong>Output Prediksi (Target y: Occupancy):</strong><br/>
                • <code>0</code> = Tidak terisi (tidak ada penghuni)<br/>
                • <code>1</code> = Terisi (ada penghuni)<br/><br/>
                <strong>Kinerja pada Berkas Uji Terpisah (Kelas Positif: Terisi):</strong><br/>
                • <strong>Test 1</strong> (sebelum latih · {format_ribuan_id(jml_uji1)} baris):<br/>
                  &nbsp;&nbsp;Precision <strong>{format_desimal_id(t1['Precision']*100, 2)}%</strong> ·
                  Recall <strong>{format_desimal_id(t1['Recall']*100, 2)}%</strong> ·
                  F1 <strong>{format_desimal_id(t1['F1']*100, 2)}%</strong> ·
                  Acc <strong>{format_desimal_id(t1['Accuracy']*100, 2)}%</strong><br/>
                • <strong>Test 2</strong> (sesudah latih · {format_ribuan_id(jml_uji2)} baris):<br/>
                  &nbsp;&nbsp;Precision <strong>{format_desimal_id(t2['Precision']*100, 2)}%</strong> ·
                  Recall <strong>{format_desimal_id(t2['Recall']*100, 2)}%</strong> ·
                  F1 <strong>{format_desimal_id(t2['F1']*100, 2)}%</strong> ·
                  Acc <strong>{format_desimal_id(t2['Accuracy']*100, 2)}%</strong><br/><br/>
                <span style="font-size:0.82rem; color:#B0A490;">
                    <em>Makna praktis:</em> <strong>Precision</strong> rendah → salah alarm (ruangan kosong tetapi lampu/AC tetap menyala).
                    <strong>Recall</strong> rendah → terlewat (penghuni masih di dalam tetapi lampu/AC mati).
                </span>
            </div>
            """,
            unsafe_allow_html=True,
        )

"""Halaman Riwayat Prediksi: catatan kronologis hasil prediksi pada sesi pengguna."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from src.ml_engine import format_ribuan_id
from src.styles import render_html, tampilkan_header_halaman, tampilkan_pemisah_dekoratif


def tampilkan_riwayat() -> None:
    """Menampilkan daftar riwayat prediksi dengan pencarian, filter, dan ekspor CSV."""
    tampilkan_header_halaman(
        "Bagian IV · Riwayat Prediksi",
        "Riwayat Prediksi Sesi",
        "Daftar seluruh input sensor dan output prediksi yang dijalankan selama sesi ini, lengkap dengan pencarian dan unduh CSV.",
    )

    riwayat = st.session_state.get("history", [])

    # Imbauan penyimpanan sementara sesi browser & zona waktu UTC
    st.info(
        "ℹ️ **Penyimpanan Sementara:** Riwayat prediksi hanya tersimpan pada sesi browser saat ini "
        "dan **akan hilang jika halaman di-refresh atau tab ditutup**. "
        "Gunakan tombol **Unduh Riwayat (CSV)** jika ingin menyimpan hasilnya. "
        "Seluruh stempel waktu menggunakan zona waktu **UTC**."
    )

    if not riwayat:
        st.markdown(
            """
            <div class="rs-parchment-note" style="text-align: center; padding: 2rem;">
                <strong>Belum ada catatan prediksi pada sesi ini.</strong><br/>
                Buka menu <strong>III · Prediksi Kehadiran</strong> untuk menjalankan prediksi pertama Anda;
                setiap input dan output prediksi akan tercatat otomatis di halaman ini.
            </div>
            """,
            unsafe_allow_html=True,
        )
        return

    df_riwayat = pd.DataFrame(
        [
            {
                "Waktu (UTC)": item["Waktu"],
                "Status": item.get("Hasil_ID", "Terisi" if item["Hasil"] == "Occupied" else "Tidak terisi"),
                "Kelas": item.get("Kelas", 1 if item["Hasil"] == "Occupied" else 0),
                "Prob. Terisi (%)": round(item["Prob_Occupied"] * 100, 2)
                if item["Prob_Occupied"] is not None
                else None,
                "Prob. Tidak terisi (%)": round(item["Prob_Unoccupied"] * 100, 2)
                if item["Prob_Unoccupied"] is not None
                else None,
                "Temperature (°C)": round(item["Temperature"], 2),
                "Humidity (%)": round(item["Humidity"], 2),
                "Light (Lux)": round(item["Light"], 2),
                "CO2 (ppm)": round(item["CO2"], 2),
                "HumidityRatio (kg/kg)": round(item["HumidityRatio"], 6),
            }
            for item in riwayat
        ]
    )

    total = len(df_riwayat)
    jumlah_terisi = int((df_riwayat["Kelas"] == 1).sum())
    jumlah_kosong = int((df_riwayat["Kelas"] == 0).sum())

    # Render HTML rapat agar semua kartu ter-render rapi dan tidak berubah jadi blok kode
    render_html(
        f"""
        <div class="rs-grid-3">
            <div class="rs-folio-card">
                <div class="rs-folio-label">Total Catatan Sesi</div>
                <div class="rs-folio-value rs-mono">{format_ribuan_id(total)}</div>
            </div>
            <div class="rs-folio-card">
                <div class="rs-folio-label">Terisi (1)</div>
                <div class="rs-folio-value rs-mono" style="color:#A8DBBA;">{format_ribuan_id(jumlah_terisi)}</div>
            </div>
            <div class="rs-folio-card">
                <div class="rs-folio-label">Tidak terisi (0)</div>
                <div class="rs-folio-value rs-mono" style="color:#E7B2A5;">{format_ribuan_id(jumlah_kosong)}</div>
            </div>
        </div>
        """
    )

    tampilkan_pemisah_dekoratif("✦")

    # Kontrol pencarian dan filter tabel riwayat
    f1, f2, f3 = st.columns([1.2, 1.0, 1.0], gap="medium")
    with f1:
        kata_kunci = st.text_input(
            "Cari riwayat (waktu, nilai sensor, atau status)",
            placeholder="Contoh: 2026 atau Terisi atau 450",
        ).strip()
    with f2:
        filter_status = st.selectbox(
            "Filter Status",
            options=["Semua", "Terisi", "Tidak terisi"],
        )
    with f3:
        prob_min = st.slider(
            "Probabilitas Terisi minimum (%)",
            min_value=0,
            max_value=100,
            value=0,
        )

    data_tersaring = df_riwayat.copy()
    if filter_status != "Semua":
        data_tersaring = data_tersaring[data_tersaring["Status"] == filter_status]
    if prob_min > 0:
        data_tersaring = data_tersaring[data_tersaring["Prob. Terisi (%)"].fillna(0) >= prob_min]
    if kata_kunci:
        cocok = (
            data_tersaring.astype(str)
            .apply(lambda kol: kol.str.contains(kata_kunci, case=False, na=False))
            .any(axis=1)
        )
        data_tersaring = data_tersaring[cocok]

    st.caption(
        f"Menampilkan {format_ribuan_id(len(data_tersaring))} dari "
        f"{format_ribuan_id(len(df_riwayat))} catatan riwayat."
    )
    st.dataframe(data_tersaring, width="stretch", hide_index=True)
    st.caption(
        "Tip: Jika ada kolom yang tersembunyi (Hide column), arahkan kursor ke pojok kanan atas tabel lalu klik ikon **Show/hide columns** untuk menampilkannya kembali."
    )

    st.markdown("<div style='height: 0.6rem;'></div>", unsafe_allow_html=True)

    # Pisahkan tombol Unduh (kiri) dan Hapus (kanan jauh, warna merah peringatan) agar tidak salah klik
    kol_unduh, _, kol_hapus = st.columns([1.25, 2.1, 1.15], gap="medium")
    with kol_unduh:
        csv_bytes = data_tersaring.to_csv(index=False).encode("utf-8")
        st.download_button(
            "Unduh Riwayat (CSV)",
            data=csv_bytes,
            file_name="deteksi_kehadiran_riwayat_prediksi.csv",
            mime="text/csv",
            width="stretch",
        )
    with kol_hapus:
        if st.button(
            "Hapus Riwayat",
            key="btn_hapus_riwayat",
            help="Hati-hati: menghapus seluruh catatan riwayat prediksi pada sesi ini secara permanen.",
            width="stretch",
        ):
            st.session_state["history"] = []
            st.rerun()

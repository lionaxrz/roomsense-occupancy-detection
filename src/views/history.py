"""Halaman Riwayat Prediksi: catatan kronologis hasil prediksi pada sesi pengguna."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from src.styles import tampilkan_header_halaman, tampilkan_pemisah_dekoratif


def tampilkan_riwayat() -> None:
    """Menampilkan daftar riwayat prediksi dengan pencarian, filter, dan ekspor CSV."""
    tampilkan_header_halaman(
        "Bagian IV · Riwayat Prediksi",
        "Riwayat Prediksi Sesi",
        "Daftar seluruh input sensor dan output prediksi yang dijalankan selama sesi ini, lengkap dengan pencarian dan unduh CSV.",
    )

    riwayat = st.session_state.get("history", [])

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
                "Waktu": item["Waktu"],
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

    k1, k2, k3 = st.columns(3, gap="medium")
    with k1:
        st.markdown(
            f"<div class='rs-folio-card'><div class='rs-folio-label'>Total Catatan</div><div class='rs-folio-value rs-mono'>{total}</div></div>",
            unsafe_allow_html=True,
        )
    with k2:
        st.markdown(
            f"<div class='rs-folio-card'><div class='rs-folio-label'>Terisi (1)</div><div class='rs-folio-value rs-mono' style='color:#A8DBBA;'>{jumlah_terisi}</div></div>",
            unsafe_allow_html=True,
        )
    with k3:
        st.markdown(
            f"<div class='rs-folio-card'><div class='rs-folio-label'>Tidak terisi (0)</div><div class='rs-folio-value rs-mono' style='color:#E7B2A5;'>{jumlah_kosong}</div></div>",
            unsafe_allow_html=True,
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

    st.caption(f"Menampilkan {len(data_tersaring)} dari {len(df_riwayat)} catatan riwayat.")
    st.dataframe(data_tersaring, width="stretch", hide_index=True)

    b1, b2, _ = st.columns([1.0, 1.0, 2.0], gap="medium")
    with b1:
        csv_bytes = data_tersaring.to_csv(index=False).encode("utf-8")
        st.download_button(
            "Unduh Riwayat (CSV)",
            data=csv_bytes,
            file_name="roomsense_riwayat_prediksi.csv",
            mime="text/csv",
            width="stretch",
        )
    with b2:
        if st.button("Bersihkan Riwayat", type="secondary", width="stretch"):
            st.session_state["history"] = []
            st.rerun()

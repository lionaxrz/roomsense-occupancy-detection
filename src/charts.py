"""Modul grafik Altair bertema editorial gelap untuk aplikasi ROOMSENSE.

Seluruh fungsi menghasilkan visualisasi interaktif berbahasa Indonesia
dengan judul, label sumbu, satuan, dan legenda yang konsisten.
"""

from __future__ import annotations

import altair as alt
import pandas as pd

# Palet warna seragam sesuai konfigurasi tema Streamlit
WARNA_LATAR = "#132237"
WARNA_GRID = "rgba(198, 167, 123, 0.12)"
WARNA_TEKS = "#E5D9C5"
WARNA_TEKS_REDUP = "#B0A490"
WARNA_EMAS = "#C6A77B"
WARNA_BIRU = "#4B759F"
WARNA_TERISI = "#7EB693"
WARNA_KOSONG = "#C48272"


def terapkan_tema_grafik(grafik: alt.Chart) -> alt.Chart:
    """Mengatur warna latar, sumbu, grid, legenda, dan tipografi grafik."""
    return (
        grafik.configure(
            background=WARNA_LATAR,
            padding={"left": 14, "right": 14, "top": 14, "bottom": 12},
        )
        .configure_view(
            stroke="rgba(198, 167, 123, 0.22)",
            strokeWidth=1,
        )
        .configure_axis(
            labelColor=WARNA_TEKS_REDUP,
            titleColor=WARNA_TEKS,
            gridColor=WARNA_GRID,
            domainColor="rgba(198, 167, 123, 0.25)",
            tickColor="rgba(198, 167, 123, 0.25)",
            labelFont="Inter",
            titleFont="Cinzel",
            titleFontSize=11,
            labelFontSize=11,
        )
        .configure_legend(
            labelColor=WARNA_TEKS,
            titleColor=WARNA_EMAS,
            titleFont="Cinzel",
            labelFont="Inter",
            orient="top",
        )
        .configure_title(
            color=WARNA_TEKS,
            font="Cormorant Garamond",
            fontSize=18,
            anchor="start",
        )
    )


def grafik_dinamika_sensor(
    df: pd.DataFrame,
    fitur: str,
    satuan: str,
) -> alt.Chart:
    """Menampilkan perubahan nilai sensor terhadap waktu pengukuran."""
    # Kurangi kepadatan titik agar grafik tetap ringan dan mudah dibaca di browser
    langkah = max(1, len(df) // 650)
    data_sampel = df.iloc[::langkah].copy()

    dasar = alt.Chart(data_sampel).encode(
        x=alt.X("date:T", title="Waktu Pengukuran"),
        y=alt.Y(
            f"{fitur}:Q",
            title=f"{fitur} ({satuan})",
            scale=alt.Scale(zero=False),
        ),
        tooltip=[
            alt.Tooltip("date:T", title="Waktu", format="%Y-%m-%d %H:%M"),
            alt.Tooltip(
                f"{fitur}:Q",
                title=f"{fitur} ({satuan})",
                format=".4f" if fitur == "HumidityRatio" else ".2f",
            ),
            alt.Tooltip("Status_ID:N", title="Status Aktual"),
        ],
    )

    area = dasar.mark_area(
        line={"color": WARNA_EMAS, "strokeWidth": 1.8},
        color=alt.Gradient(
            gradient="linear",
            stops=[
                alt.GradientStop(color="rgba(198, 167, 123, 0.28)", offset=0),
                alt.GradientStop(color="rgba(16, 29, 48, 0.02)", offset=1),
            ],
            x1=1,
            x2=1,
            y1=0,
            y2=1,
        ),
    )

    titik = dasar.mark_circle(size=18, opacity=0.65).encode(
        color=alt.Color(
            "Status_ID:N",
            scale=alt.Scale(
                domain=["Tidak terisi", "Terisi"],
                range=[WARNA_KOSONG, WARNA_TERISI],
            ),
            legend=alt.Legend(title="Status Aktual"),
        )
    )

    grafik = (area + titik).properties(
        height=250,
        title=f"Dinamika {fitur} ({satuan}) terhadap Waktu",
    )
    return terapkan_tema_grafik(grafik)


def grafik_perbandingan_status(data_bagi: pd.DataFrame) -> alt.Chart:
    """Membandingkan jumlah observasi tidak terisi dan terisi di tiap berkas."""
    data_ubah = data_bagi.melt(
        id_vars=["Berkas"],
        value_vars=["Tidak terisi (0)", "Terisi (1)"],
        var_name="Status",
        value_name="Jumlah",
    )

    grafik = (
        alt.Chart(data_ubah)
        .mark_bar(cornerRadiusTopLeft=4, cornerRadiusTopRight=4)
        .encode(
            x=alt.X(
                "Berkas:N",
                title="Berkas Dataset",
                sort=["Training", "Test 1", "Test 2"],
            ),
            xOffset="Status:N",
            y=alt.Y("Jumlah:Q", title="Jumlah Observasi"),
            color=alt.Color(
                "Status:N",
                scale=alt.Scale(
                    domain=["Tidak terisi (0)", "Terisi (1)"],
                    range=[WARNA_KOSONG, WARNA_TERISI],
                ),
                legend=alt.Legend(title="Status Ruangan"),
            ),
            tooltip=[
                alt.Tooltip("Berkas:N", title="Dataset"),
                alt.Tooltip("Status:N", title="Status"),
                alt.Tooltip("Jumlah:Q", title="Jumlah", format=","),
            ],
        )
        .properties(
            height=300,
            title="Perbandingan Kelas per Berkas Dataset",
        )
    )
    return terapkan_tema_grafik(grafik)


def grafik_hubungan_cahaya_co2(data_latih: pd.DataFrame) -> alt.Chart:
    """Menampilkan sebaran hubungan cahaya (Light) dan CO2 berdasarkan status."""
    langkah = max(1, len(data_latih) // 1800)
    data_sampel = data_latih.iloc[::langkah].copy()

    grafik = (
        alt.Chart(data_sampel)
        .mark_circle(size=34, opacity=0.68)
        .encode(
            x=alt.X("Light:Q", title="Intensitas Cahaya (Lux)"),
            y=alt.Y("CO2:Q", title="Kadar CO₂ (ppm)"),
            color=alt.Color(
                "Status_ID:N",
                scale=alt.Scale(
                    domain=["Tidak terisi", "Terisi"],
                    range=[WARNA_KOSONG, WARNA_TERISI],
                ),
                legend=alt.Legend(title="Status Ruangan"),
            ),
            tooltip=[
                alt.Tooltip("Light:Q", title="Cahaya (Lux)", format=".1f"),
                alt.Tooltip("CO2:Q", title="CO₂ (ppm)", format=".1f"),
                alt.Tooltip("Temperature:Q", title="Suhu (°C)", format=".2f"),
                alt.Tooltip("Status_ID:N", title="Status"),
            ],
        )
        .properties(
            height=340,
            title="Hubungan Cahaya dan CO₂ terhadap Status Kehadiran",
        )
    )
    return terapkan_tema_grafik(grafik)


def grafik_pengaruh_fitur(data_kepentingan: pd.DataFrame) -> alt.Chart:
    """Menampilkan tingkat kontribusi masing-masing fitur sensor pada model."""
    grafik = (
        alt.Chart(data_kepentingan)
        .mark_bar(
            cornerRadiusTopRight=5,
            cornerRadiusBottomRight=5,
            color=WARNA_EMAS,
        )
        .encode(
            x=alt.X(
                "Importance:Q",
                title="Tingkat Kontribusi Fitur",
                axis=alt.Axis(format=".0%"),
            ),
            y=alt.Y("Fitur:N", sort="-x", title="Fitur Sensor"),
            tooltip=[
                alt.Tooltip("Fitur:N", title="Fitur"),
                alt.Tooltip("Importance:Q", title="Kontribusi", format=".4f"),
            ],
        )
        .properties(
            height=240,
            title="Pengaruh Fitur Sensor pada Random Forest",
        )
    )
    return terapkan_tema_grafik(grafik)


def grafik_sebaran_sensor(
    data_latih: pd.DataFrame,
    fitur: str,
    satuan: str,
) -> alt.Chart:
    """Menampilkan box plot distribusi nilai sensor untuk tiap status ruangan."""
    grafik = (
        alt.Chart(data_latih)
        .mark_boxplot(extent="min-max", size=44)
        .encode(
            x=alt.X("Status_ID:N", title="Status Ruangan"),
            y=alt.Y(
                f"{fitur}:Q",
                title=f"{fitur} ({satuan})",
                scale=alt.Scale(zero=False),
            ),
            color=alt.Color(
                "Status_ID:N",
                scale=alt.Scale(
                    domain=["Tidak terisi", "Terisi"],
                    range=[WARNA_KOSONG, WARNA_TERISI],
                ),
                legend=None,
            ),
        )
        .properties(
            height=280,
            title=f"Sebaran Nilai {fitur} per Status Ruangan (Data Latih)",
        )
    )
    return terapkan_tema_grafik(grafik)


def grafik_proporsi_prediksi(
    jumlah_terisi: int,
    jumlah_kosong: int,
) -> alt.Chart:
    """Menampilkan diagram donat proporsi kelas pada keseluruhan observasi."""
    data_jumlah = pd.DataFrame(
        [
            {"Status": "Terisi", "Jumlah": jumlah_terisi},
            {"Status": "Tidak terisi", "Jumlah": jumlah_kosong},
        ]
    )

    grafik = (
        alt.Chart(data_jumlah)
        .mark_arc(
            innerRadius=56,
            outerRadius=95,
            stroke="#101D30",
            strokeWidth=2,
        )
        .encode(
            theta=alt.Theta("Jumlah:Q"),
            color=alt.Color(
                "Status:N",
                scale=alt.Scale(
                    domain=["Tidak terisi", "Terisi"],
                    range=[WARNA_KOSONG, WARNA_TERISI],
                ),
                legend=alt.Legend(title="Status Ruangan"),
            ),
            tooltip=[
                alt.Tooltip("Status:N", title="Status"),
                alt.Tooltip("Jumlah:Q", title="Jumlah", format=","),
            ],
        )
        .properties(
            height=250,
            title="Proporsi Total Status Ruangan (20.560 Observasi)",
        )
    )
    return terapkan_tema_grafik(grafik)

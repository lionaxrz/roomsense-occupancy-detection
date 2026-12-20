"""Modul grafik Altair bertema editorial gelap untuk aplikasi ROOMSENSE.

Seluruh fungsi menghasilkan visualisasi interaktif berbahasa Indonesia
dengan judul, label sumbu, satuan, auto-scale sumbu Y dinamis, serta
legenda yang tidak saling menimpa grafik.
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


def _hitung_domain_dinamis(seri: pd.Series, padding_rasio: float = 0.08) -> tuple[float, float]:
    """Menghitung rentang sumbu Y dinamis (auto-scale) mengikuti nilai aktual data."""
    nilai_min = float(seri.min())
    nilai_maks = float(seri.max())
    rentang = nilai_maks - nilai_min

    if rentang <= 0:
        margin = max(abs(nilai_min) * 0.05, 0.5)
    else:
        margin = rentang * padding_rasio

    batas_bawah = nilai_min - margin
    # Untuk besaran non-negatif (misal cahaya Lux), jangan turun di bawah 0
    if nilai_min >= 0 and batas_bawah < 0:
        batas_bawah = 0.0

    return batas_bawah, nilai_maks + margin


def terapkan_tema_grafik(grafik: alt.Chart) -> alt.Chart:
    """Mengatur warna latar, sumbu, grid, legenda, dan tipografi grafik."""
    return (
        grafik.configure(
            background=WARNA_LATAR,
            padding={"left": 14, "right": 14, "top": 14, "bottom": 16},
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
            direction="horizontal",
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
    """Menampilkan perubahan nilai sensor terhadap waktu dengan auto-scale sumbu Y."""
    # Kurangi kepadatan titik agar grafik tetap ringan dan mudah dibaca di browser
    langkah = max(1, len(df) // 650)
    data_sampel = df.iloc[::langkah].copy()

    # Gunakan auto-scale ketat agar fluktuasi kecil (mis. suhu 19–23 °C) terlihat jelas
    y_min, y_maks = _hitung_domain_dinamis(data_sampel[fitur], padding_rasio=0.08)
    format_y = ".4f" if fitur == "HumidityRatio" else (".1f" if fitur == "Temperature" else ".0f")

    dasar = alt.Chart(data_sampel).encode(
        x=alt.X("date:T", title="Waktu Pencatatan Dataset"),
        tooltip=[
            alt.Tooltip("date:T", title="Waktu", format="%Y-%m-%d %H:%M"),
            alt.Tooltip(
                f"{fitur}:Q",
                title=f"{fitur} ({satuan})",
                format=".5f" if fitur == "HumidityRatio" else ".2f",
            ),
            alt.Tooltip("Status_ID:N", title="Status Aktual"),
        ],
    )

    # Pasang y2 pada batas bawah dinamis agar area tidak menarik sumbu Y ke angka 0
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
    ).encode(
        y=alt.Y(
            f"{fitur}:Q",
            title=f"{fitur} ({satuan})",
            scale=alt.Scale(domain=[y_min, y_maks], nice=False, clamp=True),
            axis=alt.Axis(format=format_y),
        ),
        y2=alt.datum(y_min),
    )

    titik = dasar.mark_circle(size=20, opacity=0.72).encode(
        y=alt.Y(
            f"{fitur}:Q",
            scale=alt.Scale(domain=[y_min, y_maks], nice=False, clamp=True),
        ),
        color=alt.Color(
            "Status_ID:N",
            scale=alt.Scale(
                domain=["Tidak terisi", "Terisi"],
                range=[WARNA_KOSONG, WARNA_TERISI],
            ),
            legend=alt.Legend(title="Status Aktual", orient="top", direction="horizontal"),
        ),
    )

    grafik = (area + titik).properties(
        height=275,
        title=f"Dinamika {fitur} ({satuan}) terhadap Waktu (Auto-Scale)",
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
                legend=alt.Legend(title="Status Ruangan", orient="top", direction="horizontal"),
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
                legend=alt.Legend(title="Status Ruangan", orient="top", direction="horizontal"),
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
    """Menampilkan box plot distribusi nilai sensor dengan auto-scale sumbu Y."""
    y_min, y_maks = _hitung_domain_dinamis(data_latih[fitur], padding_rasio=0.06)
    format_y = ".4f" if fitur == "HumidityRatio" else (".1f" if fitur == "Temperature" else ".0f")

    grafik = (
        alt.Chart(data_latih)
        .mark_boxplot(extent="min-max", size=44)
        .encode(
            x=alt.X("Status_ID:N", title="Status Ruangan"),
            y=alt.Y(
                f"{fitur}:Q",
                title=f"{fitur} ({satuan})",
                scale=alt.Scale(domain=[y_min, y_maks], nice=False, clamp=True),
                axis=alt.Axis(format=format_y),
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
            height=290,
            title=f"Sebaran Nilai {fitur} per Status Ruangan (Data Latih · Auto-Scale)",
        )
    )
    return terapkan_tema_grafik(grafik)


def grafik_proporsi_prediksi(
    jumlah_terisi: int,
    jumlah_kosong: int,
) -> alt.Chart:
    """Menampilkan diagram donat proporsi kelas dengan legenda di bawah agar tidak menimpa."""
    data_jumlah = pd.DataFrame(
        [
            {"Status": "Terisi (1)", "Jumlah": jumlah_terisi},
            {"Status": "Tidak terisi (0)", "Jumlah": jumlah_kosong},
        ]
    )

    grafik = (
        alt.Chart(data_jumlah)
        .mark_arc(
            innerRadius=52,
            outerRadius=86,
            stroke="#101D30",
            strokeWidth=2,
        )
        .encode(
            theta=alt.Theta("Jumlah:Q"),
            color=alt.Color(
                "Status:N",
                scale=alt.Scale(
                    domain=["Tidak terisi (0)", "Terisi (1)"],
                    range=[WARNA_KOSONG, WARNA_TERISI],
                ),
                legend=alt.Legend(
                    title="Status Ruangan",
                    orient="bottom",
                    direction="horizontal",
                    titleAnchor="middle",
                    columns=2,
                    offset=14,
                ),
            ),
            tooltip=[
                alt.Tooltip("Status:N", title="Status"),
                alt.Tooltip("Jumlah:Q", title="Jumlah", format=","),
            ],
        )
        .properties(
            height=300,
            title="Proporsi Total Status Ruangan (20.560 Observasi)",
        )
    )
    return terapkan_tema_grafik(grafik)

"""Halaman Prediksi Kehadiran: formulir lima sensor, validasi input, dan output ML."""

from __future__ import annotations

from datetime import datetime, timezone

import pandas as pd
import streamlit as st

from src.ml_engine import (
    BATAS_FISIKA_SENSOR,
    FITUR_SENSOR,
    INFORMASI_SENSOR,
    buat_penjelasan_prediksi,
    format_desimal_id,
    hitung_rasio_kelembapan,
    muat_dataset,
    muat_model,
    prediksi_status_ruangan,
    validasi_masukan_sensor,
)
from src.styles import render_html, tampilkan_header_halaman, tampilkan_pemisah_dekoratif


def _ambil_sampel_nyata() -> dict[str, dict[str, float]]:
    """Mengambil tiga contoh pembacaan nyata dari berkas Test 2 sebagai preset uji."""
    df_uji2 = muat_dataset()["Test 2"]
    baris_terisi = df_uji2[df_uji2["Occupancy"] == 1]
    baris_kosong = df_uji2[(df_uji2["Occupancy"] == 0) & (df_uji2["Light"] == 0)]
    baris_transisi = df_uji2[
        (df_uji2["Occupancy"] == 0) & (df_uji2["CO2"] > 650) & (df_uji2["Light"] < 200)
    ]

    sampel_terisi = baris_terisi.iloc[len(baris_terisi) // 2]
    sampel_kosong = baris_kosong.iloc[len(baris_kosong) // 2]
    sampel_transisi = baris_transisi.iloc[0] if len(baris_transisi) > 0 else baris_kosong.iloc[0]

    return {
        "Ruang Kerja Aktif (Sampel Nyata Terisi)": {f: float(sampel_terisi[f]) for f in FITUR_SENSOR},
        "Ruang Malam Kosong (Sampel Nyata Tidak terisi)": {
            f: float(sampel_kosong[f]) for f in FITUR_SENSOR
        },
        "Fase Transisi CO₂ Sisa (Sampel Nyata Test 2)": {
            f: float(sampel_transisi[f]) for f in FITUR_SENSOR
        },
    }


def _sinkronkan_input_ke_widget(nilai_sensor: dict[str, float]) -> None:
    """Menyalin nilai preset ke state masing-masing kolom input teks."""
    st.session_state["input_Temperature"] = f"{nilai_sensor['Temperature']:.2f}"
    st.session_state["input_Humidity"] = f"{nilai_sensor['Humidity']:.2f}"
    st.session_state["input_Light"] = f"{nilai_sensor['Light']:.2f}"
    st.session_state["input_CO2"] = f"{nilai_sensor['CO2']:.2f}"
    st.session_state["input_HumidityRatio"] = f"{nilai_sensor['HumidityRatio']:.6f}"


def _saat_preset_berubah() -> None:
    """Callback otomatis saat dropdown sampel berubah agar nilai form langsung sinkron."""
    nama_preset = st.session_state.get("preset_sampel_pilihan")
    sampel_preset = _ambil_sampel_nyata()
    if nama_preset in sampel_preset:
        _sinkronkan_input_ke_widget(sampel_preset[nama_preset])


def tampilkan_prediksi() -> None:
    """Menampilkan alur input → validasi → model → output prediksi kehadiran ruangan."""
    tampilkan_header_halaman(
        "Bagian III · Prediksi Kehadiran",
        "Prediksi Kehadiran Penghuni Ruangan",
        "Masukkan lima nilai sensor lingkungan untuk mendeteksi apakah ruangan sedang terisi atau tidak terisi.",
    )

    paket_model = muat_model()
    rentang_latih = paket_model["rentang"]
    sampel_preset = _ambil_sampel_nyata()
    daftar_nama_preset = list(sampel_preset.keys())

    # Tampilkan informasi eksplisit Input -> Proses -> Output beserta petunjuk & batas
    st.markdown(
        """
        <div class="rs-parchment-note" style="margin-bottom: 1.1rem; font-size: 0.9rem;">
            <strong>Spesifikasi Input, Proses, dan Output Prediksi:</strong><br/>
            • <strong>Input (X — 5 Sensor):</strong> <code>Temperature</code> (°C), <code>Humidity</code> (%),
            <code>Light</code> (Lux), <code>CO2</code> (ppm), dan <code>HumidityRatio</code> (kg/kg).
            Catatan: <em>HumidityRatio</em> berbeda dari kelembapan relatif (<em>Humidity</em>).<br/>
            • <strong>Proses:</strong> Pemeriksaan kelengkapan &amp; batas fisik input → penyusunan
            <code>DataFrame</code> sesuai urutan fitur latih → inferensi <code>RandomForestClassifier</code>.<br/>
            • <strong>Output (y — Target Occupancy):</strong> Kelas <code>1</code> = <strong>Terisi</strong> (ada penghuni)
            atau kelas <code>0</code> = <strong>Tidak terisi</strong> (tidak ada penghuni), disertai probabilitas prediksi.<br/>
            • <strong>Petunjuk &amp; Batas:</strong> Gunakan titik atau koma untuk desimal; jangan mengosongkan kolom.
            Input di luar rentang latih tetap dihitung namun akan diberi <strong>peringatan ekstrapolasi</strong>.
            Model hanya valid untuk konteks ruang kantor serupa periode dataset (2–18 Feb 2015).
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Siapkan nilai awal untuk pilihan sampel dan setiap kotak input pada kunjungan pertama
    if "preset_sampel_pilihan" not in st.session_state:
        st.session_state["preset_sampel_pilihan"] = daftar_nama_preset[0]
    if "input_Temperature" not in st.session_state:
        _sinkronkan_input_ke_widget(sampel_preset[daftar_nama_preset[0]])

    # Pilih sampel otomatis langsung mengisi form lewat on_change (tanpa tombol Terapkan)
    st.markdown("#### 1. Pilih Sampel Nyata dari Test 2 (Otomatis Mengisi Formulir)")
    kolom_preset, kolom_kosongkan = st.columns([3.0, 1.0], gap="small")
    with kolom_preset:
        st.selectbox(
            "Pilih contoh pembacaan sensor nyata",
            options=daftar_nama_preset,
            key="preset_sampel_pilihan",
            on_change=_saat_preset_berubah,
            label_visibility="collapsed",
        )
    with kolom_kosongkan:
        if st.button("Kosongkan Input", type="secondary", width="stretch"):
            for fitur in FITUR_SENSOR:
                st.session_state[f"input_{fitur}"] = ""
            st.rerun()

    st.caption(
        "Nilai di dalam formulir otomatis diperbarui setiap kali Anda mengganti pilihan sampel di atas."
    )

    st.markdown("<div style='height: 0.45rem;'></div>", unsafe_allow_html=True)

    kolom_form, kolom_hasil = st.columns([1.05, 1.0], gap="large")

    with kolom_form:
        st.markdown("#### 2. Formulir Lima Sensor Lingkungan")
        hitung_hr_otomatis = st.checkbox(
            "Hitung otomatis HumidityRatio dari Temperature & Humidity (Persamaan Buck 1981)",
            value=True,
            help="Pada dataset UCI, HumidityRatio diturunkan dari suhu dan kelembapan relatif. Nonaktifkan untuk memasukkan nilainya secara manual.",
        )

        with st.form("form_prediksi_hunian", clear_on_submit=False):
            c_kiri, c_kanan = st.columns(2, gap="medium")
            with c_kiri:
                teks_suhu = st.text_input(
                    f"Temperature / Suhu ({INFORMASI_SENSOR['Temperature']['unit']})",
                    key="input_Temperature",
                    placeholder="Contoh: 21.50",
                    help=(
                        f"Rentang latih: {format_desimal_id(rentang_latih['Temperature'][0], 2)}–"
                        f"{format_desimal_id(rentang_latih['Temperature'][1], 2)} °C | "
                        f"Batas wajar: {BATAS_FISIKA_SENSOR['Temperature'][0]}–{BATAS_FISIKA_SENSOR['Temperature'][1]} °C"
                    ),
                )
                teks_cahaya = st.text_input(
                    f"Light / Cahaya ({INFORMASI_SENSOR['Light']['unit']})",
                    key="input_Light",
                    placeholder="Contoh: 430.00",
                    help=(
                        f"Rentang latih: {format_desimal_id(rentang_latih['Light'][0], 1)}–"
                        f"{format_desimal_id(rentang_latih['Light'][1], 1)} Lux | "
                        f"Batas wajar: {BATAS_FISIKA_SENSOR['Light'][0]}–{BATAS_FISIKA_SENSOR['Light'][1]} Lux"
                    ),
                )

            with c_kanan:
                teks_kelembapan = st.text_input(
                    f"Humidity / Kelembapan Relatif ({INFORMASI_SENSOR['Humidity']['unit']})",
                    key="input_Humidity",
                    placeholder="Contoh: 27.50",
                    help=(
                        f"Rentang latih: {format_desimal_id(rentang_latih['Humidity'][0], 2)}–"
                        f"{format_desimal_id(rentang_latih['Humidity'][1], 2)} % | "
                        f"Batas wajar: {BATAS_FISIKA_SENSOR['Humidity'][0]}–{BATAS_FISIKA_SENSOR['Humidity'][1]} %"
                    ),
                )
                teks_co2 = st.text_input(
                    f"CO2 / Karbon Dioksida ({INFORMASI_SENSOR['CO2']['unit']})",
                    key="input_CO2",
                    placeholder="Contoh: 750.00",
                    help=(
                        f"Rentang latih: {format_desimal_id(rentang_latih['CO2'][0], 1)}–"
                        f"{format_desimal_id(rentang_latih['CO2'][1], 1)} ppm | "
                        f"Batas wajar: {BATAS_FISIKA_SENSOR['CO2'][0]}–{BATAS_FISIKA_SENSOR['CO2'][1]} ppm"
                    ),
                )

            if hitung_hr_otomatis:
                st.caption(
                    "HumidityRatio (kg/kg) akan dihitung otomatis saat tombol prediksi ditekan "
                    "dari nilai Temperature dan Humidity yang valid."
                )
                teks_hr = None
            else:
                teks_hr = st.text_input(
                    f"HumidityRatio / Rasio Kelembapan ({INFORMASI_SENSOR['HumidityRatio']['unit']})",
                    key="input_HumidityRatio",
                    placeholder="Contoh: 0.004250",
                    help=(
                        f"Rentang latih: {format_desimal_id(rentang_latih['HumidityRatio'][0], 6)}–"
                        f"{format_desimal_id(rentang_latih['HumidityRatio'][1], 6)} kg/kg | "
                        f"Batas wajar: {BATAS_FISIKA_SENSOR['HumidityRatio'][0]}–{BATAS_FISIKA_SENSOR['HumidityRatio'][1]}"
                    ),
                )

            tombol_prediksi = st.form_submit_button(
                "Prediksi Status Ruangan",
                width="stretch",
            )

    with kolom_hasil:
        st.markdown("#### 3. Hasil Prediksi (Input & Output)")

        # Sesuai panduan: prediksi dan penampilan hasil berada dalam blok tombol yang sama
        if tombol_prediksi:
            masukan_mentah = {
                "Temperature": teks_suhu,
                "Humidity": teks_kelembapan,
                "Light": teks_cahaya,
                "CO2": teks_co2,
                "HumidityRatio": teks_hr,
            }

            # Jika mode otomatis aktif, hitung HumidityRatio bila suhu dan kelembapan sah
            if hitung_hr_otomatis:
                try:
                    suhu_angka = float(str(teks_suhu).strip().replace(",", "."))
                    lembap_angka = float(str(teks_kelembapan).strip().replace(",", "."))
                    if -10.0 <= suhu_angka <= 60.0 and 0.0 <= lembap_angka <= 100.0:
                        masukan_mentah["HumidityRatio"] = hitung_rasio_kelembapan(
                            suhu_angka, lembap_angka
                        )
                    else:
                        masukan_mentah["HumidityRatio"] = 0.004
                except (TypeError, ValueError):
                    masukan_mentah["HumidityRatio"] = 0.004

            nilai_bersih, daftar_error, daftar_peringatan = validasi_masukan_sensor(
                masukan_mentah,
                rentang_latih,
            )

            if daftar_error:
                st.error(
                    "**Input tidak dapat diproses.** Perbaiki data berikut lalu tekan tombol prediksi kembali:\n\n"
                    + "\n".join(f"- {pesan}" for pesan in daftar_error)
                )
            else:
                if daftar_peringatan:
                    st.warning(
                        "⚠️ **Peringatan: Input di Luar Rentang Data Latih**\n\n"
                        + "\n".join(f"- {pesan}" for pesan in daftar_peringatan)
                    )

                hasil = prediksi_status_ruangan(nilai_bersih)
                penjelasan = buat_penjelasan_prediksi(nilai_bersih, hasil["prediction"])
                # Gunakan zona waktu UTC secara eksplisit agar konsisten antara lokal & Cloud
                waktu_prediksi = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")

                # Simpan ke riwayat sesi pengguna (data terbaru di urutan pertama)
                st.session_state["history"].insert(
                    0,
                    {
                        "Waktu": waktu_prediksi,
                        "Temperature": nilai_bersih["Temperature"],
                        "Humidity": nilai_bersih["Humidity"],
                        "Light": nilai_bersih["Light"],
                        "CO2": nilai_bersih["CO2"],
                        "HumidityRatio": nilai_bersih["HumidityRatio"],
                        "Kelas": hasil["prediction"],
                        "Hasil": hasil["label"],
                        "Hasil_ID": hasil["label_id"],
                        "Prob_Occupied": hasil["prob_occupied"],
                        "Prob_Unoccupied": hasil["prob_unoccupied"],
                        "Inputs": nilai_bersih,
                    },
                )

                # Langsung perbarui angka Riwayat Sesi di sidebar tanpa menunggu pindah halaman
                placeholder_sb = st.session_state.get("sidebar_riwayat_ph")
                if placeholder_sb is not None:
                    html_sb = (
                        '<div style="margin-top: 1.5rem; padding-top: 0.9rem; border-top: 1px solid rgba(198,167,123,0.22); font-size: 0.78rem; color: #B0A490; line-height: 1.65;">'
                        '<span style="color:#C6A77B;">✦ Model Aktif:</span> Random Forest (300 pohon)<br/>'
                        '<span style="color:#C6A77B;">✦ Input:</span> 5 Sensor Lingkungan<br/>'
                        '<span style="color:#C6A77B;">✦ Output:</span> Terisi (1) / Tidak terisi (0)<br/>'
                        f'<span style="color:#C6A77B;">✦ Riwayat Sesi:</span> {len(st.session_state["history"])} prediksi'
                        '</div>'
                    )
                    placeholder_sb.markdown(html_sb, unsafe_allow_html=True)

                adalah_terisi = hasil["prediction"] == 1
                kelas_badge = "rs-badge-occupied" if adalah_terisi else "rs-badge-unoccupied"
                warna_aksen = "#7EB693" if adalah_terisi else "#C48272"
                label_utama = (
                    "TERISI (1) · ADA PENGHUNI"
                    if adalah_terisi
                    else "TIDAK TERISI (0) · RUANGAN KOSONG"
                )

                persen_terisi = (hasil["prob_occupied"] or 0.0) * 100
                persen_kosong = (hasil["prob_unoccupied"] or 0.0) * 100

                st.success(f"Hasil prediksi: {hasil['label_id']} (kelas {hasil['prediction']})")

                render_html(
                    f"""
                    <div class="rs-folio-card" style="height:auto; border-color: {warna_aksen}; box-shadow: 0 0 28px rgba(198,167,123,0.14);">
                        <div class="rs-folio-label">Output Prediksi · {waktu_prediksi}</div>
                        <div style="margin: 0.45rem 0 0.7rem 0;">
                            <span class="rs-badge {kelas_badge}">{hasil['label_id']} (Kode {hasil['prediction']})</span>
                        </div>
                        <div class="rs-folio-value" style="font-size: 1.7rem; color: {warna_aksen};">
                            {label_utama}
                        </div>
                        <div class="rs-folio-sub" style="margin-top: 0.8rem;">
                            <div style="display:flex; justify-content:space-between; margin-bottom:0.35rem;">
                                <span>Probabilitas <strong>Terisi (1)</strong></span>
                                <span class="rs-mono" style="color:#A8DBBA;">{format_desimal_id(persen_terisi, 2)}%</span>
                            </div>
                            <div style="height:8px; background:#0D1829; border-radius:999px; overflow:hidden; border:1px solid rgba(198,167,123,0.25); margin-bottom:0.7rem;">
                                <div style="width:{persen_terisi:.2f}%; height:100%; background:#7EB693;"></div>
                            </div>
                            <div style="display:flex; justify-content:space-between; margin-bottom:0.35rem;">
                                <span>Probabilitas <strong>Tidak terisi (0)</strong></span>
                                <span class="rs-mono" style="color:#E7B2A5;">{format_desimal_id(persen_kosong, 2)}%</span>
                            </div>
                            <div style="height:8px; background:#0D1829; border-radius:999px; overflow:hidden; border:1px solid rgba(198,167,123,0.25);">
                                <div style="width:{persen_kosong:.2f}%; height:100%; background:#C48272;"></div>
                            </div>
                        </div>
                    </div>
                    """
                )

                st.caption(
                    "💾 Hasil prediksi hanya tersimpan sementara pada sesi browser ini dan akan hilang "
                    "jika halaman di-refresh. Unduh cadangannya melalui menu **IV · Riwayat Prediksi**."
                )

                st.markdown("##### Ringkasan Input yang Diprediksi")
                tabel_input = pd.DataFrame(
                    [
                        {
                            "Fitur (X)": fitur,
                            "Arti": INFORMASI_SENSOR[fitur]["indo"],
                            "Nilai Input": format_desimal_id(
                                nilai_bersih[fitur],
                                6 if fitur == "HumidityRatio" else (1 if fitur in ("Light", "CO2") else 2),
                            ),
                            "Satuan": INFORMASI_SENSOR[fitur]["unit"],
                        }
                        for fitur in FITUR_SENSOR
                    ]
                )
                st.dataframe(tabel_input, width="stretch", hide_index=True)

                tampilkan_pemisah_dekoratif("✦")

                daftar_poin = "".join(
                    f"<li style='margin-bottom:0.38rem;'>{alasan}</li>"
                    for alasan in penjelasan
                )
                st.markdown(
                    f"""
                    <div class="rs-parchment-note">
                        <div class="rs-folio-label" style="margin-bottom:0.45rem;">Interpretasi Singkat</div>
                        <ul style="margin:0; padding-left:1.2rem; font-size:0.89rem;">
                            {daftar_poin}
                        </ul>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
        else:
            st.markdown(
                """
                <div class="rs-folio-card" style="height:auto; padding: 2rem; text-align: center;">
                    <div class="rs-folio-label">Menunggu Input Pengguna</div>
                    <div class="rs-folio-value" style="font-size: 1.55rem; margin: 0.55rem 0;">
                        Belum Ada Prediksi Dijalankan
                    </div>
                    <div class="rs-folio-sub">
                        Isi lima nilai sensor di sebelah kiri lalu tekan tombol
                        <strong>Prediksi Status Ruangan</strong> untuk menampilkan ringkasan input,
                        status prediksi (<code>Terisi</code> / <code>Tidak terisi</code>), serta probabilitasnya.
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

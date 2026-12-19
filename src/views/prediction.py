"""Halaman Prediksi Kehadiran: formulir lima sensor, validasi input, dan output ML."""

from __future__ import annotations

from datetime import datetime

import pandas as pd
import streamlit as st

from src.ml_engine import (
    BATAS_FISIKA_SENSOR,
    FITUR_SENSOR,
    INFORMASI_SENSOR,
    buat_penjelasan_prediksi,
    hitung_rasio_kelembapan,
    muat_dataset,
    muat_model,
    prediksi_status_ruangan,
    validasi_masukan_sensor,
)
from src.styles import tampilkan_header_halaman, tampilkan_pemisah_dekoratif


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
            Model hanya valid untuk konteks ruang kantor serupa periode dataset (2–18 Feb 2015).
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Siapkan nilai awal untuk setiap kotak input pada kunjungan pertama
    if "input_Temperature" not in st.session_state:
        _sinkronkan_input_ke_widget(next(iter(sampel_preset.values())))

    # Baris tombol untuk memuat sampel nyata atau mengosongkan form (uji validasi)
    st.markdown("#### 1. Muat Sampel Nyata dari Test 2 (Opsional)")
    kolom_preset, kolom_terapkan, kolom_kosongkan = st.columns([2.2, 0.9, 0.9], gap="small")
    with kolom_preset:
        preset_dipilih = st.selectbox(
            "Pilih contoh pembacaan sensor nyata",
            options=list(sampel_preset.keys()),
            label_visibility="collapsed",
        )
    with kolom_terapkan:
        if st.button("Terapkan Sampel", type="secondary", width="stretch"):
            _sinkronkan_input_ke_widget(sampel_preset[preset_dipilih])
            st.rerun()
    with kolom_kosongkan:
        if st.button("Kosongkan Input", type="secondary", width="stretch"):
            for fitur in FITUR_SENSOR:
                st.session_state[f"input_{fitur}"] = ""
            st.rerun()

    st.markdown("<div style='height: 0.5rem;'></div>", unsafe_allow_html=True)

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
                        f"Rentang latih: {rentang_latih['Temperature'][0]:.2f}–"
                        f"{rentang_latih['Temperature'][1]:.2f} °C | "
                        f"Batas wajar: {BATAS_FISIKA_SENSOR['Temperature'][0]}–{BATAS_FISIKA_SENSOR['Temperature'][1]} °C"
                    ),
                )
                teks_cahaya = st.text_input(
                    f"Light / Cahaya ({INFORMASI_SENSOR['Light']['unit']})",
                    key="input_Light",
                    placeholder="Contoh: 430.00",
                    help=(
                        f"Rentang latih: {rentang_latih['Light'][0]:.2f}–"
                        f"{rentang_latih['Light'][1]:.2f} Lux | "
                        f"Batas wajar: {BATAS_FISIKA_SENSOR['Light'][0]}–{BATAS_FISIKA_SENSOR['Light'][1]} Lux"
                    ),
                )

            with c_kanan:
                teks_kelembapan = st.text_input(
                    f"Humidity / Kelembapan Relatif ({INFORMASI_SENSOR['Humidity']['unit']})",
                    key="input_Humidity",
                    placeholder="Contoh: 27.50",
                    help=(
                        f"Rentang latih: {rentang_latih['Humidity'][0]:.2f}–"
                        f"{rentang_latih['Humidity'][1]:.2f} % | "
                        f"Batas wajar: {BATAS_FISIKA_SENSOR['Humidity'][0]}–{BATAS_FISIKA_SENSOR['Humidity'][1]} %"
                    ),
                )
                teks_co2 = st.text_input(
                    f"CO2 / Karbon Dioksida ({INFORMASI_SENSOR['CO2']['unit']})",
                    key="input_CO2",
                    placeholder="Contoh: 750.00",
                    help=(
                        f"Rentang latih: {rentang_latih['CO2'][0]:.2f}–"
                        f"{rentang_latih['CO2'][1]:.2f} ppm | "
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
                        f"Rentang latih: {rentang_latih['HumidityRatio'][0]:.6f}–"
                        f"{rentang_latih['HumidityRatio'][1]:.6f} kg/kg | "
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
                        "**Catatan ekstrapolasi rentang latih:**\n\n"
                        + "\n".join(f"- {pesan}" for pesan in daftar_peringatan)
                    )

                hasil = prediksi_status_ruangan(nilai_bersih)
                penjelasan = buat_penjelasan_prediksi(nilai_bersih, hasil["prediction"])
                waktu_prediksi = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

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

                st.markdown(
                    f"""
                    <div class="rs-folio-card" style="border-color: {warna_aksen}; box-shadow: 0 0 28px rgba(198,167,123,0.14);">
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
                                <span class="rs-mono" style="color:#A8DBBA;">{persen_terisi:.2f}%</span>
                            </div>
                            <div style="height:8px; background:#0D1829; border-radius:999px; overflow:hidden; border:1px solid rgba(198,167,123,0.25); margin-bottom:0.7rem;">
                                <div style="width:{persen_terisi:.2f}%; height:100%; background:#7EB693;"></div>
                            </div>
                            <div style="display:flex; justify-content:space-between; margin-bottom:0.35rem;">
                                <span>Probabilitas <strong>Tidak terisi (0)</strong></span>
                                <span class="rs-mono" style="color:#E7B2A5;">{persen_kosong:.2f}%</span>
                            </div>
                            <div style="height:8px; background:#0D1829; border-radius:999px; overflow:hidden; border:1px solid rgba(198,167,123,0.25);">
                                <div style="width:{persen_kosong:.2f}%; height:100%; background:#C48272;"></div>
                            </div>
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

                st.markdown("##### Ringkasan Input yang Diprediksi")
                tabel_input = pd.DataFrame(
                    [
                        {
                            "Fitur (X)": fitur,
                            "Arti": INFORMASI_SENSOR[fitur]["indo"],
                            "Nilai Input": INFORMASI_SENSOR[fitur]["fmt"].format(
                                nilai_bersih[fitur]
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
                <div class="rs-folio-card" style="padding: 2rem; text-align: center;">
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

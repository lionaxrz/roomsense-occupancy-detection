"""Halaman Dataset & Metodologi: identitas UCI 357, kamus data, audit, dan alur ML."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from src.ml_engine import ambil_ringkasan_dataset, muat_model
from src.styles import tampilkan_header_halaman, tampilkan_pemisah_dekoratif


def tampilkan_tentang_dataset() -> None:
    """Menampilkan dokumentasi dataset asli, kamus fitur, hasil audit, dan metadata model."""
    tampilkan_header_halaman(
        "Bagian VI · Dataset & Metodologi",
        "Tentang Dataset & Metodologi",
        "Dokumentasi sumber Occupancy Detection (UCI ID 357), kamus fitur input dan output, audit kualitas data, serta lingkungan model.",
    )

    ringkasan = ambil_ringkasan_dataset()
    paket_model = muat_model()
    meta = paket_model.get("metadata", {})

    k1, k2 = st.columns([1.15, 1.0], gap="large")
    with k1:
        st.markdown(
            """
            <div class="rs-folio-card">
                <div class="rs-folio-label">Identitas Dataset (Tidak Diubah)</div>
                <div class="rs-folio-value" style="font-size: 1.55rem;">Occupancy Detection (UCI ID 357)</div>
                <div class="rs-folio-sub" style="line-height: 1.7; margin-top: 0.6rem;">
                    • <strong>Sumber:</strong> UCI Machine Learning Repository (Luis Candanedo, CC BY 4.0)<br/>
                    • <strong>Total Observasi:</strong> <strong>20.560 baris</strong> (8.143 + 2.665 + 9.752)<br/>
                    • <strong>Pembagian Bawaan (Tanpa Split Acak):</strong><br/>
                      &nbsp;&nbsp;– <code>datatraining.txt</code>: 8.143 baris (4–10 Feb 2015 · latih &amp; CV)<br/>
                      &nbsp;&nbsp;– <code>datatest.txt</code> (Test 1): 2.665 baris (2–4 Feb 2015 · sebelum latih)<br/>
                      &nbsp;&nbsp;– <code>datatest2.txt</code> (Test 2): 9.752 baris (11–18 Feb 2015 · sesudah latih)<br/>
                    • <strong>Unit Observasi:</strong> Pembacaan sensor ruang kantor per menit.<br/>
                    • <strong>Jenis Tugas:</strong> Klasifikasi biner (<code>0</code> = Tidak terisi, <code>1</code> = Terisi).
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with k2:
        info_env = (
            f"Python <code>{meta.get('python_version', '3.13.x')}</code> · "
            f"scikit-learn <code>{meta.get('scikit_learn_version', '-')}</code> · "
            f"joblib <code>{meta.get('joblib_version', '-')}</code>"
            if meta
            else "Sesuai berkas <code>requirements.txt</code>"
        )
        st.markdown(
            f"""
            <div class="rs-folio-card">
                <div class="rs-folio-label">Metodologi &amp; Lingkungan Model</div>
                <div class="rs-folio-value" style="font-size: 1.55rem;">Random Forest (Final Terkunci)</div>
                <div class="rs-folio-sub" style="line-height: 1.7; margin-top: 0.6rem;">
                    • <strong>Validasi:</strong> <code>TimeSeriesSplit(n_splits=5)</code> pada <code>datatraining.txt</code><br/>
                    • <strong>Tiga Algoritma Dibandingkan:</strong> Logistic Regression (+ StandardScaler),
                      Decision Tree, dan Random Forest.<br/>
                    • <strong>Optimasi:</strong> <code>GridSearchCV</code> pada data latih dengan metrik utama
                      <strong>F1 kelas Terisi (1)</strong>.<br/>
                    • <strong>Parameter Final:</strong> <code>n_estimators=300</code>,
                      <code>max_depth=5</code>, <code>min_samples_leaf=5</code>, <code>random_state=42</code>.<br/>
                    • <strong>Pencegahan Leakage:</strong> Kolom <code>date</code> dikeluarkan dari <code>X</code>
                      dan scaler (untuk Logistic Regression) dipasang di dalam <code>Pipeline</code>.<br/>
                    • <strong>Lingkungan Pembuat Model:</strong> {info_env}
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    tampilkan_pemisah_dekoratif("✦")

    st.markdown("#### Kamus Data (Input X, Target y, dan Kolom Waktu)")
    kamus_data = pd.DataFrame(
        [
            {
                "Kolom": "date",
                "Tipe": "datetime64",
                "Satuan / Nilai": "YYYY-MM-DD HH:MM:SS",
                "Peran": "Waktu",
                "Keputusan": "Dikeluarkan dari X (hanya untuk pengurutan kronologis)",
            },
            {
                "Kolom": "Temperature",
                "Tipe": "float64",
                "Satuan / Nilai": "°C (19,00–23,18 latih)",
                "Peran": "Input (X)",
                "Keputusan": "Digunakan",
            },
            {
                "Kolom": "Humidity",
                "Tipe": "float64",
                "Satuan / Nilai": "% (16,75–39,12 latih)",
                "Peran": "Input (X)",
                "Keputusan": "Digunakan (kelembapan relatif)",
            },
            {
                "Kolom": "Light",
                "Tipe": "float64",
                "Satuan / Nilai": "Lux (0,00–1546,33 latih)",
                "Peran": "Input (X)",
                "Keputusan": "Digunakan",
            },
            {
                "Kolom": "CO2",
                "Tipe": "float64",
                "Satuan / Nilai": "ppm (412,75–2028,50 latih)",
                "Peran": "Input (X)",
                "Keputusan": "Digunakan",
            },
            {
                "Kolom": "HumidityRatio",
                "Tipe": "float64",
                "Satuan / Nilai": "kg/kg (0,00267–0,00648 latih)",
                "Peran": "Input turunan (X)",
                "Keputusan": "Digunakan (berbeda dari kelembapan relatif)",
            },
            {
                "Kolom": "Occupancy",
                "Tipe": "int64",
                "Satuan / Nilai": "0 = Tidak terisi, 1 = Terisi",
                "Peran": "Output / Target (y)",
                "Keputusan": "Label klasifikasi biner",
            },
        ]
    )
    st.dataframe(kamus_data, width="stretch", hide_index=True)
    st.caption(
        "Tip: Jika ada kolom tersembunyi (Hide column), arahkan kursor ke pojok kanan atas tabel lalu klik ikon **Show/hide columns** untuk menampilkannya kembali."
    )

    st.markdown("#### Ringkasan Berkas Data Terpasang")
    st.dataframe(ringkasan["split_table"], width="stretch", hide_index=True)

    st.markdown(
        """
        <div class="rs-parchment-note" style="margin-top: 0.9rem;">
            <strong>Ringkasan Audit Kualitas Data &amp; Batas Klaim:</strong><br/>
            • Ketiga berkas memiliki <strong>0 nilai hilang</strong>, <strong>0 duplikat baris penuh</strong>,
            dan tidak ada perubahan/penghapusan baris pada berkas dataset asli.<br/>
            • Hasil evaluasi hanya berlaku pada konteks ruangan kantor, perangkat sensor, serta periode waktu
            dataset UCI 357 (2–18 Feb 2015). Penggunaan pada ruangan atau jenis lampu berbeda memerlukan kalibrasi ulang.
        </div>
        """,
        unsafe_allow_html=True,
    )

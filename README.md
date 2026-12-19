# ROOMSENSE — Aplikasi Deteksi Kehadiran Penghuni Ruangan Berdasarkan Sensor Lingkungan

Proyek Ujian Akhir Semester (UAS) Final Project Machine Learning (**Kelompok 7 — Kelas Nagoya**).

## Identitas Kelompok
 1. Ricky Martin (250210001)
 2. Ihsan Riyanda Julio (250210056)
 3. Andi (250210009)
 4. Onesimus Zebua (250210099)
 5. Arya Satya Lie (250210072)
 
- **Tautan Aplikasi Online (Streamlit Cloud):** `[https://roomsense-nagoya7.streamlit.app/]`
- **Tautan Repository GitHub:** `[https://github.com/lionaxrz/roomsense-occupancy-detection]`

## Deskripsi Proyek
ROOMSENSE adalah aplikasi web berbasis Streamlit untuk **klasifikasi biner** kehadiran penghuni ruangan tanpa kamera menggunakan lima pembacaan sensor lingkungan.

### Alur Input → Proses → Output
| Tahap | Penjelasan |
| --- | --- |
| **Input (Fitur `X`)** | 5 sensor lingkungan: `Temperature` (°C), `Humidity` (%), `Light` (Lux), `CO2` (ppm), dan `HumidityRatio` (kg/kg). Kolom `date` hanya untuk pengurutan kronologis dan dikeluarkan dari `X`. |
| **Proses** | Validasi kelengkapan dan batas fisik input → pembentukan `DataFrame` dengan urutan kolom pelatihan → inferensi pipeline `RandomForestClassifier` (`model/model_final.joblib`). |
| **Output (Target `y: Occupancy`)** | Status kehadiran: **`0` = Tidak terisi** (tidak ada penghuni) atau **`1` = Terisi** (ada penghuni), dilengkapi probabilitas prediksi kedua kelas. |

## Dataset
- **Nama:** Occupancy Detection (UCI Machine Learning Repository, ID 357 — Luis Candanedo, CC BY 4.0)
- **Berkas asli (tidak diubah):**
  - `data/datatraining.txt` — 8.143 baris (4–10 Feb 2015) untuk pelatihan dan validasi silang berurutan (`TimeSeriesSplit`).
  - `data/datatest.txt` (Test 1) — 2.665 baris (2–4 Feb 2015, periode sebelum pelatihan) untuk uji terpisah.
  - `data/datatest2.txt` (Test 2) — 9.752 baris (11–18 Feb 2015, periode sesudah pelatihan) untuk uji terpisah.
- **Total:** 20.560 observasi.

## Algoritma dan Model Final
- **Tiga algoritma dibandingkan** dengan `TimeSeriesSplit(n_splits=5)` pada `datatraining.txt`:
  1. `LogisticRegression` (dengan `StandardScaler` di dalam `Pipeline`)
  2. `DecisionTreeClassifier`
  3. `RandomForestClassifier`
- **Optimasi:** `GridSearchCV` pada data latih dengan metrik utama **F1 kelas Terisi (`1`)**.
- **Model final terkunci:** `RandomForestClassifier(n_estimators=300, max_depth=5, min_samples_leaf=5, random_state=42)` disimpan ke `model/model_final.joblib` beserta daftar fitur, arti label, satuan, rentang latih, metrik, dan metadata versi pustaka.

## Lingkungan dan Versi Pustaka
- **Python:** `3.13.7` (jangan menuliskan versi Python di dalam `requirements.txt`)
- `streamlit==1.68.0`
- `scikit-learn==1.10.0`
- `pandas==3.1.2`
- `numpy==2.5.5`
- `scipy==1.18.1`
- `joblib==1.6.0`
- `altair==6.4.0`

## Cara Menjalankan di Komputer Lokal
Buka Command Prompt (CMD) di dalam folder proyek:

```bat
py -3.13 -m venv .venv
.venv\Scripts\activate.bat
python -m pip install -r requirements.txt
python -m streamlit run app.py --server.address=127.0.0.1
```

Buka alamat `http://127.0.0.1:8501` di browser.

Untuk melatih ulang dan memperbarui `model/model_final.joblib`:

```bat
python train_model.py
```

## Batas Penggunaan
Model ini dilatih pada data ruang kantor periode 2–18 Februari 2015 dari dataset UCI 357. Hasil prediksi hanya mendukung skenario dan karakteristik sensor serupa; perubahan ruangan, sumber pencahayaan, atau ventilasi memerlukan pelatihan dan kalibrasi ulang.

## Tangkapan Layar
`[]`

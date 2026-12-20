"""Mesin data, validasi input, dan inferensi model ML untuk aplikasi ROOMSENSE.

Modul ini memisahkan logika pemuatan model, pemuatan dataset UCI 357 asli,
validasi nilai masukan sensor, perhitungan metrik evaluasi, dan penjelasan
hasil prediksi agar setiap halaman tampilan tetap bersih dan mudah dirawat.
"""

from __future__ import annotations

import base64
import math
from pathlib import Path
from typing import Any

import joblib
import numpy as np
import pandas as pd
import streamlit as st
from sklearn.metrics import (
    accuracy_score,
    average_precision_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)

# Jalur relatif berbasis lokasi berkas agar aman di lokal maupun cloud
DIREKTORI_UTAMA = Path(__file__).resolve().parent.parent
DIREKTORI_DATA = DIREKTORI_UTAMA / "data"
LOKASI_MODEL = DIREKTORI_UTAMA / "model" / "model_final.joblib"
DIREKTORI_ASSET = DIREKTORI_UTAMA / "assets"

# Urutan fitur sensor wajib sesuai pelatihan model
FITUR_SENSOR = [
    "Temperature",
    "Humidity",
    "Light",
    "CO2",
    "HumidityRatio",
]

# Kamus informasi lengkap untuk setiap fitur sensor
INFORMASI_SENSOR: dict[str, dict[str, str]] = {
    "Temperature": {
        "label": "Temperature",
        "indo": "Suhu Ruangan",
        "unit": "°C",
        "fmt": "{:.2f}",
        "desc": "Suhu udara di dalam ruangan dalam derajat Celsius.",
    },
    "Humidity": {
        "label": "Humidity",
        "indo": "Kelembapan Relatif",
        "unit": "%",
        "fmt": "{:.2f}",
        "desc": "Persentase kelembapan relatif udara ruangan.",
    },
    "Light": {
        "label": "Light",
        "indo": "Intensitas Cahaya",
        "unit": "Lux",
        "fmt": "{:.1f}",
        "desc": "Tingkat pencahayaan ruangan yang menjadi pembeda kuat keberadaan penghuni.",
    },
    "CO2": {
        "label": "CO₂",
        "indo": "Konsentrasi Karbon Dioksida",
        "unit": "ppm",
        "fmt": "{:.1f}",
        "desc": "Kadar gas karbon dioksida dalam satuan parts per million.",
    },
    "HumidityRatio": {
        "label": "Humidity Ratio",
        "indo": "Rasio Kelembapan",
        "unit": "kg/kg",
        "fmt": "{:.6f}",
        "desc": "Perbandingan massa uap air terhadap massa udara kering (berbeda dari kelembapan relatif).",
    },
}

# Batas kewajaran fisik untuk validasi input formulir pengguna
BATAS_FISIKA_SENSOR: dict[str, tuple[float, float]] = {
    "Temperature": (-10.0, 60.0),
    "Humidity": (0.0, 100.0),
    "Light": (0.0, 10000.0),
    "CO2": (200.0, 10000.0),
    "HumidityRatio": (0.0001, 0.1000),
}


def format_ribuan_id(angka: int | float) -> str:
    """Memformat bilangan bulat memakai titik sebagai pemisah ribuan (gaya Indonesia)."""
    return f"{int(round(angka)):,}".replace(",", ".")


def format_desimal_id(angka: float, desimal: int = 2) -> str:
    """Memformat angka desimal dengan pemisah ribuan titik dan desimal koma."""
    teks = f"{float(angka):,.{desimal}f}"
    return teks.replace(",", "X").replace(".", ",").replace("X", ".")


def hitung_rasio_kelembapan(suhu_c: float, kelembapan: float) -> float:
    """Menghitung rasio kelembapan udara (kg/kg) dengan persamaan Buck (1981)."""
    tekanan_uap_jenuh = 6.1121 * np.exp(
        (18.678 - suhu_c / 234.5) * (suhu_c / (257.14 + suhu_c))
    )
    tekanan_uap = (kelembapan / 100.0) * tekanan_uap_jenuh
    penyebut = max(1013.25 - tekanan_uap, 1e-6)
    return float(0.62198 * tekanan_uap / penyebut)


def validasi_masukan_sensor(
    masukan_mentah: dict[str, Any],
    rentang_latih: dict[str, tuple[float, float]],
) -> tuple[dict[str, float] | None, list[str], list[str]]:
    """Memeriksa kelengkapan, format numerik, dan kewajaran fisik input pengguna.

    Mengembalikan tuple berisi:
    - Dictionary nilai float bersih (None jika ditemukan error).
    - Daftar pesan kesalahan yang menghalangi prediksi.
    - Daftar peringatan jika nilai berada di luar rentang data latih.
    """
    nilai_bersih: dict[str, float] = {}
    daftar_error: list[str] = []
    daftar_peringatan: list[str] = []

    for fitur in FITUR_SENSOR:
        info = INFORMASI_SENSOR[fitur]
        satuan = info["unit"]
        nilai = masukan_mentah.get(fitur)

        # Tolak nilai kosong (None atau teks kosong)
        if nilai is None or (isinstance(nilai, str) and nilai.strip() == ""):
            daftar_error.append(
                f"Kolom **{fitur} ({info['indo']})** wajib diisi dan tidak boleh kosong."
            )
            continue

        # Konversi menjadi float dan tangani format teks yang tidak sah
        try:
            teks = str(nilai).strip().replace(",", ".") if isinstance(nilai, str) else nilai
            angka = float(teks)
        except (TypeError, ValueError):
            daftar_error.append(
                f"Kolom **{fitur} ({info['indo']})** harus berupa angka yang valid."
            )
            continue

        # Tolak nilai NaN atau tak hingga
        if not math.isfinite(angka):
            daftar_error.append(
                f"Kolom **{fitur} ({info['indo']})** tidak boleh bernilai NaN atau tak hingga."
            )
            continue

        # Periksa batas fisik yang masuk akal untuk sensor ruangan
        batas_min, batas_maks = BATAS_FISIKA_SENSOR[fitur]
        if angka < batas_min or angka > batas_maks:
            daftar_error.append(
                f"Nilai **{fitur}** ({angka}) berada di luar batas wajar "
                f"({batas_min}–{batas_maks} {satuan})."
            )
            continue

        # Beri peringatan lunak apabila nilai berada di luar rentang data latih
        if fitur in rentang_latih:
            min_latih, maks_latih = rentang_latih[fitur]
            if angka < min_latih or angka > maks_latih:
                desimal = 6 if fitur == "HumidityRatio" else (1 if fitur in ("Light", "CO2") else 2)
                daftar_peringatan.append(
                    f"**{fitur}** ({format_desimal_id(angka, desimal)} {satuan}) berada di luar rentang data latih "
                    f"({format_desimal_id(min_latih, desimal)}–{format_desimal_id(maks_latih, desimal)} {satuan}). "
                    "Random Forest tidak dapat mengekstrapolasi nilai di luar rentang yang dipelajari, "
                    "sehingga tingkat keyakinan/akurasi prediksi dapat menurun."
                )

        nilai_bersih[fitur] = angka

    if daftar_error:
        return None, daftar_error, daftar_peringatan

    return nilai_bersih, [], daftar_peringatan


@st.cache_resource
def muat_model() -> dict[str, Any]:
    """Memuat paket model Random Forest yang tersimpan pada model/model_final.joblib."""
    if not LOKASI_MODEL.exists():
        raise FileNotFoundError(
            f"Berkas model tidak ditemukan di {LOKASI_MODEL}. "
            "Jalankan train_model.py terlebih dahulu."
        )
    return joblib.load(LOKASI_MODEL)


@st.cache_data
def muat_dataset() -> dict[str, pd.DataFrame]:
    """Memuat ketiga berkas dataset UCI asli tanpa mengubah nilai aslinya."""
    pembagian_data = {
        "Training": pd.read_csv(DIREKTORI_DATA / "datatraining.txt"),
        "Test 1": pd.read_csv(DIREKTORI_DATA / "datatest.txt"),
        "Test 2": pd.read_csv(DIREKTORI_DATA / "datatest2.txt"),
    }

    for nama, df in pembagian_data.items():
        df["date"] = pd.to_datetime(df["date"])
        df["Split"] = nama
        df["Status"] = df["Occupancy"].map({0: "Unoccupied", 1: "Occupied"})
        df["Status_ID"] = df["Occupancy"].map({0: "Tidak terisi", 1: "Terisi"})

    return pembagian_data


@st.cache_data
def ambil_ringkasan_dataset() -> dict[str, Any]:
    """Menghitung statistik dataset, evaluasi model tiap berkas, dan kontribusi fitur."""
    pembagian_data = muat_dataset()
    paket_model = muat_model()

    model = paket_model["model"]
    fitur = paket_model["kolom"]

    baris_dataset = []
    baris_evaluasi = []
    matriks_kebingungan: dict[str, np.ndarray] = {}
    ringkasan_prediksi_uji = []

    for nama, df in pembagian_data.items():
        jumlah_status = df["Occupancy"].value_counts()
        jumlah_kosong = int(jumlah_status.get(0, 0))
        jumlah_terisi = int(jumlah_status.get(1, 0))

        baris_dataset.append(
            {
                "Berkas": nama,
                "Jumlah Baris": len(df),
                "Waktu Awal": df["date"].min().strftime("%Y-%m-%d %H:%M"),
                "Waktu Akhir": df["date"].max().strftime("%Y-%m-%d %H:%M"),
                "Tidak terisi (0)": jumlah_kosong,
                "Terisi (1)": jumlah_terisi,
                "Persentase Terisi (%)": round(jumlah_terisi / len(df) * 100, 2),
            }
        )

        X = df[fitur]
        y = df["Occupancy"]

        hasil_prediksi = model.predict(X)
        probabilitas = model.predict_proba(X)[:, 1]
        matriks_kebingungan[nama] = confusion_matrix(y, hasil_prediksi)

        baris_evaluasi.append(
            {
                "Split": nama,
                "Accuracy": float(accuracy_score(y, hasil_prediksi)),
                "Precision": float(precision_score(y, hasil_prediksi, pos_label=1, zero_division=0)),
                "Recall": float(recall_score(y, hasil_prediksi, pos_label=1, zero_division=0)),
                "F1": float(f1_score(y, hasil_prediksi, pos_label=1, zero_division=0)),
                "ROC-AUC": float(roc_auc_score(y, probabilitas)),
                "PR-AP": float(average_precision_score(y, probabilitas)),
                "Pred Terisi": int((hasil_prediksi == 1).sum()),
                "Pred Tidak Terisi": int((hasil_prediksi == 0).sum()),
            }
        )

        if nama in ("Test 1", "Test 2"):
            ringkasan_prediksi_uji.append(
                {
                    "Split": nama,
                    "pred_terisi": int((hasil_prediksi == 1).sum()),
                    "pred_tidak_terisi": int((hasil_prediksi == 0).sum()),
                }
            )

    data_latih = pembagian_data["Training"]
    median_kelas = data_latih.groupby("Occupancy")[fitur].median().to_dict(orient="index")
    rata_rata_kelas = data_latih.groupby("Occupancy")[fitur].mean().to_dict(orient="index")

    model_rf = model.named_steps["model"]
    tingkat_kepentingan = [
        {"Fitur": nama_fitur, "Importance": float(nilai)}
        for nama_fitur, nilai in zip(fitur, model_rf.feature_importances_)
    ]
    tingkat_kepentingan.sort(key=lambda data: data["Importance"], reverse=True)

    return {
        "total_rows": sum(len(df) for df in pembagian_data.values()),
        "split_table": pd.DataFrame(baris_dataset),
        "eval_table": pd.DataFrame(baris_evaluasi),
        "confusion_matrices": matriks_kebingungan,
        "class_medians": median_kelas,
        "class_means": rata_rata_kelas,
        "feature_importances": pd.DataFrame(tingkat_kepentingan),
        "total_test_pred_occ": sum(d["pred_terisi"] for d in ringkasan_prediksi_uji),
        "total_test_pred_unocc": sum(d["pred_tidak_terisi"] for d in ringkasan_prediksi_uji),
    }


def prediksi_status_ruangan(masukan: dict[str, float]) -> dict[str, Any]:
    """Menjalankan prediksi biner menggunakan DataFrame dengan urutan kolom pelatihan."""
    paket_model = muat_model()
    model = paket_model["model"]
    fitur = paket_model["kolom"]

    # Susun DataFrame dengan nama dan urutan kolom persis seperti saat pelatihan
    data_masukan = pd.DataFrame(
        [[float(masukan[kolom]) for kolom in fitur]],
        columns=fitur,
    )

    hasil_prediksi = int(model.predict(data_masukan)[0])
    mendukung_probabilitas = hasattr(model, "predict_proba")

    probabilitas_kosong = None
    probabilitas_terisi = None
    if mendukung_probabilitas:
        probabilitas = model.predict_proba(data_masukan)[0]
        probabilitas_kosong = float(probabilitas[0])
        probabilitas_terisi = float(probabilitas[1])

    nama_kelas = paket_model["nama_kelas"].get(
        hasil_prediksi,
        "Terisi" if hasil_prediksi == 1 else "Tidak terisi",
    )

    return {
        "prediction": hasil_prediksi,
        "label": "Occupied" if hasil_prediksi == 1 else "Unoccupied",
        "label_id": nama_kelas,
        "supports_proba": mendukung_probabilitas,
        "prob_occupied": probabilitas_terisi,
        "prob_unoccupied": probabilitas_kosong,
        "inputs": {kolom: float(masukan[kolom]) for kolom in fitur},
    }


def buat_penjelasan_prediksi(
    masukan: dict[str, float],
    kelas_prediksi: int,
) -> list[str]:
    """Menyusun penjelasan ringkas hasil prediksi berdasarkan median data latih."""
    ringkasan = ambil_ringkasan_dataset()
    median_terisi = ringkasan["class_medians"][1]
    median_kosong = ringkasan["class_medians"][0]

    alasan = []
    cahaya = masukan["Light"]
    co2 = masukan["CO2"]
    suhu = masukan["Temperature"]
    hr = masukan["HumidityRatio"]

    if kelas_prediksi == 1:
        if cahaya >= 250:
            alasan.append(
                f"Intensitas cahaya tinggi ({cahaya:.1f} Lux), mendekati median kondisi terisi "
                f"({median_terisi['Light']:.1f} Lux dibanding {median_kosong['Light']:.1f} Lux saat kosong)."
            )
        else:
            alasan.append(
                f"Intensitas cahaya berada di {cahaya:.1f} Lux, namun kombinasi sensor lain "
                "tetap mengarah pada status ruangan terisi."
            )

        if co2 >= 650:
            alasan.append(
                f"Kadar CO₂ meningkat ({co2:.1f} ppm), sejalan dengan aktivitas penghuni "
                f"(median terisi {median_terisi['CO2']:.1f} ppm)."
            )
        else:
            alasan.append(
                f"Kadar CO₂ masih relatif rendah ({co2:.1f} ppm), yang dapat terjadi saat "
                "penghuni baru memasuki ruangan atau ventilasi aktif."
            )

        alasan.append(
            f"Suhu ({suhu:.2f} °C) dan rasio kelembapan ({hr:.6f} kg/kg) dibandingkan dengan "
            f"median terisi ({median_terisi['Temperature']:.2f} °C; "
            f"{median_terisi['HumidityRatio']:.6f} kg/kg)."
        )
    else:
        if cahaya < 150:
            alasan.append(
                f"Intensitas cahaya rendah ({cahaya:.1f} Lux), sesuai pola ruangan kosong "
                f"(median {median_kosong['Light']:.1f} Lux)."
            )
        else:
            alasan.append(
                f"Meskipun intensitas cahaya mencapai {cahaya:.1f} Lux, kombinasi indikator "
                "lainnya tidak cukup kuat mendukung status ruangan terisi."
            )

        if co2 < 650:
            alasan.append(
                f"Konsentrasi CO₂ rendah ({co2:.1f} ppm), mendekati kondisi ruangan kosong "
                f"(median {median_kosong['CO2']:.1f} ppm)."
            )
        else:
            alasan.append(
                f"Kadar CO₂ masih cukup tinggi ({co2:.1f} ppm), namun pola sensor lain "
                "lebih mengarah pada ruangan kosong (misalnya sisa CO₂ setelah penghuni keluar)."
            )

        alasan.append(
            f"Suhu ({suhu:.2f} °C) dan rasio kelembapan ({hr:.6f} kg/kg) berada di sekitar "
            f"profil kosong (median {median_kosong['Temperature']:.2f} °C; "
            f"{median_kosong['HumidityRatio']:.6f} kg/kg)."
        )

    return alasan


@st.cache_data
def muat_gambar_base64(lokasi_file: str) -> str:
    """Membaca berkas gambar lokal dan mengembalikannya dalam format Base64."""
    with open(lokasi_file, "rb") as file:
        return base64.b64encode(file.read()).decode("ascii")

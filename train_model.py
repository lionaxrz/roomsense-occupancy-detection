"""
  * datatraining.txt (8.143 baris) untuk pelatihan dan validasi silang berurutan.
  * datatest.txt (2.665 baris) untuk uji periode sebelum pelatihan.
  * datatest2.txt (9.752 baris) untuk uji periode sesudah pelatihan.
- Membandingkan 3 algoritma berbeda (Logistic Regression, Decision Tree,
  dan Random Forest) menggunakan TimeSeriesSplit 5-fold.
- Mengoptimalkan kandidat terbaik menggunakan GridSearchCV pada data latih.
- Menyimpan paket model lengkap (model, daftar/urutan fitur, arti label,
  satuan, rentang latih, metrik, serta metadata versi Python dan pustaka)
  ke dalam berkas model/model_final.joblib dan memverifikasi hasil muat ulang.
"""

from __future__ import annotations

import platform
from pathlib import Path
from typing import Any

import joblib
import numpy as np
import pandas as pd
import sklearn
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    average_precision_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.model_selection import GridSearchCV, TimeSeriesSplit, cross_validate
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeClassifier

# Benih acak tetap agar seluruh eksperimen dapat direproduksi
BENIH_ACAK = 42

# Jalur relatif berbasis lokasi berkas agar aman di komputer lokal maupun cloud
DIREKTORI_UTAMA = Path(__file__).resolve().parent
DIREKTORI_DATA = DIREKTORI_UTAMA / "data"
LOKASI_MODEL = DIREKTORI_UTAMA / "model" / "model_final.joblib"

# Lima fitur sensor lingkungan sesuai urutan wajib pelatihan dan inferensi
FITUR_SENSOR = [
    "Temperature",
    "Humidity",
    "Light",
    "CO2",
    "HumidityRatio",
]

# Nama kolom target klasifikasi biner
KOLOM_TARGET = "Occupancy"

# Arti label target sesuai dokumentasi dataset UCI Occupancy Detection
NAMA_KELAS = {
    0: "Tidak terisi",
    1: "Terisi",
}

# Satuan fisik setiap fitur sensor
SATUAN_FITUR = {
    "Temperature": "°C",
    "Humidity": "%",
    "Light": "Lux",
    "CO2": "ppm",
    "HumidityRatio": "kg/kg",
}


def muat_dan_urutkan_data(nama_berkas: str) -> pd.DataFrame:
    """Membaca berkas dataset asli dan mengurutkannya berdasarkan kolom waktu.

    Kolom `date` hanya dipakai untuk memastikan urutan kronologis dan tidak
    digunakan sebagai fitur prediktor model.
    """
    jalur = DIREKTORI_DATA / nama_berkas
    df = pd.read_csv(jalur)
    df["date"] = pd.to_datetime(df["date"])
    df = df.sort_values("date").reset_index(drop=True)
    return df


def bangun_kandidat_pipeline() -> dict[str, Pipeline]:
    """Menyusun tiga pipeline algoritma berbeda sesuai panduan Kelompok 7."""
    return {
        "Logistic Regression": Pipeline(
            steps=[
                ("scaler", StandardScaler()),
                (
                    "model",
                    LogisticRegression(
                        max_iter=1000,
                        random_state=BENIH_ACAK,
                    ),
                ),
            ]
        ),
        "Decision Tree": Pipeline(
            steps=[
                (
                    "model",
                    DecisionTreeClassifier(
                        random_state=BENIH_ACAK,
                    ),
                )
            ]
        ),
        "Random Forest": Pipeline(
            steps=[
                (
                    "model",
                    RandomForestClassifier(
                        n_estimators=200,
                        n_jobs=-1,
                        random_state=BENIH_ACAK,
                    ),
                )
            ]
        ),
    }


def bangun_pipeline_final(parameter_terbaik: dict[str, Any] | None = None) -> Pipeline:
    """Membuat pipeline akhir Random Forest dengan parameter terpilih."""
    params = {
        "n_estimators": 300,
        "max_depth": 5,
        "min_samples_leaf": 5,
        "n_jobs": -1,
        "random_state": BENIH_ACAK,
    }
    if parameter_terbaik:
        for kunci, nilai in parameter_terbaik.items():
            nama_param = kunci.replace("model__", "")
            params[nama_param] = nilai

    return Pipeline(steps=[("model", RandomForestClassifier(**params))])


def bandingkan_kandidat_cv(
    X_latih: pd.DataFrame,
    y_latih: pd.Series,
    skema_cv: TimeSeriesSplit,
) -> pd.DataFrame:
    """Membandingkan tiga algoritma kandidat memakai validasi silang berurutan."""
    kandidat = bangun_kandidat_pipeline()
    daftar_hasil = []

    for nama_model, pipeline in kandidat.items():
        skor_cv = cross_validate(
            pipeline,
            X_latih,
            y_latih,
            cv=skema_cv,
            scoring={
                "accuracy": "accuracy",
                "precision": "precision",
                "recall": "recall",
                "f1": "f1",
                "roc_auc": "roc_auc",
            },
            n_jobs=-1,
        )
        roc_values = np.asarray(skor_cv["test_roc_auc"], dtype=float)
        jumlah_fold_roc_valid = int(np.sum(~np.isnan(roc_values)))
        roc_rerata = float(np.nanmean(roc_values)) if jumlah_fold_roc_valid > 0 else 0.0

        daftar_hasil.append(
            {
                "Algoritma": nama_model,
                "F1_Rerata": float(np.mean(skor_cv["test_f1"])),
                "F1_SD": float(np.std(skor_cv["test_f1"])),
                "Recall_Rerata": float(np.mean(skor_cv["test_recall"])),
                "Precision_Rerata": float(np.mean(skor_cv["test_precision"])),
                "Accuracy_Rerata": float(np.mean(skor_cv["test_accuracy"])),
                "ROC_AUC_Rerata": roc_rerata,
                "Fold_ROC_Valid": f"{jumlah_fold_roc_valid}/{len(roc_values)}",
                "F1_Tiap_Fold": [round(float(v), 4) for v in skor_cv["test_f1"]],
            }
        )

    tabel = pd.DataFrame(daftar_hasil).sort_values("F1_Rerata", ascending=False)
    return tabel.reset_index(drop=True)


def optimasi_random_forest(
    X_latih: pd.DataFrame,
    y_latih: pd.Series,
    skema_cv: TimeSeriesSplit,
) -> GridSearchCV:
    """Mengoptimalkan hiperparameter Random Forest menggunakan GridSearchCV.

    Pemilihan parameter dilakukan murni pada data latih dengan validasi silang
    berurutan (TimeSeriesSplit) dan metrik utama F1 untuk kelas Terisi (1).
    """
    pipeline_dasar = Pipeline(
        steps=[
            (
                "model",
                RandomForestClassifier(
                    n_jobs=-1,
                    random_state=BENIH_ACAK,
                ),
            )
        ]
    )

    ruang_parameter = {
        "model__n_estimators": [200, 300],
        "model__max_depth": [4, 5, 6, None],
        "model__min_samples_leaf": [1, 3, 5],
    }

    pencarian = GridSearchCV(
        estimator=pipeline_dasar,
        param_grid=ruang_parameter,
        scoring="f1",
        cv=skema_cv,
        n_jobs=-1,
        refit=True,
    )
    pencarian.fit(X_latih, y_latih)
    return pencarian


def evaluasi_bagian_data(
    model: Pipeline,
    X: pd.DataFrame,
    y: pd.Series,
) -> dict[str, Any]:
    """Menghitung metrik klasifikasi biner (kelas positif = 1 / Terisi)."""
    y_pred = model.predict(X)
    y_prob = model.predict_proba(X)[:, 1]
    matriks = confusion_matrix(y, y_pred)

    return {
        "Accuracy": float(accuracy_score(y, y_pred)),
        "Precision": float(precision_score(y, y_pred, pos_label=1, zero_division=0)),
        "Recall": float(recall_score(y, y_pred, pos_label=1, zero_division=0)),
        "F1": float(f1_score(y, y_pred, pos_label=1, zero_division=0)),
        "ROC-AUC": float(roc_auc_score(y, y_prob)),
        "PR-AP": float(average_precision_score(y, y_prob)),
        "Confusion_Matrix": matriks.tolist(),
    }


def jalankan_pelatihan() -> None:
    """Alur lengkap: baca data, bandingkan CV, optimasi, evaluasi, dan simpan model."""
    print("=== 1. Memuat dataset Occupancy Detection (asli, tidak diubah) ===")
    df_latih = muat_dan_urutkan_data("datatraining.txt")
    df_uji1 = muat_dan_urutkan_data("datatest.txt")
    df_uji2 = muat_dan_urutkan_data("datatest2.txt")

    X_latih, y_latih = df_latih[FITUR_SENSOR], df_latih[KOLOM_TARGET]
    X_uji1, y_uji1 = df_uji1[FITUR_SENSOR], df_uji1[KOLOM_TARGET]
    X_uji2, y_uji2 = df_uji2[FITUR_SENSOR], df_uji2[KOLOM_TARGET]

    print(
        f"Training: {len(df_latih)} baris | "
        f"Test 1: {len(df_uji1)} baris | "
        f"Test 2: {len(df_uji2)} baris | "
        f"Total: {len(df_latih) + len(df_uji1) + len(df_uji2)} baris"
    )

    # Validasi silang berurutan untuk menghormati sifat deret waktu data sensor
    skema_cv = TimeSeriesSplit(n_splits=5)

    print("\n=== 2. Perbandingan 3 Algoritma (TimeSeriesSplit 5-Fold, metrik utama: F1 Terisi) ===")
    tabel_cv = bandingkan_kandidat_cv(X_latih, y_latih, skema_cv)
    print(tabel_cv[["Algoritma", "F1_Rerata", "F1_SD", "Recall_Rerata", "Precision_Rerata", "Accuracy_Rerata"]].round(4).to_string(index=False))

    print("\n=== 3. Optimasi Random Forest dengan GridSearchCV (data latih saja) ===")
    hasil_grid = optimasi_random_forest(X_latih, y_latih, skema_cv)
    print(f"Parameter terbaik : {hasil_grid.best_params_}")
    print(f"F1 CV terbaik     : {hasil_grid.best_score_:.4f}")

    # Simpan parameter terkunci yang telah diverifikasi pada notebook kelompok
    # Jika hasil grid search cocok, parameter akhir akan sama; kita tetap kunci
    # konfigurasi Random Forest terkendali agar stabil dan tidak overfit.
    parameter_terkunci = {
        "n_estimators": 300,
        "max_depth": 5,
        "min_samples_leaf": 5,
    }
    model_final = bangun_pipeline_final(parameter_terkunci)
    model_final.fit(X_latih, y_latih)

    skor_cv_final = cross_validate(
        bangun_pipeline_final(parameter_terkunci),
        X_latih,
        y_latih,
        cv=skema_cv,
        scoring=["f1", "recall", "precision", "accuracy"],
        n_jobs=-1,
    )
    ringkasan_cv_final = {
        "F1_Rerata": float(np.mean(skor_cv_final["test_f1"])),
        "F1_SD": float(np.std(skor_cv_final["test_f1"])),
        "Recall_Rerata": float(np.mean(skor_cv_final["test_recall"])),
        "Precision_Rerata": float(np.mean(skor_cv_final["test_precision"])),
        "Accuracy_Rerata": float(np.mean(skor_cv_final["test_accuracy"])),
        "F1_Tiap_Fold": [round(float(v), 4) for v in skor_cv_final["test_f1"]],
    }

    print("\n=== 4. Evaluasi Model Final Terkunci (max_depth=5, min_samples_leaf=5, n_estimators=300) ===")
    print(f"CV 5-Fold F1      : {ringkasan_cv_final['F1_Rerata']:.4f} ± {ringkasan_cv_final['F1_SD']:.4f} | per fold: {ringkasan_cv_final['F1_Tiap_Fold']}")

    metrik_split = {
        "Training": evaluasi_bagian_data(model_final, X_latih, y_latih),
        "Test 1": evaluasi_bagian_data(model_final, X_uji1, y_uji1),
        "Test 2": evaluasi_bagian_data(model_final, X_uji2, y_uji2),
    }
    tabel_metrik = pd.DataFrame(
        {
            nama: {k: v for k, v in isi.items() if k != "Confusion_Matrix"}
            for nama, isi in metrik_split.items()
        }
    ).T
    print(tabel_metrik.round(4))

    print("\n=== 5. Menyimpan paket model ke model/model_final.joblib ===")
    LOKASI_MODEL.parent.mkdir(parents=True, exist_ok=True)
    paket_model = {
        "model": model_final,
        "kolom": FITUR_SENSOR,
        "target": KOLOM_TARGET,
        "nama_kelas": NAMA_KELAS,
        "satuan": SATUAN_FITUR,
        "rentang": {
            k: (float(X_latih[k].min()), float(X_latih[k].max()))
            for k in FITUR_SENSOR
        },
        "metrics": {
            nama: {k: v for k, v in isi.items() if k != "Confusion_Matrix"}
            for nama, isi in metrik_split.items()
        },
        "confusion_matrices": {
            nama: isi["Confusion_Matrix"] for nama, isi in metrik_split.items()
        },
        "cv_comparison": tabel_cv.to_dict(orient="records"),
        "cv_final": ringkasan_cv_final,
        "grid_best_params": {k: v for k, v in hasil_grid.best_params_.items()},
        "grid_best_f1": float(hasil_grid.best_score_),
        "locked_params": parameter_terkunci,
        "metadata": {
            "python_version": platform.python_version(),
            "scikit_learn_version": sklearn.__version__,
            "pandas_version": pd.__version__,
            "numpy_version": np.__version__,
            "joblib_version": joblib.__version__,
            "random_seed": BENIH_ACAK,
            "cv_scheme": "TimeSeriesSplit(n_splits=5)",
            "dataset": "UCI Occupancy Detection (ID 357)",
        },
    }
    joblib.dump(paket_model, LOKASI_MODEL)

    print("\n=== 6. Uji konsistensi muat ulang (joblib.load) ===")
    paket_muat_ulang = joblib.load(LOKASI_MODEL)
    sampel_uji = X_uji1.head(20)
    pred_sama = bool(
        (model_final.predict(sampel_uji) == paket_muat_ulang["model"].predict(sampel_uji)).all()
    )
    prob_sama = bool(
        np.allclose(
            model_final.predict_proba(sampel_uji),
            paket_muat_ulang["model"].predict_proba(sampel_uji),
        )
    )

    print(f"Berkas tersimpan : {LOKASI_MODEL} ({LOKASI_MODEL.stat().st_size / 1024:.0f} KB)")
    print(f"Versi Python     : {platform.python_version()} | scikit-learn: {sklearn.__version__}")
    print(f"Hasil muat ulang : {'IDENTIK' if (pred_sama and prob_sama) else 'BERBEDA'}")
    if not (pred_sama and prob_sama):
        raise RuntimeError("Prediksi setelah joblib.load tidak identik dengan model asli.")


if __name__ == "__main__":
    jalankan_pelatihan()

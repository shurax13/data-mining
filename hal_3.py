import json
from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import streamlit as st
from theme import PALETTE, render_sidebar_footer, style_dark_axes

BASE_DIR = Path(__file__).parent
METRICS_PATH = BASE_DIR / "model_metrics.json"
PRED_PATH = BASE_DIR / "dataset" / "test_predictions.csv"


@st.cache_data
def load_eval_artifacts():
    metrics = json.loads(METRICS_PATH.read_text(encoding="utf-8"))
    preds = pd.read_csv(PRED_PATH)
    return metrics, preds


metrics, preds = load_eval_artifacts()
render_sidebar_footer("Evaluasi Model 📈")

st.markdown(
    """
    <div class="seoul-hero">
        <div class="seoul-badge">📈 Model Benchmark & Validation</div>
        <h1>Perbandingan Dua Model & Evaluasi</h1>
        <p>
            Komparasi objektif antara <strong>Random Forest Regressor</strong> dan
            <strong>HistGradientBoosting Regressor</strong> pada pembagian 80% data latih (7.008 jam) dan
            20% data uji (1.752 jam) beserta validasi silang 5-Fold Cross-Validation sebelum serialisasi.
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)

rows = []
for name, res in metrics["comparison"].items():
    rows.append({
        "Algoritma": name,
        "R² Score (Test)": res["r2"],
        "RMSE (Unit)": res["rmse"],
        "MAE (Unit)": res["mae"],
        "5-Fold CV R²": f"{res['cv_r2_mean']:.4f} ± {res['cv_r2_std']:.4f}",
        "Status": "Terpilih (Diserialisasi)" if name == metrics["best_model"] else "Pembanding",
    })
comp_df = pd.DataFrame(rows)

st.subheader("1. Tabel Perbandingan Metrik Evaluasi")
st.dataframe(comp_df, use_container_width=True, hide_index=True)

best_m = metrics["comparison"][metrics["best_model"]]
st.success(
    f"Model terpilih untuk serialisasi adalah **{metrics['best_model']}** dengan "
    f"**R² = {best_m['r2']:.4f}**, **RMSE = {best_m['rmse']:.2f} unit**, dan **MAE = {best_m['mae']:.2f} unit** "
    f"(5-Fold CV R² = {best_m['cv_r2_mean']:.4f}), mengungguli Random Forest pada seluruh metrik evaluasi."
)

c1, c2 = st.columns(2)
with c1:
    st.subheader("2. Perbandingan RMSE & MAE")
    fig, ax = plt.subplots(figsize=(6.2, 4.0))
    labels = ["RMSE (Unit)", "MAE (Unit)"]
    x = np.arange(len(labels))
    w = 0.34
    rf = metrics["comparison"]["Random Forest Regressor"]
    hg = metrics["comparison"]["HistGradientBoosting Regressor"]
    b1 = ax.bar(x - w / 2, [rf["rmse"], rf["mae"]], w, label="Random Forest", color="#64748B")
    b2 = ax.bar(x + w / 2, [hg["rmse"], hg["mae"]], w, label="HistGradientBoosting", color=PALETTE["cyan"])
    ax.bar_label(b1, fmt="%.1f", padding=4, color=PALETTE["text"], fontsize=9)
    ax.bar_label(b2, fmt="%.1f", padding=4, color=PALETTE["cyan"], fontsize=9, fontweight="bold")
    ax.set_xticks(x)
    ax.set_xticklabels(labels)
    ax.set_ylabel("Error (Unit Sepeda)")
    ax.set_title("Perbandingan Error Kedua Model", fontweight="bold")
    ax.legend(facecolor=PALETTE["surface_alt"], edgecolor=PALETTE["border"], labelcolor=PALETTE["text"])
    style_dark_axes(ax, fig)
    plt.tight_layout()
    st.pyplot(fig)
    plt.close(fig)

with c2:
    st.subheader("3. Kontribusi Fitur Utama")
    fi = pd.Series(metrics["feature_importance"]).head(8).sort_values(ascending=True)
    fig, ax = plt.subplots(figsize=(6.2, 4.0))
    bars = ax.barh(fi.index, fi.values * 100, color=PALETTE["coral"], alpha=0.9)
    ax.bar_label(bars, fmt="%.1f%%", padding=4, color=PALETTE["text"], fontsize=8.5)
    ax.set_xlabel("Kontribusi Relatif (%)")
    ax.set_title("8 Fitur Paling Berpengaruh", fontweight="bold")
    ax.set_xlim(0, max(fi.values * 100) * 1.22)
    style_dark_axes(ax, fig)
    plt.tight_layout()
    st.pyplot(fig)
    plt.close(fig)

st.subheader("4. Prediksi vs Nilai Aktual pada Data Uji (1.752 Jam)")
fig, ax = plt.subplots(figsize=(10.5, 4.4))
ax.scatter(
    preds["Actual_Count"], preds["Predicted_Count"],
    alpha=0.5, s=22, color=PALETTE["cyan"], edgecolors="none", label="Sampel Data Uji"
)
hi = max(preds["Actual_Count"].max(), preds["Predicted_Count"].max())
ax.plot([0, hi], [0, hi], "--", color=PALETTE["coral"], linewidth=1.6, label="Garis Ideal (y = x)")
ax.set_title("Akurasi HistGradientBoosting: Nilai Aktual vs Nilai Prediksi", fontweight="bold")
ax.set_xlabel("Jumlah Aktual Sepeda Disewa (Unit)")
ax.set_ylabel("Jumlah Prediksi Sepeda Disewa (Unit)")
ax.legend(facecolor=PALETTE["surface_alt"], edgecolor=PALETTE["border"], labelcolor=PALETTE["text"])
style_dark_axes(ax, fig)
plt.tight_layout()
st.pyplot(fig)
plt.close(fig)

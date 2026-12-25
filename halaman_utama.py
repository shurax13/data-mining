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
def load_artifacts():
    metrics = json.loads(METRICS_PATH.read_text(encoding="utf-8"))
    preds = pd.read_csv(PRED_PATH)
    return metrics, preds


metrics, preds = load_artifacts()
best_name = metrics["best_model"]
best = metrics["comparison"][best_name]

render_sidebar_footer("Beranda & Evaluasi 🏙️")

# Struktur Asimetris 7:5 — berbeda jauh dari hero banner full-width milik Rani
left_top, right_top = st.columns([7, 5], gap="large")

with left_top:
    st.markdown(
        """
        <div class="seoul-header">
            <div class="seoul-kicker">URBAN SMART MOBILITY · MUHAMMAD LUTFI</div>
            <h1>SeoulPulse Mobility</h1>
            <p>
                Sistem prediksi permintaan penyewaan sepeda publik per jam di Kota Seoul berbasis
                <strong>Machine Learning</strong> menggunakan dataset <strong>UCI Seoul Bike Sharing Demand</strong>
                (8.760 catatan meteorologi & operasional selama 1 tahun).
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    tab_prob, tab_var = st.tabs(["🎯 Business & Data Problem", "🗂️ Kamus 12 Fitur"])
    with tab_prob:
        st.markdown(
            """
            <div class="info-card">
                <p style="margin-bottom:0.75rem;">
                    <strong style="color:#22D3EE;">Business Problem:</strong>
                    Operator layanan berbagi sepeda di Seoul menghadapi ketidakseimbangan armada akibat fluktuasi
                    jam komuter, musim, dan cuaca ekstrem. Estimasi permintaan per jam membantu tim operasional
                    menjadwalkan redistribusi sepeda antar-stasiun dan perawatan armada secara proaktif.
                </p>
                <p style="margin-bottom:0;">
                    <strong style="color:#FB7185;">Data Problem:</strong>
                    Memprediksi variabel target kontinu <code>Rented_Bike_Count</code> (0–3.556 unit/jam) dari
                    9 fitur numerik (waktu & cuaca) serta 3 fitur kategorikal (<em>Seasons, Holiday, Functioning Day</em>)
                    melalui pendekatan <strong>Supervised Regression</strong> dengan membandingkan 2 algoritma ensemble
                    sebelum serialisasi model terbaik.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with tab_var:
        var_df = pd.DataFrame(
            [
                ("Hour", "Numerik (0–23)", "Jam operasional harian"),
                ("Temperature_C", "Numerik (°C)", "Suhu udara (-17.8°C s.d. 39.4°C)"),
                ("Humidity_Pct", "Numerik (%)", "Kelembapan relatif (0% – 98%)"),
                ("Wind_Speed_ms", "Numerik (m/s)", "Kecepatan angin permukaan"),
                ("Visibility_10m", "Numerik (10m)", "Jarak pandang atmosfer"),
                ("Dew_Point_C", "Numerik (°C)", "Suhu titik embun"),
                ("Solar_Radiation", "Numerik (MJ/m²)", "Intensitas radiasi matahari"),
                ("Rainfall_mm / Snowfall_cm", "Numerik", "Curah hujan (mm) & salju (cm)"),
                ("Seasons / Holiday / Functioning_Day", "Kategorikal", "Musim, hari libur, & status operasional"),
                ("Rented_Bike_Count", "Target", "Jumlah sepeda disewa per jam"),
            ],
            columns=["Variabel", "Tipe", "Keterangan"],
        )
        st.dataframe(var_df, use_container_width=True, hide_index=True, height=230)

with right_top:
    st.markdown(
        f"""
        <div class="telemetry-panel">
            <div style="font-size:0.76rem; font-weight:700; letter-spacing:0.08em; color:#67E8F9; text-transform:uppercase; margin-bottom:0.45rem;">
                Ringkasan Model Terpilih
            </div>
            <div class="telemetry-row">
                <span class="telemetry-label">Algoritma Aktif</span>
                <span class="telemetry-val cyan">HistGradientBoosting</span>
            </div>
            <div class="telemetry-row">
                <span class="telemetry-label">Skor R² (Data Uji)</span>
                <span class="telemetry-val emerald">{best['r2']:.4f}</span>
            </div>
            <div class="telemetry-row">
                <span class="telemetry-label">5-Fold CV R²</span>
                <span class="telemetry-val">{best['cv_r2_mean']:.4f} ± {best['cv_r2_std']:.4f}</span>
            </div>
            <div class="telemetry-row">
                <span class="telemetry-label">RMSE / MAE</span>
                <span class="telemetry-val coral">{best['rmse']:.1f} / {best['mae']:.1f} unit</span>
            </div>
            <div class="telemetry-row">
                <span class="telemetry-label">Split Data (80 / 20)</span>
                <span class="telemetry-val">{metrics['train_rows']:,} / {metrics['test_rows']:,} jam</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

st.markdown("<div style='height:0.8rem;'></div>", unsafe_allow_html=True)

# Bagian Perbandingan 2 Model Terintegrasi (Nilai Tambahan #1)
st.subheader("Perbandingan Dua Model Sebelum Serialisasi")
rows = []
for name, res in metrics["comparison"].items():
    rows.append({
        "Algoritma": name,
        "R² Score (Test)": res["r2"],
        "RMSE (Unit)": res["rmse"],
        "MAE (Unit)": res["mae"],
        "5-Fold CV R²": f"{res['cv_r2_mean']:.4f} ± {res['cv_r2_std']:.4f}",
        "Keputusan": "Terpilih (Diserialisasi)" if name == best_name else "Pembanding",
    })
st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)

tab_err, tab_fi, tab_act = st.tabs([
    "📉 Perbandingan Error (RMSE & MAE)",
    "⚡ Faktor Paling Berpengaruh",
    "🎯 Aktual vs Prediksi (Data Uji)",
])

with tab_err:
    fig, ax = plt.subplots(figsize=(9.5, 3.6), dpi=120)
    labels = ["RMSE (Unit)", "MAE (Unit)"]
    x = np.arange(len(labels))
    w = 0.30
    rf = metrics["comparison"]["Random Forest Regressor"]
    hg = metrics["comparison"]["HistGradientBoosting Regressor"]
    b1 = ax.bar(x - w / 2, [rf["rmse"], rf["mae"]], w, label="Random Forest Regressor", color="#64748B")
    b2 = ax.bar(x + w / 2, [hg["rmse"], hg["mae"]], w, label="HistGradientBoosting Regressor (Terpilih)", color=PALETTE["cyan"])
    ax.bar_label(b1, fmt="%.1f", padding=4, color=PALETTE["text"], fontsize=9)
    ax.bar_label(b2, fmt="%.1f", padding=4, color=PALETTE["cyan"], fontsize=9, fontweight="bold")
    ax.set_xticks(x)
    ax.set_xticklabels(labels)
    ax.set_ylabel("Error (Unit Sepeda)")
    ax.set_title("Perbandingan Error Kedua Model pada 1.752 Data Uji", fontweight="bold")
    ax.legend(facecolor=PALETTE["surface_alt"], edgecolor=PALETTE["border"], labelcolor=PALETTE["text"])
    style_dark_axes(ax, fig)
    plt.tight_layout()
    st.pyplot(fig, use_container_width=True)
    plt.close(fig)

with tab_fi:
    fi = pd.Series(metrics["feature_importance"]).head(8).sort_values(ascending=True)
    fig, ax = plt.subplots(figsize=(9.5, 3.8), dpi=120)
    bars = ax.barh(fi.index, fi.values * 100, color=PALETTE["coral"], alpha=0.9)
    ax.bar_label(bars, fmt="%.1f%%", padding=5, color=PALETTE["text"], fontsize=9)
    ax.set_xlabel("Kontribusi Relatif (%)")
    ax.set_title("8 Fitur Paling Berpengaruh terhadap Permintaan Sepeda", fontweight="bold")
    ax.set_xlim(0, max(fi.values * 100) * 1.18)
    style_dark_axes(ax, fig)
    plt.tight_layout()
    st.pyplot(fig, use_container_width=True)
    plt.close(fig)

with tab_act:
    fig, ax = plt.subplots(figsize=(9.5, 3.9), dpi=120)
    ax.scatter(
        preds["Actual_Count"], preds["Predicted_Count"],
        alpha=0.5, s=20, color=PALETTE["cyan"], edgecolors="none", label="Data Uji (1.752 jam)"
    )
    hi = max(preds["Actual_Count"].max(), preds["Predicted_Count"].max())
    ax.plot([0, hi], [0, hi], "--", color=PALETTE["coral"], linewidth=1.6, label="Garis Ideal (y = x)")
    ax.set_title("Nilai Aktual vs Prediksi — HistGradientBoosting Regressor", fontweight="bold")
    ax.set_xlabel("Aktual Sepeda Disewa (Unit)")
    ax.set_ylabel("Prediksi Sepeda Disewa (Unit)")
    ax.legend(facecolor=PALETTE["surface_alt"], edgecolor=PALETTE["border"], labelcolor=PALETTE["text"])
    style_dark_axes(ax, fig)
    plt.tight_layout()
    st.pyplot(fig, use_container_width=True)
    plt.close(fig)

from pathlib import Path
import warnings
import joblib
import pandas as pd
import streamlit as st
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder
from theme import render_sidebar_footer

BASE_DIR = Path(__file__).parent
MODEL_PATH = BASE_DIR / "model_seoul_bike.pkl"
DATA_PATH = BASE_DIR / "dataset" / "seoul_bike_clean.csv"

NUM_FEATURES = [
    "Hour",
    "Temperature_C",
    "Humidity_Pct",
    "Wind_Speed_ms",
    "Visibility_10m",
    "Dew_Point_C",
    "Solar_Radiation",
    "Rainfall_mm",
    "Snowfall_cm",
]
CAT_FEATURES = ["Seasons", "Holiday", "Functioning_Day"]
FEATURES = NUM_FEATURES + CAT_FEATURES
TARGET = "Rented_Bike_Count"

PRESETS = {
    "Default (Sore Musim Gugur)": {
        "Hour": 18, "Seasons": "Autumn", "Holiday": "No Holiday", "Functioning_Day": "Yes",
        "Temperature_C": 19.5, "Humidity_Pct": 55.0, "Wind_Speed_ms": 1.8,
        "Visibility_10m": 1800, "Dew_Point_C": 10.0, "Solar_Radiation": 0.45,
        "Rainfall_mm": 0.0, "Snowfall_cm": 0.0,
    },
    "Puncak Musim Panas (18:00)": {
        "Hour": 18, "Seasons": "Summer", "Holiday": "No Holiday", "Functioning_Day": "Yes",
        "Temperature_C": 27.5, "Humidity_Pct": 52.0, "Wind_Speed_ms": 2.1,
        "Visibility_10m": 1850, "Dew_Point_C": 16.5, "Solar_Radiation": 0.95,
        "Rainfall_mm": 0.0, "Snowfall_cm": 0.0,
    },
    "Pagi Musim Semi (08:00)": {
        "Hour": 8, "Seasons": "Spring", "Holiday": "No Holiday", "Functioning_Day": "Yes",
        "Temperature_C": 16.0, "Humidity_Pct": 48.0, "Wind_Speed_ms": 1.4,
        "Visibility_10m": 1950, "Dew_Point_C": 5.0, "Solar_Radiation": 0.85,
        "Rainfall_mm": 0.0, "Snowfall_cm": 0.0,
    },
    "Malam Musim Dingin (22:00)": {
        "Hour": 22, "Seasons": "Winter", "Holiday": "No Holiday", "Functioning_Day": "Yes",
        "Temperature_C": -4.5, "Humidity_Pct": 65.0, "Wind_Speed_ms": 2.8,
        "Visibility_10m": 1600, "Dew_Point_C": -10.2, "Solar_Radiation": 0.0,
        "Rainfall_mm": 0.0, "Snowfall_cm": 0.5,
    },
}


def _make_ohe():
    try:
        return OneHotEncoder(handle_unknown="ignore", sparse_output=False)
    except TypeError:
        return OneHotEncoder(handle_unknown="ignore", sparse=False)


def _retrain_compatible_model():
    df = pd.read_csv(DATA_PATH)
    X_train, _, y_train, _ = train_test_split(
        df[FEATURES], df[TARGET], test_size=0.2, random_state=42
    )
    preprocessor = ColumnTransformer(
        transformers=[
            ("num", "passthrough", NUM_FEATURES),
            ("cat", _make_ohe(), CAT_FEATURES),
        ]
    )
    pipe = Pipeline([
        ("prep", preprocessor),
        ("reg", HistGradientBoostingRegressor(
            max_iter=300, learning_rate=0.06, max_depth=8, min_samples_leaf=15, random_state=42
        )),
    ])
    pipe.fit(X_train, y_train)
    try:
        joblib.dump(pipe, MODEL_PATH, compress=3)
    except OSError:
        pass
    return pipe


@st.cache_resource
def load_model():
    sample = pd.DataFrame([PRESETS["Default (Sore Musim Gugur)"]])[FEATURES]
    if MODEL_PATH.exists():
        try:
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                mdl = joblib.load(MODEL_PATH)
            _ = mdl.predict(sample)
            return mdl
        except Exception:
            pass
    return _retrain_compatible_model()


def demand_tier(count: int, functioning_day: str):
    if functioning_day == "No" or count < 10:
        return "Layanan Non-Operasional / Sepi", "#334155", "#E2E8F0", (
            "Tidak perlu penempatan armada tambahan; jadwalkan perawatan sepeda di depo."
        )
    if count < 400:
        return "Off-Peak (Permintaan Rendah)", "#0C4A6E", "#7DD3FC", (
            "Kapasitas standar stasiun mencukupi; waktu ideal untuk reposisi unit antar-stasiun."
        )
    if count < 1000:
        return "Moderate (Permintaan Normal)", "#065F46", "#6EE7B7", (
            "Pertahankan distribusi merata di koridor perkantoran, kampus, dan stasiun metro."
        )
    if count < 1700:
        return "Busy Hour (Permintaan Tinggi)", "#92400E", "#FDE68A", (
            "Siagakan truk redistribusi di hub komuter utama 30 menit sebelum puncak permintaan."
        )
    return "Peak Surge (Permintaan Puncak)", "#9F1239", "#FECDD3", (
        "Alokasikan armada maksimum dan pantau kapasitas dock secara real-time."
    )


model = load_model()
render_sidebar_footer("Prediksi Permintaan 🚲")

st.markdown(
    """
    <div class="seoul-header">
        <div class="seoul-kicker">DEMAND FORECAST SIMULATOR · HISTGRADIENTBOOSTING</div>
        <h1>Prediksi Permintaan Sewa Sepeda</h1>
        <p>
            Atur parameter waktu, musim, dan cuaca pada panel kiri, lalu tekan tombol prediksi untuk melihat
            estimasi jumlah sepeda disewa serta rekomendasi operasional armada pada panel kanan.
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)

# Preset cepat dalam bentuk tombol horizontal (berbeda dari dropdown milik Rani)
if "active_preset" not in st.session_state:
    st.session_state.active_preset = "Default (Sore Musim Gugur)"

pcols = st.columns(len(PRESETS))
for idx, pname in enumerate(PRESETS.keys()):
    btn_type = "primary" if st.session_state.active_preset == pname else "secondary"
    if pcols[idx].button(pname, type=btn_type, use_container_width=True, key=f"preset_btn_{idx}"):
        st.session_state.active_preset = pname
        st.rerun()

pk = st.session_state.active_preset
d = PRESETS[pk]

# Layout Split-Screen 7:5 (Kiri: Form Kontrol 2 Tab, Kanan: Panel Hasil Prediksi)
col_form, col_result = st.columns([7, 5], gap="large")

with col_form:
    with st.form("seoul_bike_split_form"):
        t_time, t_weather = st.tabs(["🕒 Waktu, Musim & Status", "🌦️ Cuaca, Radiasi & Presipitasi"])

        with t_time:
            hour = st.slider("Jam Operasional (0–23)", 0, 23, int(d["Hour"]), key=f"hour_{pk}")
            r1, r2 = st.columns(2)
            with r1:
                seasons = st.selectbox(
                    "Musim (Seasons)",
                    ["Spring", "Summer", "Autumn", "Winter"],
                    index=["Spring", "Summer", "Autumn", "Winter"].index(d["Seasons"]),
                    key=f"seasons_{pk}",
                )
                holiday = st.radio(
                    "Status Hari Libur (Holiday)",
                    ["No Holiday", "Holiday"],
                    index=0 if d["Holiday"] == "No Holiday" else 1,
                    horizontal=True,
                    key=f"holiday_{pk}",
                )
            with r2:
                functioning_day = st.radio(
                    "Hari Operasional (Functioning Day)",
                    ["Yes", "No"],
                    index=0 if d["Functioning_Day"] == "Yes" else 1,
                    horizontal=True,
                    key=f"func_{pk}",
                )
                temp = st.number_input(
                    "Suhu Udara (°C)", -20.0, 42.0, float(d["Temperature_C"]),
                    step=0.5, format="%.1f", key=f"temp_{pk}",
                )

        with t_weather:
            w1, w2 = st.columns(2)
            with w1:
                humidity = st.slider(
                    "Kelembapan (%)", 0.0, 100.0, float(d["Humidity_Pct"]),
                    step=1.0, key=f"hum_{pk}",
                )
                wind = st.number_input(
                    "Kecepatan Angin (m/s)", 0.0, 10.0, float(d["Wind_Speed_ms"]),
                    step=0.1, format="%.1f", key=f"wind_{pk}",
                )
                dew = st.number_input(
                    "Titik Embun (°C)", -35.0, 30.0, float(d["Dew_Point_C"]),
                    step=0.5, format="%.1f", key=f"dew_{pk}",
                )
            with w2:
                visibility = st.slider(
                    "Jarak Pandang (x10 meter)", 20, 2000, int(d["Visibility_10m"]),
                    step=10, key=f"vis_{pk}",
                )
                solar = st.number_input(
                    "Radiasi Matahari (MJ/m²)", 0.0, 4.0, float(d["Solar_Radiation"]),
                    step=0.05, format="%.2f", key=f"solar_{pk}",
                )
                p1, p2 = st.columns(2)
                rainfall = p1.number_input(
                    "Hujan (mm)", 0.0, 40.0, float(d["Rainfall_mm"]),
                    step=0.5, format="%.1f", key=f"rain_{pk}",
                )
                snowfall = p2.number_input(
                    "Salju (cm)", 0.0, 10.0, float(d["Snowfall_cm"]),
                    step=0.1, format="%.1f", key=f"snow_{pk}",
                )

        submitted = st.form_submit_button("🚲 Hitung Prediksi Permintaan", type="primary", use_container_width=True)

data_baru = pd.DataFrame([{
    "Hour": int(hour),
    "Temperature_C": float(temp),
    "Humidity_Pct": float(humidity),
    "Wind_Speed_ms": float(wind),
    "Visibility_10m": int(visibility),
    "Dew_Point_C": float(dew),
    "Solar_Radiation": float(solar),
    "Rainfall_mm": float(rainfall),
    "Snowfall_cm": float(snowfall),
    "Seasons": str(seasons),
    "Holiday": str(holiday),
    "Functioning_Day": str(functioning_day),
}])[FEATURES]

with col_result:
    if submitted or "last_bike_pred" in st.session_state:
        if submitted:
            raw_pred = float(model.predict(data_baru)[0])
            pred_count = 0 if functioning_day == "No" else max(0, int(round(raw_pred)))
            st.session_state.last_bike_pred = (pred_count, data_baru.copy(), functioning_day, hour, seasons, temp, rainfall)

        pred_count, used_df, fday, h_val, s_val, t_val, r_val = st.session_state.last_bike_pred
        tier_label, bg_c, fg_c, rec = demand_tier(pred_count, fday)
        load_pct = min(100, int(round(pred_count / 3556 * 100)))

        st.markdown(
            f"""
            <div class="forecast-card">
                <div style="font-size:0.76rem; font-weight:700; letter-spacing:0.08em; color:#67E8F9; text-transform:uppercase;">
                    Estimasi Permintaan Armada
                </div>
                <div class="forecast-number">{pred_count:,} <span style="font-size:1rem; font-weight:500; color:#94A3B8;">unit / jam</span></div>
                <div style="font-size:0.86rem; color:#CBD5E1;">
                    Jam {h_val:02d}:00 · {s_val} · {t_val:.1f}°C · Hujan {r_val:.1f} mm
                </div>
                <span class="status-chip" style="background:{bg_c}; color:{fg_c};">{tier_label}</span>
                <p style="margin-top:0.9rem; margin-bottom:0; font-size:0.9rem; line-height:1.55; color:#E2E8F0;">
                    <strong>Rekomendasi:</strong> {rec}
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.progress(load_pct / 100.0, text=f"Beban relatif terhadap puncak historis (3.556 unit/jam): {load_pct}%")

        with st.expander("Lihat data yang dikirim ke model"):
            st.dataframe(used_df, use_container_width=True, hide_index=True)
    else:
        st.markdown(
            """
            <div class="telemetry-panel">
                <div style="font-size:0.78rem; font-weight:700; letter-spacing:0.08em; color:#67E8F9; text-transform:uppercase; margin-bottom:0.5rem;">
                    Siap Melakukan Prediksi
                </div>
                <p style="margin:0; font-size:0.92rem; line-height:1.6; color:#CBD5E1;">
                    Pilih salah satu skenario cepat di atas atau sesuaikan parameter waktu dan cuaca di panel kiri,
                    lalu klik <strong>Hitung Prediksi Permintaan</strong> untuk menampilkan estimasi armada di sini.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

st.caption(
    "Hasil merupakan estimasi model berdasarkan pola historis dataset UCI Seoul Bike Sharing Demand (8.760 jam), "
    "bukan jaminan jumlah penyewaan aktual di lapangan."
)

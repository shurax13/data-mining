from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
import streamlit as st
from theme import PALETTE, render_sidebar_footer, style_dark_axes

BASE_DIR = Path(__file__).parent
DATA_PATH = BASE_DIR / "dataset" / "seoul_bike_clean.csv"

SEASON_COLORS = {
    "Spring": "#34D399",
    "Summer": "#FB7185",
    "Autumn": "#FBBF24",
    "Winter": "#22D3EE",
}

SHORT_LABELS = {
    "Rented_Bike_Count": "Bike Count",
    "Hour": "Hour",
    "Temperature_C": "Temp (°C)",
    "Humidity_Pct": "Humidity (%)",
    "Wind_Speed_ms": "Wind (m/s)",
    "Visibility_10m": "Visibility",
    "Dew_Point_C": "Dew Point",
    "Solar_Radiation": "Solar Rad",
    "Rainfall_mm": "Rainfall",
    "Snowfall_cm": "Snowfall",
}


@st.cache_data
def load_data():
    return pd.read_csv(DATA_PATH)


df = load_data()

# Filter ditempatkan di Sidebar (berbeda dari struktur filter-in-body milik Rani)
st.sidebar.markdown("### 🎛️ Filter Data EDA")
season_sel = st.sidebar.multiselect(
    "Pilih Musim (Seasons)",
    options=["Spring", "Summer", "Autumn", "Winter"],
    default=["Spring", "Summer", "Autumn", "Winter"],
)
func_sel = st.sidebar.radio(
    "Hari Operasional (Functioning Day)",
    options=["Semua", "Yes", "No"],
    horizontal=True,
)
hour_range = st.sidebar.slider("Rentang Jam Operasional", 0, 23, (0, 23))
st.sidebar.markdown("<div style='height:0.3rem;'></div>", unsafe_allow_html=True)
render_sidebar_footer("Halaman EDA 📡")

st.markdown(
    """
    <div class="seoul-header">
        <div class="seoul-kicker">EXPLORATORY DATA ANALYSIS · SEOUL BIKE SHARING</div>
        <h1>Eksplorasi Pola Mobilitas Sepeda</h1>
        <p>
            Gunakan panel filter di sidebar kiri untuk membedah pola penyewaan per jam, distribusi musiman,
            dampak suhu terhadap permintaan, serta matriks korelasi antarvariabel cuaca.
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)

filtered = df[
    df["Seasons"].isin(season_sel or ["Spring", "Summer", "Autumn", "Winter"])
    & df["Hour"].between(hour_range[0], hour_range[1])
].copy()
if func_sel != "Semua":
    filtered = filtered[filtered["Functioning_Day"] == func_sel]

if filtered.empty:
    st.warning(
        "Tidak ada data untuk kombinasi filter tersebut "
        "(hari non-operasional hanya tercatat pada musim Spring dan Autumn). "
        "Silakan ubah pilihan filter di sidebar kiri."
    )
    st.stop()

# 3 Metrik Ringkasan Utama (mengikuti alur contoh dosen app-ipk)
c1, c2, c3, c4 = st.columns(4)
c1.metric("Jumlah Data", f"{len(filtered):,}")
c2.metric("Jumlah Atribut", f"{len(filtered.columns)} kolom")
c3.metric("Missing Values", int(filtered.isna().sum().sum()))
c4.metric("Rata-rata Sewa / Jam", f"{filtered['Rented_Bike_Count'].mean():.1f} unit")

st.markdown("<div style='height:0.6rem;'></div>", unsafe_allow_html=True)

# Visualisasi 1: Pola Permintaan per Jam
st.subheader("1. Pola Permintaan Sewa Sepeda per Jam (00:00 – 23:00)")
hourly = filtered.groupby(["Hour", "Seasons"], as_index=False)["Rented_Bike_Count"].mean()
fig, ax = plt.subplots(figsize=(11, 4.1), dpi=120)
for season in ["Spring", "Summer", "Autumn", "Winter"]:
    sub = hourly[hourly["Seasons"] == season]
    if not sub.empty:
        ax.plot(
            sub["Hour"], sub["Rented_Bike_Count"],
            marker="o", markersize=4.5, linewidth=2.4,
            label=season, color=SEASON_COLORS[season],
        )
if hour_range[0] <= 8 <= hour_range[1]:
    ax.axvline(8, color="#64748B", linestyle=":", linewidth=1.2)
if hour_range[0] <= 18 <= hour_range[1]:
    ax.axvline(18, color="#64748B", linestyle=":", linewidth=1.2)
ax.set_xticks(range(hour_range[0], hour_range[1] + 1))
ax.set_title("Rata-rata Penyewaan Sepeda per Jam di Setiap Musim", fontweight="bold", pad=10)
ax.set_xlabel("Jam (0 – 23)")
ax.set_ylabel("Rata-rata Sepeda Disewa (Unit)")
ax.legend(
    facecolor=PALETTE["surface_alt"], edgecolor=PALETTE["border"],
    labelcolor=PALETTE["text"], frameon=True, ncol=4, loc="upper left",
)
style_dark_axes(ax, fig)
plt.tight_layout()
st.pyplot(fig, use_container_width=True)
plt.close(fig)

# Visualisasi 2: Pengaruh Musim & Suhu (2 kolom)
st.subheader("2. Distribusi per Musim & Hubungan Suhu Udara")
col_a, col_b = st.columns(2, gap="medium")
with col_a:
    fig, ax = plt.subplots(figsize=(6.2, 4.1), dpi=120)
    order = [s for s in ["Spring", "Summer", "Autumn", "Winter"] if s in filtered["Seasons"].unique()]
    sns.boxplot(
        data=filtered, x="Seasons", y="Rented_Bike_Count",
        hue="Seasons", order=order, palette=SEASON_COLORS, legend=False,
        fliersize=2.2, linewidth=1.2, ax=ax
    )
    ax.set_title("Distribusi Permintaan per Musim", fontweight="bold", pad=10)
    ax.set_xlabel("Musim")
    ax.set_ylabel("Jumlah Sepeda Disewa (Unit)")
    style_dark_axes(ax, fig)
    plt.tight_layout()
    st.pyplot(fig, use_container_width=True)
    plt.close(fig)

with col_b:
    fig, ax = plt.subplots(figsize=(6.2, 4.1), dpi=120)
    sample_df = filtered.sample(min(1800, len(filtered)), random_state=42)
    sc = ax.scatter(
        sample_df["Temperature_C"], sample_df["Rented_Bike_Count"],
        c=sample_df["Humidity_Pct"], cmap="cool", alpha=0.65, s=22, edgecolors="none"
    )
    cbar = plt.colorbar(sc, ax=ax)
    cbar.set_label("Kelembapan (%)", color=PALETTE["text"], fontsize=9)
    cbar.ax.yaxis.set_tick_params(color=PALETTE["muted"], labelcolor=PALETTE["muted"])
    ax.set_title("Suhu (°C) vs Jumlah Sepeda Disewa", fontweight="bold", pad=10)
    ax.set_xlabel("Suhu (°C)")
    ax.set_ylabel("Jumlah Sepeda Disewa (Unit)")
    style_dark_axes(ax, fig)
    plt.tight_layout()
    st.pyplot(fig, use_container_width=True)
    plt.close(fig)

# Visualisasi 3: Matriks Korelasi
st.subheader("3. Korelasi Antarvariabel Cuaca & Permintaan")
num_cols = filtered.select_dtypes(include="number").columns
corr = filtered[num_cols].corr()
corr_display = corr.rename(index=SHORT_LABELS, columns=SHORT_LABELS)
fig, ax = plt.subplots(figsize=(9.8, 5.8), dpi=120)
fig.patch.set_facecolor(PALETTE["surface"])
ax.set_facecolor(PALETTE["surface"])
mask = np.triu(np.ones_like(corr_display, dtype=bool), k=1)
hm = sns.heatmap(
    corr_display, mask=mask, annot=True, fmt=".2f", cmap="mako",
    vmin=-1, vmax=1, linewidths=0.6, linecolor=PALETTE["bg"],
    annot_kws={"size": 8.5, "weight": "semibold"}, ax=ax
)
ax.set_title("Matriks Korelasi Variabel Numerik", fontweight="bold", pad=12, color=PALETTE["text"])
ax.set_xticklabels(ax.get_xticklabels(), rotation=32, ha="right", color=PALETTE["text"], fontsize=9)
ax.set_yticklabels(ax.get_yticklabels(), rotation=0, color=PALETTE["text"], fontsize=9)
cbar = hm.collections[0].colorbar
cbar.ax.yaxis.set_tick_params(color=PALETTE["text"], labelcolor=PALETTE["text"])
plt.tight_layout()
st.pyplot(fig, use_container_width=True)
plt.close(fig)

st.info(
    "Catatan: Puncak permintaan terjadi pada jam komuter pagi (**08:00**) dan sore (**18:00**). "
    "**Temperature_C** (+0.54) dan **Hour** (+0.41) paling kuat berkorelasi positif dengan penyewaan, "
    "namun korelasi bukan menunjukkan hubungan sebab-akibat."
)

# Sampel Data & Statistik Deskriptif dalam expander rapi di bagian bawah
with st.expander("📋 Lihat Sampel Data & Statistik Deskriptif"):
    st.markdown("**Sampel 15 Baris Pertama**")
    st.dataframe(filtered.head(15), use_container_width=True, hide_index=True)
    st.markdown("**Statistik Deskriptif Variabel Numerik**")
    st.dataframe(
        filtered[num_cols].describe().T[["count", "mean", "std", "min", "50%", "max"]].round(2),
        use_container_width=True,
    )

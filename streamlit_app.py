import streamlit as st
from theme import inject_theme

st.set_page_config(
    page_title="SeoulPulse Mobility — Prediksi Sewa Sepeda Seoul",
    page_icon="🚲",
    layout="wide",
    initial_sidebar_state="expanded",
)

inject_theme()

# Struktur 3 halaman mengikuti contoh dosen (app-ipk)
halaman_utama = st.Page("halaman_utama.py", title="Beranda & Evaluasi Model", icon="🏙️")
hal_1 = st.Page("hal_1.py", title="EDA Mobilitas", icon="📡")
hal_2 = st.Page("hal_2.py", title="Prediksi Permintaan", icon="🚲")

pg = st.navigation([halaman_utama, hal_1, hal_2])
pg.run()

# SeoulPulse Mobility — Prediksi Permintaan Sewa Sepeda Seoul

**Mahasiswa:** Muhammad Lutfi  
**Dataset:** [UCI Seoul Bike Sharing Demand (ID 560)](https://archive.ics.uci.edu/dataset/560/seoul+bike+sharing+demand)  
**Framework:** Streamlit (Multipage Navigation 3 Halaman mengikuti contoh `app-ipk`) & Scikit-Learn

## Struktur Aplikasi
- `streamlit_app.py` — Entry point multipage (`st.navigation` 3 halaman persis contoh dosen)
- `halaman_utama.py` — Beranda asimetris: Business & Data Problem, Kamus Fitur, & Evaluasi Perbandingan 2 Model terintegrasi
- `hal_1.py` — Halaman Exploratory Data Analysis (EDA) dengan panel filter di sidebar
- `hal_2.py` — Halaman Prediksi Permintaan Sepeda dengan layout *split-screen* kiri-kanan & rekomendasi armada
- `train_model.py` — Skrip pelatihan Pipeline, 5-Fold CV, perbandingan 2 model, & serialisasi `model_seoul_bike.pkl`
- `theme.py` & `.streamlit/config.toml` — Tema visual *Seoul Smart-City Midnight Dark* (self-contained)

## Cara Menjalankan Lokal
```bash
pip install -r requirements.txt
streamlit run streamlit_app.py
```

## Cara Deploy ke Streamlit Community Cloud
1. Unggah seluruh isi folder ini ke repositori GitHub publik.
2. Buka [share.streamlit.io](https://share.streamlit.io), pilih repositori Anda, branch `main`, dan main file path `streamlit_app.py` (Python 3.11).
3. Klik **Deploy**.

---

## Jawaban Soal UAS (Siap Salin ke Halaman Presentasi)

### 1. Business Problem dan Data Problem
- **Business Problem:** Pengelola layanan berbagi sepeda publik (*bike sharing*) di Seoul perlu menjaga ketersediaan sepeda yang seimbang di setiap stasiun. Fluktuasi jam sibuk komuter, pergantian musim, serta kondisi cuaca (suhu ekstrem, hujan, salju) sering memicu kekurangan unit saat puncak permintaan atau penumpukan sepeda saat sepi. Model prediksi per jam membantu operasional mengatur redistribusi armada dan jadwal perawatan secara proaktif.
- **Data Problem:** Memprediksi variabel target numerik kontinu `Rented_Bike_Count` (jumlah sepeda disewa per jam, rentang 0–3.556 unit) berdasarkan 12 fitur (9 fitur numerik waktu & cuaca serta 3 fitur kategorikal: `Seasons`, `Holiday`, `Functioning_Day`) pada 8.760 baris observasi (0 *missing values*) menggunakan **Supervised Regression** dengan pipeline `OneHotEncoder`.

### 2. Algoritma yang Digunakan untuk Pemodelan
Dilakukan perbandingan **dua algoritma ensemble regresi** di dalam scikit-learn `Pipeline` pada pembagian 80% data latih (7.008 baris) dan 20% data uji (1.752 baris) dengan 5-Fold Cross-Validation:
1. **Random Forest Regressor** (model pembanding)
2. **HistGradientBoosting Regressor** (**model terpilih untuk serialisasi** ke `model_seoul_bike.pkl`)

### 3. Hasil Evaluasi Model
| Algoritma | R² Score (Test) | RMSE (Unit) | MAE (Unit) | 5-Fold CV R² |
| :--- | :---: | :---: | :---: | :---: |
| Random Forest Regressor | 0.8624 | 239.48 | 145.11 | 0.8717 ± 0.0079 |
| **HistGradientBoosting Regressor (Terpilih)** | **0.8768** | **226.53** | **139.51** | **0.8848 ± 0.0089** |

### 4. URL Aplikasi dan URL GitHub
- **URL Aplikasi (Streamlit Community Cloud):** `[Isi setelah deploy ke Streamlit Cloud]`
- **URL GitHub:** `[Isi URL repositori GitHub Anda]`

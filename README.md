# 🌱 Smart Onion Dryer
 
Dashboard monitoring pengeringan bawang merah berbasis IoT dan Machine Learning, dibuat dengan Streamlit.
 
## ✨ Fitur
 
- Monitoring suhu, kelembapan, dan berat bawang
- Grafik riwayat suhu dan kelembapan
- Prediksi suhu dan kelembapan (XGBoost, dari backend)
- Status kipas
- Unduh riwayat data dalam format CSV
- Mode Simulasi untuk mencoba tanpa backend
 
## 🛠️ Teknologi
 
Python, Streamlit, Pandas, Plotly, Requests
 
## 🚀 Cara Menjalankan
 
```bash
pip install streamlit pandas plotly requests
streamlit run app.py
```
 
Buka `http://localhost:8501`, lalu pilih sumber data di sidebar: **Simulasi** atau **API Backend**.
 
> Mode Simulasi menampilkan data acak, bukan data sensor atau hasil prediksi asli.
 

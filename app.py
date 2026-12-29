
import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import requests
import random
from datetime import datetime, timedelta

# ==========================================
# 1. KONFIGURASI HALAMAN
# ==========================================

st.set_page_config(
    page_title="Smart Onion Dryer",
    page_icon="🌱",
    layout="wide"
)

# ==========================================
# 2. DESAIN DARK MODE HITAM DAN HIJAU
# ==========================================

st.markdown("""
<style>
    .stApp {
        background-color: #0B120E;
        color: #FFFFFF;
    }

    [data-testid="stSidebar"] {
        background-color: #111C15;
    }

    .main-title {
        font-size: 30px;
        font-weight: bold;
        color: #8BE28D;
    }

    .sub-title {
        color: #A5B5A8;
        font-size: 14px;
    }

    div[data-testid="stMetric"] {
        background-color: #17251B;
        border: 1px solid #294832;
        padding: 18px;
        border-radius: 12px;
    }

    div[data-testid="stMetricLabel"] {
        color: #A5B5A8;
    }

    div[data-testid="stMetricValue"] {
        color: #8BE28D;
    }

    h1, h2, h3 {
        color: #8BE28D;
    }

    .stButton button {
        background-color: #246B3A;
        color: white;
        border-radius: 8px;
        border: none;
    }

    .stButton button:hover {
        background-color: #328B4C;
        color: white;
    }
</style>
""", unsafe_allow_html=True)


# ==========================================
# 3. SIDEBAR
# ==========================================

st.sidebar.markdown("## 🌱 SMART ONION DRYER")
st.sidebar.caption("IoT Monitoring System")
st.sidebar.divider()

st.sidebar.subheader("Pengaturan Sistem")

mode = st.sidebar.selectbox(
    "Sumber Data",
    ["Simulasi", "API Backend"]
)

api_url = st.sidebar.text_input(
    "Alamat Backend API",
    "http://localhost:8000"
)

st.sidebar.caption(
    "Pilih Simulasi untuk mencoba dashboard "
    "tanpa backend."
)

if st.sidebar.button("🔄 Refresh Data"):
    st.rerun()

st.sidebar.divider()
st.sidebar.caption("Smart Onion Dryer")
st.sidebar.caption("Monitoring Pengeringan Bawang Merah")


# ==========================================
# 4. DATA SIMULASI
# ==========================================

def get_simulation_data():

    now = datetime.now()

    temperature = round(random.uniform(36, 40), 1)
    humidity = round(random.uniform(55, 70), 1)
    weight = round(random.uniform(450, 500), 1)

    predicted_temperature = round(
        temperature + random.uniform(0.1, 1.5), 1
    )

    predicted_humidity = round(
        humidity - random.uniform(0.5, 2.5), 1
    )

    fan_status = random.choice(["ON", "OFF"])

    history = []

    for i in range(20):
        time = now - timedelta(minutes=19-i)

        history.append({
            "timestamp": time,
            "temperature": round(
                random.uniform(35, 40), 1
            ),
            "humidity": round(
                random.uniform(55, 70), 1
            ),
            "weight": round(
                random.uniform(450, 500), 1
            )
        })

    return {
        "temperature": temperature,
        "humidity": humidity,
        "weight": weight,
        "fan_status": fan_status,
        "timestamp": now,
        "predicted_temperature": predicted_temperature,
        "predicted_humidity": predicted_humidity,
        "prediction_time": "10 menit ke depan",
        "history": history
    }


# ==========================================
# 5. MENGAMBIL DATA DARI BACKEND
# ==========================================

def get_api_data():

    try:
        # Mengambil data sensor terbaru
        latest_response = requests.get(
            f"{api_url}/sensor/latest",
            timeout=5
        )
        latest_response.raise_for_status()
        latest = latest_response.json()

        # Mengambil hasil prediksi XGBoost
        prediction_response = requests.get(
            f"{api_url}/prediction/latest",
            timeout=5
        )
        prediction_response.raise_for_status()
        prediction = prediction_response.json()

        # Mengambil riwayat sensor
        history_response = requests.get(
            f"{api_url}/sensor/history",
            timeout=5
        )
        history_response.raise_for_status()
        history_data = history_response.json()

        if isinstance(history_data, dict):
            history_data = history_data.get("data", [])

        if not isinstance(history_data, list):
            history_data = []

        return {
            "temperature": latest["temperature"],
            "humidity": latest["humidity"],
            "weight": latest["weight"],
            "fan_status": latest["fan_status"],
            "timestamp": latest["timestamp"],

            "predicted_temperature":
                prediction["predicted_temperature"],

            "predicted_humidity":
                prediction["predicted_humidity"],

            "prediction_time":
                prediction.get(
                    "prediction_time",
                    "10 menit ke depan"
                ),

            "history": history_data
        }

    except requests.exceptions.RequestException as e:
        st.error(f"Gagal terhubung ke backend: {e}")
        return None

    except (KeyError, ValueError, TypeError) as e:
        st.error(f"Format data backend tidak sesuai: {e}")
        return None


# ==========================================
# 6. MEMILIH SUMBER DATA
# ==========================================

if mode == "Simulasi":

    data = get_simulation_data()
    connection_status = "MODE SIMULASI"

else:

    data = get_api_data()
    connection_status = "API BACKEND"

if data is None:
    st.warning(
        "Data belum tersedia. Pastikan backend berjalan "
        "dan format API sudah sesuai."
    )
    st.stop()


# ==========================================
# 7. HEADER DASHBOARD
# ==========================================

col_title, col_status = st.columns([4, 1])

with col_title:

    st.markdown(
        '<div class="main-title">'
        '🌱 SMART ONION DRYER'
        '</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="sub-title">'
        'Dashboard Monitoring Pengeringan Bawang Merah'
        '</div>',
        unsafe_allow_html=True
    )

with col_status:
    st.success(connection_status)

st.divider()


# ==========================================
# 8. MONITORING SENSOR
# ==========================================

st.subheader("📊 Monitoring Sensor")

col1, col2, col3 = st.columns(3)

with col1:
    st.metric(
        label="🌡️ Suhu",
        value=f"{float(data['temperature']):.1f} °C"
    )

with col2:
    st.metric(
        label="💧 Kelembapan",
        value=f"{float(data['humidity']):.1f} %"
    )

with col3:
    st.metric(
        label="⚖️ Berat Bawang",
        value=f"{float(data['weight']):.1f} g"
    )

st.caption(
    f"Data terakhir: {data['timestamp']}"
)


# ==========================================
# 9. GRAFIK MONITORING SENSOR
# ==========================================

st.divider()
st.subheader("📈 Grafik Monitoring Sensor")

history_df = pd.DataFrame(data["history"])

if not history_df.empty:

    required_columns = [
        "timestamp",
        "temperature",
        "humidity"
    ]

    if all(
        col in history_df.columns
        for col in required_columns
    ):

        history_df["timestamp"] = pd.to_datetime(
            history_df["timestamp"]
        )

        tab1, tab2 = st.tabs([
            "🌡️ Grafik Suhu",
            "💧 Grafik Kelembapan"
        ])

        # Grafik suhu
        with tab1:

            fig_temp = go.Figure()

            fig_temp.add_trace(go.Scatter(
                x=history_df["timestamp"],
                y=history_df["temperature"],
                mode="lines+markers",
                name="Suhu",
                line=dict(
                    color="#8BE28D",
                    width=3
                )
            ))

            fig_temp.update_layout(
                template="plotly_dark",
                paper_bgcolor="#0B120E",
                plot_bgcolor="#17251B",
                xaxis_title="Waktu",
                yaxis_title="Suhu (°C)",
                margin=dict(
                    l=20, r=20, t=30, b=20
                )
            )

            st.plotly_chart(
                fig_temp,
                use_container_width=True
            )

        # Grafik kelembapan
        with tab2:

            fig_humidity = go.Figure()

            fig_humidity.add_trace(go.Scatter(
                x=history_df["timestamp"],
                y=history_df["humidity"],
                mode="lines+markers",
                name="Kelembapan",
                line=dict(
                    color="#48C9B0",
                    width=3
                )
            ))

            fig_humidity.update_layout(
                template="plotly_dark",
                paper_bgcolor="#0B120E",
                plot_bgcolor="#17251B",
                xaxis_title="Waktu",
                yaxis_title="Kelembapan (%)",
                margin=dict(
                    l=20, r=20, t=30, b=20
                )
            )

            st.plotly_chart(
                fig_humidity,
                use_container_width=True
            )

    else:

        st.warning(
            "Format riwayat harus memiliki kolom "
            "timestamp, temperature, dan humidity."
        )

else:

    st.info("Belum ada riwayat data sensor.")


# ==========================================
# 10. PREDIKSI XGBOOST
# ==========================================

st.divider()
st.subheader("🤖 Prediksi XGBoost")

pred1, pred2 = st.columns(2)

with pred1:

    st.metric(
        label="Prediksi Suhu",
        value=(
            f"{float(data['predicted_temperature']):.1f} °C"
        )
    )

with pred2:

    st.metric(
        label="Prediksi Kelembapan",
        value=(
            f"{float(data['predicted_humidity']):.1f} %"
        )
    )

st.caption(
    f"Waktu prediksi: {data['prediction_time']}"
)


# ==========================================
# 11. STATUS KIPAS
# ==========================================

st.divider()
st.subheader("🌀 Status Kipas")

fan = str(data["fan_status"]).upper()

if fan == "ON":

    st.success("🟢 KIPAS MENYALA")

elif fan == "OFF":

    st.warning("⚪ KIPAS MATI")

else:

    st.info(f"Status kipas: {fan}")

st.caption(
    "Mode kontrol: Otomatis melalui Decision Logic"
)


# ==========================================
# 12. RIWAYAT DATA SENSOR
# ==========================================

st.divider()
st.subheader("📋 Riwayat Data Sensor")

if not history_df.empty:

    st.dataframe(
        history_df,
        use_container_width=True,
        hide_index=True
    )

    csv = history_df.to_csv(
        index=False
    ).encode("utf-8")

    st.download_button(
        label="⬇️ Download Riwayat Data (CSV)",
        data=csv,
        file_name="riwayat_sensor_bawang.csv",
        mime="text/csv"
    )

else:

    st.info("Belum ada data untuk ditampilkan.")


# ==========================================
# 13. FOOTER
# ==========================================

st.divider()

st.markdown(
    """
    <center>
        <p style="color:#829688;">
            Smart Onion Dryer | IoT & Machine Learning
        </p>
        <p style="color:#829688;">
            Dashboard Monitoring Pengeringan Bawang Merah
        </p>
    </center>
    """,
    unsafe_allow_html=True
)

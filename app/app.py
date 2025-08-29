# app/app.py
import streamlit as st
import pandas as pd
import os
from logic import process_pipeline
from charts import plot_annual, plot_monthly, plot_daily, plot_seasonal

# -------------------------
# Streamlit Page Config
# -------------------------
st.set_page_config(
    page_title="NYC Temperature Dashboard (MVP)",
    layout="wide"
)

st.title("🌡️ NYC Temperature Dashboard (MVP)")

# -------------------------
# Resolve File Path
# -------------------------
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_PATH = os.path.join(BASE_DIR, "data", "nyc_temp_data.csv")

# -------------------------
# Load Data Function
# -------------------------
@st.cache_data
def load_data():
    if not os.path.exists(DATA_PATH):
        st.error(f"❌ CSV file not found at: {DATA_PATH}")
        return pd.DataFrame()

    try:
        df = pd.read_csv(DATA_PATH, sep=",", engine="python")
    except Exception as e:
        st.error(f"⚠️ Error reading CSV: {e}")
        return pd.DataFrame()

    return df

# -------------------------
# Load Dataset
# -------------------------
df = load_data()
if df.empty:
    st.stop()

# -------------------------
# Sidebar Equipment Parameters
# -------------------------
st.sidebar.header("⚙️ Equipment Parameters")

equip_mode = st.sidebar.radio("Equipment Type", ["Heating", "Cooling"])

hours_mode = st.sidebar.radio(
    "Occupied Hours Setting",
    ["Default (6 AM – 6 PM)", "Custom"]
)

if hours_mode == "Default (6 AM – 6 PM)":
    occ_start, occ_end = 6, 18
else:
    occ_start = st.sidebar.number_input("Start Hour", min_value=0, max_value=23, value=6)
    occ_end = st.sidebar.number_input("End Hour", min_value=0, max_value=23, value=18)

# -------------------------
# Run Processing Pipeline
# -------------------------
results = process_pipeline(df, equip_mode, occ_start, occ_end)

annual = results["annual"].reset_index()
annual = annual[annual["Year"] < 2025]  # exclude 2025

monthly = results["monthly"].reset_index()
daily = results["daily"].reset_index()
seasonal = results["seasonal"]

# -------------------------
# KPIs (Summary Cards)
# -------------------------
st.markdown("### 📌 Key Metrics")

avg_value = annual[equip_mode].mean() if equip_mode in annual.columns else 0
total_hours = annual[equip_mode].sum() if equip_mode in annual.columns else 0
years_covered = f"{annual['Year'].min()} – {annual['Year'].max()}"

col1, col2, col3 = st.columns(3)

with col1:
    st.metric(f"⏱️ Total {equip_mode} Hours", f"{total_hours:,}")

with col2:
    st.metric(f"📊 Avg Annual {equip_mode}", f"{avg_value:.0f}")

with col3:
    st.metric("📅 Years Covered", years_covered)

# -------------------------
# Annual Results
# -------------------------
st.subheader(f"📊 Annual {equip_mode} Hours (Excluding 2025)")
st.dataframe(annual[["Year", equip_mode]] if equip_mode in annual.columns else annual)
annual_fig = plot_annual(annual, equip_mode)
if annual_fig:
    st.plotly_chart(annual_fig, use_container_width=True)

# -------------------------
# Monthly Results
# -------------------------
st.subheader(f"📅 Monthly {equip_mode} Hours")
monthly_fig = plot_monthly(monthly, equip_mode)
if monthly_fig:
    st.plotly_chart(monthly_fig, use_container_width=True)

# -------------------------
# Daily Results (Sample Year)
# -------------------------
st.subheader(f"📆 Daily {equip_mode} Hours (Sample Year)")

years_available = annual["Year"].unique()
year_choice = st.selectbox("Select Year (Daily View)", years_available)
daily_fig = plot_daily(daily, year_choice, equip_mode)
if daily_fig:
    st.plotly_chart(daily_fig, use_container_width=True)

# -------------------------
# Seasonal Results
# -------------------------
st.subheader(f"🍂 Seasonal {equip_mode} Hours")

season_year_choice = st.selectbox("Select Year (Seasonal View)", ["All Years"] + list(years_available))

if season_year_choice == "All Years":
    seasonal_fig = plot_seasonal(seasonal, equip_mode)
    if seasonal_fig:
        st.plotly_chart(seasonal_fig, use_container_width=True)
else:
    seasonal_fig = plot_seasonal(seasonal, equip_mode, int(season_year_choice))
    if seasonal_fig:
        st.plotly_chart(seasonal_fig, use_container_width=True)

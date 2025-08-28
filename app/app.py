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
    page_title="NYC Heating and Cooling Dashboard",
    layout="wide"
)

st.title("NYC Heating and Cooling Dashboard")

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
# Run Processing Pipeline
# -------------------------
results = process_pipeline(df)
annual = results["annual"].reset_index()
monthly = results["monthly"].reset_index()
daily = results["daily"].reset_index()
seasonal = results["seasonal"]

# -------------------------
# KPIs (Summary Cards)
# -------------------------
st.markdown("### Key Metrics")

total_heating = annual["Heating"].sum()
total_cooling = annual["Cooling"].sum()
years_covered = f"{annual['Year'].min()} – {annual['Year'].max()}"

col1, col2, col3 = st.columns(3)

with col1:
    st.metric("Total Heating Hours", f"{total_heating:,}")

with col2:
    st.metric("Total Cooling Hours", f"{total_cooling:,}")

with col3:
    st.metric("Years Covered", years_covered)

# -------------------------
# Annual Results
# -------------------------
st.subheader("Annual Operating Hours")
st.dataframe(annual)
st.plotly_chart(plot_annual(annual), use_container_width=True)

# -------------------------
# Monthly Results
# -------------------------
st.subheader("Monthly Operating Hours")
st.plotly_chart(plot_monthly(monthly), use_container_width=True)

# -------------------------
# Daily Results (Sample Year)
# -------------------------
st.subheader("Daily Operating Hours (Sample Year)")

years_available = annual["Year"].unique()
year_choice = st.selectbox("Select Year (Daily View)", years_available)
st.plotly_chart(plot_daily(daily, year_choice), use_container_width=True)

# -------------------------
# Seasonal Results
# -------------------------
st.subheader("Seasonal Operating Hours")

season_year_choice = st.selectbox("Select Year (Seasonal View)", ["All Years"] + list(years_available))

if season_year_choice == "All Years":
    st.plotly_chart(plot_seasonal(seasonal), use_container_width=True)
else:
    st.plotly_chart(plot_seasonal(seasonal, int(season_year_choice)), use_container_width=True)

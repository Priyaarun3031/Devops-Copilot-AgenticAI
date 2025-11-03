import streamlit as st
import pandas as pd
import requests
import time
import plotly.express as px

st.set_page_config(page_title="DevOps Copilot Dashboard", layout="wide")

st.title("🧩 DevOps Copilot Dashboard")
st.markdown("### Real-Time Jenkins Build Insights + AI Log Summaries")

# --- Sidebar ---
st.sidebar.header("🧠 Controls")
refresh = st.sidebar.checkbox("Auto Refresh every 10 s", value=False)

# --- Fetch logs or metrics from backend ---
backend_url = "http://localhost:8501"

def get_latest_summary():
    try:
        r = requests.get(f"{backend_url}/latest_summary")
        if r.status_code == 200:
            return r.json()
    except Exception:
        return None

def get_build_history():
    try:
        r = requests.get(f"{backend_url}/build_history")
        if r.status_code == 200:
            return pd.DataFrame(r.json())
    except Exception:
        return pd.DataFrame()

# --- Main Layout ---
col1, col2 = st.columns([2, 1])

with col1:
    st.subheader("📊 Jenkins Build Trend")
    dataset = get_build_history()
    if not dataset.empty:
        chart = px.bar(dataset, x="build_id", y="status",
                       color="status", title="Recent Builds")
        st.plotly_chart(chart, use_container_width=True)
    else:
        st.info("No build data yet. Run a Jenkins job first.")

with col2:
    st.subheader("🧠 Latest AI Summary")
    summary = get_latest_summary()
    if summary:
        st.success(summary.get("summary", "No summary available."))
        st.caption(f"Timestamp: {summary.get('timestamp', '—')}")
    else:
        st.warning("Waiting for AI summaries to appear…")

# --- Auto-refresh loop ---
if refresh:
    time.sleep(10)
    st.rerun()

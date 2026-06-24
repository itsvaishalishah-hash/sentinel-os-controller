"""
Language: Python 3.14.5
Key Libraries: streamlit, psutil, pandas
Purpose: Extract live OS hardware metrics and render sparkline trends.
Book: Build a DevOps Monitoring Dashboard with Python and Streamlit
"""

import streamlit as st
import json
import os
import time
import pandas as pd
import psutil
from collections import deque

# 1. Page Configuration
st.set_page_config(
    page_title="Sentinel OS",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded",
)

CONFIG_FILE = "config.json"

# Initialize Session State for configuration URLs
if "network_urls" not in st.session_state:
    st.session_state["network_urls"] = pd.DataFrame(
        [{"Target URL": "https://sharanamshah.com"}]
    )

# Initialize Session State for Hardware History Buffers
if "cpu_history" not in st.session_state:
    st.session_state["cpu_history"] = deque(maxlen=60)
if "ram_history" not in st.session_state:
    st.session_state["ram_history"] = deque(maxlen=60)
if "disk_history" not in st.session_state:
    st.session_state["disk_history"] = deque(maxlen=60)

# 2. Construct the Application Header
col_logo, col_title = st.columns([1, 10])
with col_logo:
    st.image("https://img.icons8.com/fluency/96/shield.png", width=70)
with col_title:
    st.title("Sentinel OS Controller")
    st.markdown("### Unified Systems Telemetry and Automated Alerting")
st.markdown("---")

# 3. Establish the Sidebar Context Manager
with st.sidebar:
    st.header("⚙️ Configuration Console")
    st.subheader("Active Modules")
    enable_telemetry = st.checkbox("Monitor Hardware Telemetry", value=True)
    enable_network = st.checkbox("Monitor Network Health", value=True)
    enable_router = st.checkbox("Automate File Routing", value=False)

    if enable_network:
        st.markdown("---")
        st.subheader("🌐 Network Targets")
        edited_urls = st.data_editor(
            st.session_state["network_urls"], num_rows="dynamic", width="stretch"
        )
        st.session_state["network_urls"] = edited_urls

    source_dir = ""
    archive_dir = ""
    if enable_router:
        st.markdown("---")
        st.subheader("📁 Routing Paths")
        source_dir = st.text_input(
            "Source Directory", placeholder="C:\\Users\\Downloads"
        )
        archive_dir = st.text_input(
            "Archive Directory", placeholder="C:\\Archives\\Documents"
        )

    st.markdown("---")
    st.subheader("🔐 Alerting Webhook")
    webhook_url = st.text_input("External Webhook URL", type="password")
    st.markdown("---")

    if st.button("Save Configuration", width="stretch"):
        rules_payload = {
            "modules": {
                "telemetry": enable_telemetry,
                "network": enable_network,
                "router": enable_router,
            },
            "network_targets": st.session_state["network_urls"]["Target URL"].tolist(),
            "routing": {"source": source_dir, "archive": archive_dir},
            "webhook_secure": True if webhook_url else False,
        }
        try:
            with open(CONFIG_FILE, "w") as f:
                json.dump(rules_payload, f, indent=4)
            st.success("Rules committed to config.json safely.")
        except Exception as e:
            st.error(f"Failed to write configuration: {e}")

# 4. Build the Main Workspace Dashboard
if enable_telemetry:
    st.subheader("📊 Live Hardware Telemetry")

    # Extract Live Metrics
    # Using interval=None prevents blocking the UI thread
    current_cpu = psutil.cpu_percent(interval=None)
    current_ram = psutil.virtual_memory().percent
    current_disk = psutil.disk_usage("/").percent

    # Append to History Buffers
    st.session_state["cpu_history"].append(current_cpu)
    st.session_state["ram_history"].append(current_ram)
    st.session_state["disk_history"].append(current_disk)

    # Render Hardware Grid
    col_cpu, col_ram, col_disk = st.columns(3)

    with col_cpu:
        st.metric(label="CPU Utilization", value=f"{current_cpu}%")
        st.line_chart(list(st.session_state["cpu_history"]), height=150)

    with col_ram:
        st.metric(label="RAM Allocation", value=f"{current_ram}%")
        st.line_chart(list(st.session_state["ram_history"]), height=150)

    with col_disk:
        st.metric(label="Root Disk Space", value=f"{current_disk}%")
        st.line_chart(list(st.session_state["disk_history"]), height=150)

    st.markdown("---")

st.subheader("🌍 Domain Health & SSL Expiration")
network_placeholder = st.empty()
network_placeholder.info("Network monitoring engine is currently in standby mode.")
st.markdown("---")

st.subheader("🛡️ Background Daemon Feed")
daemon_placeholder = st.empty()
daemon_placeholder.code("Awaiting background engine connection...", language="json")
st.markdown("---")

# 5. Live Refresh Trigger
col_space, col_refresh = st.columns([8, 2])
with col_refresh:
    if st.button("Refresh Dashboard Data", type="primary"):
        st.rerun()

# 6. Mandatory Authorship Footer
st.markdown(
    """<div style='text-align: center; margin-top: 50px; color: #888888; font-size: 14px;'>
Build a DevOps Monitoring Dashboard with Python and Streamlit<br>
&copy; 2026 Sharanam and Vaishali Shah
</div>""",
    unsafe_allow_html=True,
)

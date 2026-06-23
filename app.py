"""
Language: Python 3.14.5
Key Libraries: streamlit, watchdog, psutil, requests, pandas
Purpose: Construct the visual interface shell and establish the JSON state manager.
Book: Build a DevOps Monitoring Dashboard with Python and Streamlit
"""

import streamlit as st
import json
import os
import time
import pandas as pd

# 1. Page Configuration (Must be first)
st.set_page_config(
    page_title="Sentinel OS",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Define the absolute path for our state file
CONFIG_FILE = "config.json"

# Initialize default session state for network URLs if empty
if "network_urls" not in st.session_state:
    st.session_state["network_urls"] = pd.DataFrame(
        [{"Target URL": "https://sharanamshah.com"}]
    )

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

    # Master Toggles
    st.subheader("Active Modules")
    enable_telemetry = st.checkbox("Monitor Hardware Telemetry", value=True)
    enable_network = st.checkbox("Monitor Network Health", value=True)
    enable_router = st.checkbox("Automate File Routing", value=False)

    # Conditional Network Panel
    if enable_network:
        st.markdown("---")
        st.subheader("🌐 Network Targets")
        edited_urls = st.data_editor(
            st.session_state["network_urls"],
            num_rows="dynamic",
            use_container_width=True,
        )
        st.session_state["network_urls"] = edited_urls

    # Conditional File Router Panel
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

    # Security Configuration
    st.markdown("---")
    st.subheader("🔐 Alerting Webhook")
    webhook_url = st.text_input("External Webhook URL", type="password")

    st.markdown("---")

    # The State Manager Save Trigger
    if st.button("Save Configuration", use_container_width=True):
        # Package the state into a dictionary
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

        # Serialize and write to physical disk
        try:
            with open(CONFIG_FILE, "w") as f:
                json.dump(rules_payload, f, indent=4)
            st.success("Rules committed to config.json safely.")
        except Exception as e:
            st.error(f"Failed to write configuration: {e}")

# 4. Build the Main Workspace Dashboard
st.subheader("📊 Live Hardware Telemetry")

# Hardware Grid Placeholders
col_cpu, col_ram, col_disk = st.columns(3)
with col_cpu:
    st.metric(label="CPU Utilization", value="-- %", delta="Standby")
with col_ram:
    st.metric(label="RAM Allocation", value="-- %", delta="Standby")
with col_disk:
    st.metric(label="Root Disk Space", value="-- GB", delta="Standby")

st.markdown("---")

st.subheader("🌍 Domain Health & SSL Expiration")
# Network Grid Placeholder
network_placeholder = st.empty()
network_placeholder.info("Network monitoring engine is currently in standby mode.")

st.markdown("---")

st.subheader("🛡️ Background Daemon Feed")
# Daemon Status Placeholder
daemon_placeholder = st.empty()
daemon_placeholder.code("Awaiting background engine connection...", language="json")

st.markdown("---")

# 5. Live Refresh Trigger
col_space, col_refresh = st.columns([8, 2])
with col_refresh:
    if st.button("Refresh Dashboard Data", type="primary"):
        st.rerun()

# Mandatory Authorship Footer
st.markdown(
    """<div style='text-align: center; margin-top: 50px; color: #888888; font-size: 14px;'>
Build a DevOps Monitoring Dashboard with Python and Streamlit<br>
&copy; 2026 Sharanam and Vaishali Shah
</div>""",
    unsafe_allow_html=True,
)

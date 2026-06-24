"""
Language: Python 3.14.5
Key Libraries: streamlit, psutil, requests, pandas
Purpose: Extract live OS hardware metrics, monitor network uptime, and track SSL expirations.
Book: Build a DevOps Monitoring Dashboard with Python and Streamlit
"""

import streamlit as st
import json
import os
import time
import pandas as pd
import psutil
import requests
import ssl
import socket
from urllib.parse import urlparse
from datetime import datetime, timezone
from collections import deque

# 1. Page Configuration
st.set_page_config(
    page_title="Sentinel OS",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded",
)
CONFIG_FILE = "config.json"

# Initialize Session State
if "network_urls" not in st.session_state:
    initial_urls = [{"Target URL": "https://sharanamshah.com"}]

    # Attempt to read the physical hard drive first
    if os.path.exists(CONFIG_FILE):
        try:
            with open(CONFIG_FILE, "r") as f:
                saved_config = json.load(f)
                if (
                    "network_targets" in saved_config
                    and saved_config["network_targets"]
                ):
                    # Format the saved strings back into dictionary rows for the data editor
                    initial_urls = [
                        {"Target URL": url} for url in saved_config["network_targets"]
                    ]
        except Exception:
            pass

    st.session_state["network_urls"] = pd.DataFrame(initial_urls)

if "cpu_history" not in st.session_state:
    st.session_state["cpu_history"] = deque(maxlen=60)
if "ram_history" not in st.session_state:
    st.session_state["ram_history"] = deque(maxlen=60)
if "disk_history" not in st.session_state:
    st.session_state["disk_history"] = deque(maxlen=60)


# 2. Network Interrogation Helper Function
def check_network(url):
    # 1. Intercept blank envelopes immediately
    if not url or pd.isna(url) or str(url).strip() == "None":
        return {
            "Target Domain": "Empty Rule",
            "Status Code": "Ignored",
            "Latency (ms)": 0,
            "SSL Days": "N/A",
        }

    # 2. Force the valid input into a clean string
    url = str(url).strip()

    result = {
        "Target Domain": url,
        "Status Code": "Offline",
        "Latency (ms)": 0,
        "SSL Days": "N/A",
    }

    # 1. Provide a standard browser disguise
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    }

    try:
        response = requests.get(url, timeout=5, allow_redirects=True, headers=headers)
        # Force the integer into a string to prevent mixed-type columns
        result["Status Code"] = str(response.status_code)
        result["Latency (ms)"] = int(response.elapsed.total_seconds() * 1000)
    except requests.exceptions.RequestException:
        result["Status Code"] = "Timeout/Error"

    if url.startswith("https://"):
        try:
            hostname = urlparse(url).hostname
            ctx = ssl.create_default_context()
            with ctx.wrap_socket(socket.socket(), server_hostname=hostname) as s:
                s.settimeout(5.0)
                s.connect((hostname, 443))
                cert = s.getpeercert()
                expire_date = datetime.strptime(
                    cert["notAfter"], "%b %d %H:%M:%S %Y %Z"
                ).replace(tzinfo=timezone.utc)

                # Force the integer result into a string
                result["SSL Days"] = str(
                    (expire_date - datetime.now(timezone.utc)).days
                )
        except Exception:
            result["SSL Days"] = "Error"
    else:
        result["SSL Days"] = "Not Applicable"

    return result


# 3. Construct the Application Header
col_logo, col_title = st.columns([1, 10])
with col_logo:
    st.image("https://img.icons8.com/fluency/96/shield.png", width=70)
with col_title:
    st.title("Sentinel OS Controller")
    st.markdown("### Unified Systems Telemetry and Automated Alerting")
st.markdown("---")

# 4. Establish the Sidebar Context Manager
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
            st.session_state["network_urls"],
            num_rows="dynamic",
            width="stretch",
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

# 5. Build the Main Workspace Dashboard
if enable_telemetry:
    st.subheader("📊 Live Hardware Telemetry")
    current_cpu = psutil.cpu_percent(interval=None)
    current_ram = psutil.virtual_memory().percent
    current_disk = psutil.disk_usage("/").percent

    st.session_state["cpu_history"].append(current_cpu)
    st.session_state["ram_history"].append(current_ram)
    st.session_state["disk_history"].append(current_disk)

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

if enable_network:
    targets = []
    if os.path.exists(CONFIG_FILE):
        try:
            with open(CONFIG_FILE, "r") as f:
                config_data = json.load(f)
                targets = config_data.get("network_targets", [])
        except Exception:
            pass

    if targets:
        network_results = [check_network(t) for t in targets]
        df = pd.DataFrame(network_results)

        def highlight_ssl(val):
            try:
                # Attempt to read the string as a mathematical integer
                if int(val) < 14:
                    return "color: #ff4b4b; font-weight: bold"
            except (ValueError, TypeError):
                # If it is text like "Error" or "N/A", ignore it safely
                pass
            return ""

        styled_df = df.style.map(highlight_ssl, subset=["SSL Days"])
        network_placeholder.dataframe(styled_df, width="stretch")
    else:
        network_placeholder.info(
            "No network targets configured. Save URLs in the sidebar."
        )
else:
    network_placeholder.info("Network monitoring engine is currently in standby mode.")

st.markdown("---")
st.subheader("🛡️ Background Daemon Feed")
daemon_placeholder = st.empty()
daemon_placeholder.code("Awaiting background engine connection...", language="json")
st.markdown("---")

col_space, col_refresh = st.columns([8, 2])
with col_refresh:
    if st.button("Refresh Dashboard Data", type="primary"):
        st.rerun()

st.markdown(
    """<div style='text-align: center; margin-top: 50px; color: #888888; font-size: 14px;'>
Build a DevOps Monitoring Dashboard with Python and Streamlit<br>
&copy; 2026 Sharanam and Vaishali Shah
</div>""",
    unsafe_allow_html=True,
)

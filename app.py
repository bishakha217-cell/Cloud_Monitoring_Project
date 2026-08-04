import streamlit as st
import pandas as pd
import time
import re
import os

# 📊 PAGE STYLING LAYOUT
st.set_page_config(page_title="Infrastructure Monitor", page_icon="📊", layout="wide")

st.title("📊 Real-Time Infrastructure Monitoring Dashboard")
st.markdown("This dashboard tracks live hardware metrics parsed directly from the system monitoring log.")

LOG_FILE = "monitor.log"

def parse_logs():
    """Parses the monitor.log file safely using flexible value matching."""
    if not os.path.exists(LOG_FILE):
        return pd.DataFrame(columns=["Timestamp", "CPU", "RAM", "Disk", "Network"])
    
    data = []
    
    # Ultra-flexible regex search rules that match ANY timestamp syntax
    pattern = r"STATUS \| CPU: ([\d.]+)% \| RAM: ([\d.]+)% \| Disk: ([\d.]+)% \| Net: (🟢|🔴|⚪)"
    timestamp_pattern = r"(\d{2}:\d{2}:\d{2})|(\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2})"

    with open(LOG_FILE, "r", encoding="utf-8", errors="ignore") as f:
        lines = f.readlines()
        
    # Read the last 30 snapshots to keep graphs clean
    for line in lines[-30:]:
        match = re.search(pattern, line)
        if match:
            # Cleanly extract whatever timestamp structure is found in the log line
            ts_match = re.search(timestamp_pattern, line)
            timestamp = ts_match.group(0) if ts_match else "Live"
            
            cpu = float(match.group(1))
            ram = float(match.group(2))
            disk = float(match.group(3))
            net = "Online" if match.group(4) == "🟢" else "Offline"
            
            data.append([timestamp, cpu, ram, disk, net])
            
    return pd.DataFrame(data, columns=["Timestamp", "CPU", "RAM", "Disk", "Network"])

# 🔄 REFRESH CONTAINER
placeholder = st.empty()

while True:
    df = parse_logs()
    
    with placeholder.container():
        if not df.empty:
            # 1. Update Current Performance Stat Cards
            latest = df.iloc[-1]
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.metric(label="Current CPU Load", value=f"{latest['CPU']}%")
            with col2:
                st.metric(label="Current RAM Usage", value=f"{latest['RAM']}%")
            with col3:
                st.metric(label="Disk Space Utilised", value=f"{latest['Disk']}%")
            with col4:
                st.metric(label="Network Status", value=latest['Network'])
                
            st.markdown("---")
            
            # 2. Plot Resource Line Charts
            st.subheader("📈 Resource Utilization Over Time")
            plot_df = df.set_index("Timestamp")[["CPU", "RAM", "Disk"]]
            st.line_chart(plot_df)
            
            # 3. Raw Log Grid Footprint
            with st.expander("📄 View Raw Data Footprints"):
                st.dataframe(df.tail(10), use_container_width=True)
        else:
            st.warning("Waiting for monitor.py to generate initial system logs inside workspace...")
            
    time.sleep(3)
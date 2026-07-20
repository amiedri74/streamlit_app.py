from __future__ import annotations

import pandas as pd
import streamlit as st

from permit_monitor.config import load_config
from permit_monitor.db import connect, list_permits
from permit_monitor.monitor import run_once

st.set_page_config(page_title="CSLB Permit Monitor", page_icon="🏗️", layout="wide")
st.title("🏗️ CSLB Permit Monitor")

config = load_config("config.yaml")
license_number = config.get("license_number", "981578")
st.caption(f"Tracking public permit records associated with CSLB License #{license_number}.")

if st.button("Run check now"):
    with st.spinner("Checking configured permit portals..."):
        new_permits = run_once("config.yaml")
    st.success(f"Check complete. New permits found: {len(new_permits)}")

with connect(config.get("database_path", "database.db")) as conn:
    rows = list_permits(conn)

data = [dict(row) for row in rows]
permits = pd.DataFrame(data)

metric_cols = st.columns(3)
metric_cols[0].metric("Total permits", len(permits))
metric_cols[1].metric("Configured sources", len(config.get("sources", [])))
metric_cols[2].metric("Alerts", "Enabled" if config.get("alert_email", {}).get("enabled") else "Disabled")

st.subheader("Permit history")
if permits.empty:
    st.info("No permits recorded yet. Run a check after configuring scraper integrations.")
else:
    search = st.text_input("Search by address, permit number, or city")
    filtered = permits
    if search:
        mask = permits.astype(str).apply(lambda col: col.str.contains(search, case=False, na=False)).any(axis=1)
        filtered = permits[mask]
    st.dataframe(filtered, use_container_width=True, hide_index=True)
    st.download_button(
        "Export CSV",
        data=filtered.to_csv(index=False),
        file_name=f"cslb_{license_number}_permits.csv",
        mime="text/csv",
    )

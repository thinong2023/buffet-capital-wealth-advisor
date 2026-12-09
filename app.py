"""Streamlit launcher for the self-contained Buffet Capital dashboard."""
from pathlib import Path
import json
import threading
import time
import datetime as dt
import streamlit as st
import streamlit.components.v1 as components
from refresh import update, ICT

ROOT = Path(__file__).resolve().parent
st.set_page_config(page_title="Buffet Capital — Wealth Advisor", layout="wide", initial_sidebar_state="collapsed")

@st.cache_resource
def refresh_service():
    lock = threading.Lock()
    def refresh():
        with lock:
            return update()
    def scheduler():
        last = None
        while True:
            now = dt.datetime.now(ICT)
            if now.hour >= 7 and last != now.date():
                try:
                    refresh()
                except Exception:
                    pass  # retain last successful snapshot
                last = now.date()
            time.sleep(60)
    threading.Thread(target=scheduler, daemon=True).start()
    return refresh

refresh = refresh_service()
col1, col2 = st.columns([5, 1])
with col1:
    st.caption("Market data refresh · Daily while the application is running")
with col2:
    if st.button("Refresh Market Data", use_container_width=True):
        with st.spinner("Refreshing completed market quotes..."):
            try:
                refresh()
            except Exception as exc:
                st.warning(f"Refresh failed; retained last saved prices: {exc}")
live = ROOT / "data" / "live.json"
try:
    data = json.loads(live.read_text() if live.exists() else (ROOT / "data" / "baseline.json").read_text())
except (OSError, ValueError):
    data = json.loads((ROOT / "data" / "baseline.json").read_text())
    st.warning("Live snapshot could not be read; using the historical snapshot.")
# The HTML handles all scenario interactions locally without rerunning Streamlit.
template = (ROOT / "template.html").read_text()
payload = json.dumps(data, separators=(",", ":"), ensure_ascii=True).replace("<", "\\u003c")
html = template.replace("__DATA__", payload).replace(
    '<script id="dataset"', '<script>window.embeddedOffline=true;</script><script id="dataset"', 1
)
# Replace the in-page HTTP refresh button with read-only market dates in embedded mode.
components.html(html, height=1080, scrolling=True)

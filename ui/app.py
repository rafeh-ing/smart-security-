import streamlit as st

from components.header import render as header
from components.status_panel import render as status
from components.module_card import render as module
from components.run_info import render as run_info

from utils.data_loader import RunData


st.set_page_config(
    page_title="Smart Security Platform",
    page_icon="🛡",
    layout="wide",
    initial_sidebar_state="expanded",
)

header(
    "SMART SECURITY PLATFORM",
    "AI-Assisted Vulnerability Analysis Platform",
)

status()

if RunData.exists():

    run_info(
        RunData.metadata(),
        RunData.report(),
    )
st.subheader("Modules")

left, right = st.columns(2)

with left:

    module(
        title="Live Scanner",
        description="Launch an authenticated OWASP ZAP scan.",
        page="pages/live_scan.py",
    )

    module(
        title="Scan Results",
        description="Browse and investigate detected alerts.",
        page="pages/scan_results.py",
    )

with right:

    module(
        title="Analysis Dashboard",
        description="Security metrics, verification statistics and analytics.",
        page="pages/dashboard.py",
    )

    module(
        title="Payload Intelligence",
        description="AI-powered payload recommendation engine.",
        page="pages/payload_engine.py",
    )

st.subheader("Pipeline")

st.code(
"""
Target
   │
   ▼
OWASP ZAP
   │
   ▼
Feature Extraction
   │
   ▼
Machine Learning Classification
   │
   ▼
Independent Verification
   │
   ▼
Payload Recommendation
   │
   ▼
Security Report
""",
language="text",
)

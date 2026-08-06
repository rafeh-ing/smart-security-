import json
import platform
import sys
from pathlib import Path

import streamlit as st
from utils.data_loader import RunData

st.set_page_config(
    page_title="Settings",
    layout="wide",
)

# ==========================================================
# Load Data
# ==========================================================

model = RunData.model_metadata()
analysis = RunData.analysis()
verification = RunData.verification()
meta = RunData.metadata()

# ==========================================================
# Load Payload Metadata
# ==========================================================

payload_file = Path("payload_engine/artifacts/payload_metadata.json")

payload_count = 0
payload_categories = set()
payload_generated = "-"

if payload_file.exists():
    with open(payload_file, encoding="utf-8") as f:
        payload_data = json.load(f)

    if isinstance(payload_data, dict):
        payload_count = payload_data.get("payload_count", 0)
        payload_generated = payload_data.get("generated_at", "-")
        payload_categories = {
            str(c)
            for c in payload_data.get("categories", [])
            if c is not None
        }

    elif isinstance(payload_data, list):
        payload_count = len(payload_data)
        payload_categories = {
            str(p.get("category") or "Unknown")
            for p in payload_data
            if isinstance(p, dict)
        }

# ==========================================================
# Bundled Verification Tools
# ==========================================================

SQLMAP = Path("payload_engine/raw/sqlmap/sqlmap.py")
XSSTRIKE = Path("payload_engine/raw/xsstrike/xsstrike.py")

# ==========================================================
# Page
# ==========================================================

st.title("Settings")

# ==========================================================
# Application
# ==========================================================

st.subheader("Application")

c1, c2, c3 = st.columns(3)

c1.metric("Current Run", meta.get("run", "-"))
c2.metric("Alerts Loaded", len(analysis))
c3.metric("Framework", "Streamlit")

st.divider()

# ==========================================================
# Machine Learning
# ==========================================================

st.subheader("Machine Learning Model")

classifier = model.get("model_file", "Unknown")
feature_count = model.get("features", 0)
feature_list = model.get("feature_list", [])

threshold = "-"

for col in ("probability", "proba_tp"):
    if col in analysis.columns:
        threshold = f"{analysis[col].min():.2f}"
        break

c1, c2, c3, c4 = st.columns(4)

c1.metric("Model", classifier)
c2.metric("Features", feature_count)
c3.metric("Feature List", len(feature_list))
c4.metric("Lowest Probability", threshold)

st.divider()

# ==========================================================
# Verification Engine
# ==========================================================

st.subheader("Verification Engine")

if SQLMAP.exists():
    st.success("✓ sqlmap available (bundled with project)")
else:
    st.error("✗ sqlmap files not found")

if XSSTRIKE.exists():
    st.success("✓ XSStrike available (bundled with project)")
else:
    st.error("✗ XSStrike files not found")

st.divider()

# ==========================================================
# Verification Status
# ==========================================================

st.subheader("Verification Status")

if verification.empty:
    st.info("No verification results available.")
else:

    verified = (
        verification["final_verdict"] == "Verified"
    ).sum()

    manual = (
        verification["final_verdict"] == "Needs Manual Review"
    ).sum()

    false_positive = (
        verification["final_verdict"] == "False Positive"
    ).sum()

    c1, c2, c3 = st.columns(3)

    c1.metric("Verified", verified)
    c2.metric("Manual Review", manual)
    c3.metric("False Positives", false_positive)

st.divider()

# ==========================================================
# Payload Library
# ==========================================================

st.subheader("Payload Library")

c1, c2, c3 = st.columns(3)

c1.metric("Payloads", f"{payload_count:,}")
c2.metric("Categories", len(payload_categories))
c3.metric("Generated", payload_generated)

if payload_categories:
    st.caption("Categories: " + ", ".join(sorted(payload_categories)))

st.divider()

# ==========================================================
# Environment
# ==========================================================

st.subheader("Environment")

c1, c2, c3 = st.columns(3)

c1.metric("Operating System", platform.system())
c2.metric("Python", sys.version.split()[0])
c3.metric("Streamlit", st.__version__)

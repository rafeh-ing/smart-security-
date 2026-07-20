import streamlit as st
import sys
from pathlib import Path
from utils.data_loader import load_dataset, load_payloads

st.set_page_config(page_title="Settings", page_icon="⚙", layout="wide")

def load_css():
    with open(Path(__file__).resolve().parent.parent / "styles" / "theme.css") as f:
        st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)
load_css()

st.title("⚙ Settings")

# ========================================
# Application
# ========================================
st.subheader("Application")
col1, col2, col3 = st.columns(3)
col1.metric("Version", "1.0.0")
col2.metric("Author", "IVAF Team")
col3.metric("Framework", "Streamlit")

# ========================================
# Security Feature Model
# ========================================
st.subheader("Security Feature Model")
col1, col2, col3, col4 = st.columns(4)
col1.metric("Algorithm", "XGBoost")
col2.metric("Threshold", "0.90")
col3.metric("Features", "32")
col4.metric("Training Dataset", "2024-01")

# ========================================
# Verification Engine
# ========================================
st.subheader("Verification Engine")
col1, col2 = st.columns(2)
col1.success("sqlmap – Enabled")
col2.success("XsStrike – Enabled")

# ========================================
# Payload Library
# ========================================
payloads = load_payloads()
st.subheader("Payload Library")
col1, col2, col3 = st.columns(3)
col1.metric("Total Payloads", len(payloads))
col2.metric("Categories", len(set(p["category"] for p in payloads)))
col3.metric("Last Update", "2025-01-15")

# ========================================
# Environment
# ========================================
st.subheader("Environment")
col1, col2, col3 = st.columns(3)
col1.metric("Python", sys.version.split()[0])
col2.metric("Streamlit", st.__version__)
col3.metric("Platform", "Linux (Simulated)")

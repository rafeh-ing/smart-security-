import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path
from utils.data_loader import load_dataset

st.set_page_config(page_title="Verification", page_icon="✅", layout="wide")

def load_css():
    with open(Path(__file__).resolve().parent.parent / "styles" / "theme.css") as f:
        st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)
load_css()

df = load_dataset()

st.title("✅ Verification Engine Overview")

# ========================================
# Global Stats
# ========================================
verified = (df["final_verdict"] == "Verified").sum()
fp = (df["final_verdict"] == "False Positive").sum()
manual = (df["final_verdict"] == "Manual Review").sum()
potential = (df["final_verdict"] == "Potential Vulnerability").sum()

col1, col2, col3, col4 = st.columns(4)
col1.metric("Verified", verified)
col2.metric("False Positives", fp)
col3.metric("Manual Review", manual)
col4.metric("Potential", potential)

# ========================================
# Tool Usage (if available)
# ========================================
if "verification_tool" in df.columns:
    tool_counts = df["verification_tool"].value_counts()
    st.subheader("Tool Usage")
    st.bar_chart(tool_counts)

# ========================================
# Success Rate
# ========================================
success_rate = verified / (verified + fp) if (verified + fp) > 0 else 0
st.metric("Success Rate", f"{success_rate:.1%}")

# ========================================
# Recent Verifications
# ========================================
st.subheader("Recent Verifications")
recent = df.sort_index(ascending=False).head(10)
st.dataframe(recent[["alert", "risk", "verification_result", "final_verdict"]], width="stretch")

# ========================================
# Pipeline View
# ========================================
st.subheader("Verification Pipeline")
st.markdown("""
<div class="card">
    <div class="pipeline-step">🔍 ML Prediction →</div>
    <div class="pipeline-step">💣 Payload Recommendation →</div>
    <div class="pipeline-step">🔧 Automated Verification →</div>
    <div class="pipeline-step">📋 Final Verdict</div>
</div>
""", unsafe_allow_html=True)

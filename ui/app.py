import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path
from utils.data_loader import load_dataset, load_payloads

# ── Page config ──
st.set_page_config(page_title="IVAF Platform", page_icon="🛡", layout="wide")

# ── Load CSS ──
def load_css():
    with open(Path(__file__).resolve().parent / "styles" / "theme.css") as f:
        st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)
load_css()

# ── Data ──
df = load_dataset()
payloads = load_payloads()

# ── Sidebar Navigation ──
st.sidebar.title("Navigation")
pages = {
    "📊 Scan Results": "scan_results",
    "🔍 Alert Details": "alert_details",
    "📚 Payload Knowledge Base": "payload_knowledge",
    "✅ Verification": "verification",
    "📈 Explainability": "explainability",
    "🧠 Framework Pipeline": "framework_pipeline",
    "📑 Reports": "reports",
    "⚙ Settings": "settings",
    "🛰️ Live Scan": "live_scan",
}

choice = st.sidebar.radio("Go to", list(pages.keys()))
if choice:
    st.switch_page(f"pages/{pages[choice]}.py")
    # The switch_page will stop execution, so we don't need to guard the rest.

# ── If we reach here, we are on the home page (Dashboard) ──
# So we render the dashboard content.

st.title("🏠 Executive Dashboard")

# System Status
st.subheader("System Status")
col1, col2, col3, col4, col5 = st.columns(5)

statuses = {
    "Dataset": ("🟢", "Loaded", True),
    "ML Model": ("🟢", "Trained", True),
    "Payload Library": ("🟢", f"{len(payloads)} payloads", True),
    "Verification": ("🟢", "Ready", True),
    "SHAP": ("🟢", "Available", True),
}

for col, (name, (icon, desc, ok)) in zip([col1, col2, col3, col4, col5], statuses.items()):
    col.markdown(f"<div class='card'><h4>{icon} {name}</h4><p>{desc}</p></div>", unsafe_allow_html=True)

st.divider()

# KPI Cards
total = len(df)
tp = (df["prediction"] == 1).sum()
fp = (df["prediction"] == 0).sum()
verified = (df["final_verdict"] == "Verified").sum()

col1, col2, col3, col4 = st.columns(4)
col1.metric("Total Alerts", total)
col2.metric("True Positives", tp, delta=f"{tp/total:.0%}" if total else "0%")
col3.metric("False Positives", fp, delta=f"{fp/total:.0%}" if total else "0%")
col4.metric("Verified", verified, delta=f"{verified/total:.0%}" if total else "0%")

st.divider()

# Charts
col1, col2 = st.columns(2)

with col1:
    verdict_counts = df["final_verdict"].value_counts().reset_index()
    verdict_counts.columns = ["Verdict", "Count"]
    fig = px.pie(verdict_counts, values="Count", names="Verdict", hole=0.5,
                 title="Verification Outcome", color_discrete_sequence=px.colors.qualitative.Set3)
    st.plotly_chart(fig, use_container_width=True)

with col2:
    risk_pred = df.groupby(["risk", "prediction"]).size().reset_index(name="Count")
    risk_pred["prediction"] = risk_pred["prediction"].map({1: "True Positive", 0: "False Positive"})
    fig = px.bar(risk_pred, x="risk", y="Count", color="prediction", barmode="group",
                 title="Alerts by Risk and Prediction", color_discrete_sequence=["#00c853", "#ff1744"])
    st.plotly_chart(fig, use_container_width=True)

st.divider()

# Recent Activity & Pipeline
col1, col2 = st.columns([2,1])

with col1:
    st.subheader("📋 Recent Alerts")
    recent = df.sort_index(ascending=False).head(10)
    # Build a simple HTML table with badges
    html = "<table style='width:100%;'>"
    for _, row in recent.iterrows():
        risk_badge = f"<span class='badge badge-{row['risk'].lower()}'>{row['risk']}</span>"
        verdict_badge = f"<span class='badge badge-{row['final_verdict'].replace(' ','-').lower()}'>{row['final_verdict']}</span>"
        html += f"<tr><td>{row['alert']}</td><td>{risk_badge}</td><td>{row['category']}</td><td>{verdict_badge}</td></tr>"
    html += "</table>"
    st.markdown(html, unsafe_allow_html=True)

with col2:
    st.subheader("⚙️ Pipeline Status")
    st.markdown("""
    <div class="card">
        <div class="pipeline-step">✅ ZAP Scan</div>
        <div class="pipeline-step">✅ Feature Extraction</div>
        <div class="pipeline-step">✅ ML Classification</div>
        <div class="pipeline-step">✅ Payload Recommendation</div>
        <div class="pipeline-step">✅ Automatic Verification</div>
        <div class="pipeline-step">✅ Final Verdict</div>
    </div>
    """, unsafe_allow_html=True)

st.divider()

# Dataset Statistics
st.subheader("📊 Dataset Snapshot")
col1, col2, col3 = st.columns(3)
col1.metric("Unique URLs", df["url"].nunique())
col2.metric("Unique Parameters", df["param"].nunique())
col3.metric("Risk Levels", df["risk"].nunique())

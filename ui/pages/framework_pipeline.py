import streamlit as st
from pathlib import Path

st.set_page_config(page_title="Framework Pipeline", page_icon="🧠", layout="wide")

def load_css():
    with open(Path(__file__).resolve().parent.parent / "styles" / "theme.css") as f:
        st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)
load_css()

st.title("🧠 IVAF Framework Pipeline")

st.markdown("""
This page visualises the complete architecture of the Intelligent Vulnerability Assessment Framework (IVAF).
Each component is clickable to show details.
""")

st.divider()

# Define pipeline steps
steps = [
    {"name": "OWASP ZAP", "icon": "🛡️", "desc": "Automated security scanner", "inputs": "Target URL", "outputs": "Alerts (JSON)", "algo": "Active/Passive scanning"},
    {"name": "Dataset Construction", "icon": "📊", "desc": "Feature extraction and labelling", "inputs": "Alerts", "outputs": "Processed dataset", "algo": "Pandas, feature engineering"},
    {"name": "Security Feature Model", "icon": "🤖", "desc": "ML classifier (XGBoost)", "inputs": "Features", "outputs": "Predictions (TP/FP)", "algo": "XGBoost, SHAP"},
    {"name": "Payload Recommendation", "icon": "💣", "desc": "Context‑aware payload selection", "inputs": "Alert category, parameter", "outputs": "Recommended payloads", "algo": "Rule‑based + knowledge base"},
    {"name": "Automatic Verification", "icon": "🔧", "desc": "Replay with payloads", "inputs": "Payload, request", "outputs": "Verification result", "algo": "sqlmap, XsStrike"},
    {"name": "Explainability", "icon": "📈", "desc": "Model interpretation", "inputs": "Model, data", "outputs": "SHAP values, feature importance", "algo": "SHAP"},
    {"name": "Security Analyst", "icon": "👨‍💻", "desc": "Final review and decision", "inputs": "All previous outputs", "outputs": "Final verdict", "algo": "Human expertise"}
]

# Display as clickable boxes
for idx, step in enumerate(steps):
    with st.expander(f"{step['icon']} {step['name']}", expanded=(idx==0)):
        col1, col2 = st.columns(2)
        col1.write(f"**Description:** {step['desc']}")
        col1.write(f"**Algorithm:** {step['algo']}")
        col2.write(f"**Inputs:** {step['inputs']}")
        col2.write(f"**Outputs:** {step['outputs']}")
    # Arrow
    if idx < len(steps)-1:
        st.markdown("⬇️")

st.divider()
st.caption("Click on each step to expand and see details.")

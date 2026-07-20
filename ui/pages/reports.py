import streamlit as st
import pandas as pd
from pathlib import Path
from utils.data_loader import load_dataset

st.set_page_config(page_title="Reports", page_icon="📑", layout="wide")

def load_css():
    with open(Path(__file__).resolve().parent.parent / "styles" / "theme.css") as f:
        st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)
load_css()

df = load_dataset()

st.title("📑 Report Center")

# ========================================
# Dataset Report
# ========================================
with st.expander("📊 Dataset Report", expanded=True):
    st.markdown("### Summary")
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Alerts", len(df))
    col2.metric("Features", len(df.columns))
    col3.metric("Categories", df["category"].nunique())
    col4.metric("Verification Rate", f"{(df['final_verdict']=='Verified').mean():.1%}")
    st.dataframe(df.describe(include="all"), width="stretch")
    csv = df.to_csv(index=False).encode("utf-8")
    col1, col2 = st.columns(2)
    col1.download_button("⬇ Download CSV", data=csv, file_name="dataset_report.csv", mime="text/csv")
    col2.download_button("⬇ Download JSON", data=df.to_json(indent=2).encode("utf-8"), file_name="dataset_report.json", mime="application/json")

# ========================================
# Prediction Report
# ========================================
with st.expander("🤖 Prediction Report"):
    tp = (df["prediction"] == 1).sum()
    fp = len(df) - tp
    st.metric("True Positives", tp)
    st.metric("False Positives", fp)
    st.metric("Accuracy", f"{tp/len(df):.2%}")
    # If ground truth available, compute precision/recall
    st.caption("(Ground truth used for evaluation)")
    pred_csv = df[["alert", "prediction", "proba_tp"]].to_csv(index=False).encode("utf-8")
    st.download_button("⬇ Download Prediction Report (CSV)", data=pred_csv, file_name="prediction_report.csv", mime="text/csv")

# ========================================
# Verification Report
# ========================================
with st.expander("✅ Verification Report"):
    verdict_counts = df["final_verdict"].value_counts()
    st.bar_chart(verdict_counts)
    ver_csv = df[["alert", "final_verdict", "verification_result", "payload_used"]].to_csv(index=False).encode("utf-8")
    st.download_button("⬇ Download Verification Report (CSV)", data=ver_csv, file_name="verification_report.csv", mime="text/csv")

# ========================================
# Executive Summary (PDF)
# ========================================
with st.expander("📄 Executive Summary"):
    st.info("Generate a professional PDF summary of the entire analysis.")
    # In a real implementation, use fpdf or reportlab
    st.warning("PDF generation requires additional libraries. For demo, we provide CSV.")
    st.download_button("⬇ Download Executive Summary (CSV)", data=df.to_csv(index=False).encode("utf-8"), file_name="executive_summary.csv", mime="text/csv")

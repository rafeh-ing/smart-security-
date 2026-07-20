import streamlit as st
import pandas as pd
from pathlib import Path
from utils.data_loader import SHAP_TOP10, SHAP_BEESWARM, FEATURE_IMPORTANCE

st.set_page_config(page_title="Explainability", page_icon="📈", layout="wide")

def load_css():
    with open(Path(__file__).resolve().parent.parent / "styles" / "theme.css") as f:
        st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)
load_css()

st.title("📈 Global Explainability (SHAP)")

col1, col2 = st.columns(2)
if SHAP_TOP10.exists():
    col1.image(str(SHAP_TOP10), caption="Top 10 Features", use_column_width=True)
if SHAP_BEESWARM.exists():
    col2.image(str(SHAP_BEESWARM), caption="SHAP Beeswarm", use_column_width=True)

if FEATURE_IMPORTANCE.exists():
    importance = pd.read_csv(FEATURE_IMPORTANCE)
    st.subheader("Feature Importance")
    st.dataframe(importance, width="stretch", hide_index=True)
    if len(importance.columns) >= 2:
        chart = importance.sort_values(by=importance.columns[1], ascending=False)
        st.bar_chart(chart.set_index(chart.columns[0]))

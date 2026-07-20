import streamlit as st   # <-- ADD THIS
from pathlib import Path
import pandas as pd
import json

ROOT = Path(__file__).resolve().parents[2]

DATA_PATH = ROOT / "processed" / "platform" / "platform_dataset.csv"
SHAP_TOP10 = ROOT / "reports" / "shap_top10.png"
SHAP_BEESWARM = ROOT / "reports" / "shap_beeswarm.png"
FEATURE_IMPORTANCE = ROOT / "reports" / "security_feature_importance.csv"
PAYLOAD_PATH = ROOT / "payload_engine" / "payloads.json"

@st.cache_data
def load_dataset():
    return pd.read_csv(DATA_PATH)

@st.cache_data
def load_payloads():
    if PAYLOAD_PATH.exists():
        with open(PAYLOAD_PATH, "r") as f:
            return json.load(f)
    else:
        # Return a default empty list or a small sample if file missing
        return []

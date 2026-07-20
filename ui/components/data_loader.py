import pandas as pd
import streamlit as st
from pathlib import Path

# Project root (smart-security-dataset/)
ROOT = Path(__file__).resolve().parents[2]

DATA = ROOT / "processed" / "platform" / "platform_dataset.csv"


@st.cache_data
def load_platform_dataset():
    return pd.read_csv(DATA)

import streamlit as st
import pandas as pd
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.append(str(ROOT / "payload_engine"))

import requests

st.set_page_config(layout="wide")

st.title("🧪 Payload Recommendation Engine")

DATA = ROOT / "processed" / "platform" / "platform_dataset.csv"

df = pd.read_csv(DATA)

required = ["category", "param_location", "method"]

missing = [c for c in required if c not in df.columns]

if missing:
    st.error(f"Missing columns: {missing}")
    st.stop()

index = st.selectbox(
    "Select an Alert",
    df.index,
    format_func=lambda i: f"{df.loc[i,'alert']} ({df.loc[i,'category']})"
)

alert = df.loc[index]

st.subheader("Alert Context")

col1, col2, col3 = st.columns(3)

col1.metric("Category", alert["category"])
col2.metric("Method", alert["method"])
col3.metric("Parameter Location", alert["param_location"])

st.divider()

if st.button("Generate AI Recommendations"):

    query = " ".join([
        str(alert.get("category", "")),
        str(alert.get("alert", "")),
        str(alert.get("method", "")),
        str(alert.get("param_location", "")),
    ])

    try:

        response = requests.post(
            "http://127.0.0.1:8000/recommend",
            json={
                "query": query,
                "top_k": 5
            },
            timeout=30
        )

        recommendations = response.json()

        st.success(f"{len(recommendations)} payload(s) recommended")

        st.dataframe(
            pd.DataFrame(recommendations),
            width="stretch"
        )

    except Exception as e:

        st.error(f"API Error: {e}")

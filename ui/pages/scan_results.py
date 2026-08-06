import streamlit as st
import sys
import json
import requests
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from payload_engine.services.payload_service import PayloadService

from components.header import render as header
from components.payload_card import render as payload_card
from components.verification_pipeline import render as verification_pipeline
from utils.data_loader import RunData

import os

API_BASE = os.getenv("API_URL", "http://localhost:8000")
st.set_page_config(
    page_title="Alert Investigation",
    layout="wide",
)

header(
    "ALERT INVESTIGATION",
    "Inspect alerts, machine learning decisions and verification results",
)

if not RunData.exists():
    st.error("No analysis available.")
    st.stop()

df = RunData.merged_data()
if df.empty:
    st.warning("No alerts found.")
    st.stop()

if 'final_verdict' not in df.columns:
    df['final_verdict'] = 'Not Verified'

# --------------------------------------------------------
# Filters (unchanged)
# --------------------------------------------------------
st.subheader("Filters")

def get_unique_values(col):
    if col in df.columns:
        return sorted(df[col].dropna().unique().tolist())
    return []

risk_options = get_unique_values("risk")
category_options = get_unique_values("category")
verdict_options = get_unique_values("final_verdict")
prediction_options = get_unique_values("prediction")

if 'risk_filter' not in st.session_state:
    st.session_state.risk_filter = []
if 'category_filter' not in st.session_state:
    st.session_state.category_filter = []
if 'verdict_filter' not in st.session_state:
    st.session_state.verdict_filter = []
if 'prediction_filter' not in st.session_state:
    st.session_state.prediction_filter = []

st.session_state.risk_filter = [v for v in st.session_state.risk_filter if v in risk_options]
st.session_state.category_filter = [v for v in st.session_state.category_filter if v in category_options]
st.session_state.verdict_filter = [v for v in st.session_state.verdict_filter if v in verdict_options]
st.session_state.prediction_filter = [v for v in st.session_state.prediction_filter if v in prediction_options]

c1, c2, c3, c4 = st.columns(4)

risk = c1.multiselect("Risk", options=risk_options, default=st.session_state.risk_filter)
category = c2.multiselect("Category", options=category_options, default=st.session_state.category_filter)
verdict = c3.multiselect("Verdict", options=verdict_options, default=st.session_state.verdict_filter)
prediction = c4.multiselect("Prediction", options=prediction_options, default=st.session_state.prediction_filter)

st.session_state.risk_filter = risk
st.session_state.category_filter = category
st.session_state.verdict_filter = verdict
st.session_state.prediction_filter = prediction

if 'filter_presets' not in st.session_state:
    st.session_state.filter_presets = {}

preset_names = list(st.session_state.filter_presets.keys())
if preset_names:
    selected_preset = st.selectbox("Load Preset", [""] + preset_names)
    if selected_preset:
        preset = st.session_state.filter_presets[selected_preset]
        st.session_state.risk_filter = [v for v in preset.get('risk', []) if v in risk_options]
        st.session_state.category_filter = [v for v in preset.get('category', []) if v in category_options]
        st.session_state.verdict_filter = [v for v in preset.get('verdict', []) if v in verdict_options]
        st.session_state.prediction_filter = [v for v in preset.get('prediction', []) if v in prediction_options]
        st.rerun()

new_preset = st.text_input("Save current filters as")
if st.button("Save Preset") and new_preset:
    st.session_state.filter_presets[new_preset] = {
        'risk': risk,
        'category': category,
        'verdict': verdict,
        'prediction': prediction
    }
    st.success(f"Preset '{new_preset}' saved")

filtered = df.copy()
if risk:
    filtered = filtered[filtered["risk"].isin(risk)]
if category:
    filtered = filtered[filtered["category"].isin(category)]
if verdict and "final_verdict" in filtered.columns:
    filtered = filtered[filtered["final_verdict"].isin(verdict)]
if prediction and "prediction" in filtered.columns:
    filtered = filtered[filtered["prediction"].isin(prediction)]

st.divider()

# --------------------------------------------------------
# Table with inline expandable rows
# --------------------------------------------------------
st.subheader(f"Matching Alerts ({len(filtered)})")

cols = st.columns([3, 1, 1, 1, 1, 1, 1.2])
headers = ["Alert", "Risk", "Category", "Prediction", "Probability", "Verdict", ""]
for col, header in zip(cols, headers):
    col.write(f"**{header}**")

if 'expanded_rows' not in st.session_state:
    st.session_state.expanded_rows = set()

for idx in filtered.index:
    row = filtered.loc[idx]
    alert = row.get("alert", "-")
    risk_val = row.get("risk", "-")
    cat = row.get("category", "-")
    pred = row.get("prediction", "-")
    prob = row.get("probability", "-")
    if isinstance(prob, float):
        prob = f"{prob:.2%}"
    verdict_val = row.get("final_verdict", "Not Verified")

    cols = st.columns([3, 1, 1, 1, 1, 1, 1.2])
    cols[0].write(alert)
    cols[1].write(risk_val)
    cols[2].write(cat)
    cols[3].write(pred)
    cols[4].write(prob)
    cols[5].write(verdict_val)

    is_expanded = idx in st.session_state.expanded_rows
    icon = "▼" if is_expanded else "▶"
    if cols[6].button(icon, key=f"toggle_{idx}", help="Toggle details"):
        if is_expanded:
            st.session_state.expanded_rows.remove(idx)
            if f"reverify_result_{idx}" in st.session_state:
                del st.session_state[f"reverify_result_{idx}"]
        else:
            st.session_state.expanded_rows.add(idx)
        st.rerun()

    if is_expanded:
        # -------- KEY DEFINED HERE --------
        key = f"reverify_result_{idx}"

        with st.container():
            st.markdown("---")
            left, right = st.columns(2)
            with left:
                st.subheader("Alert Information")
                st.write("**Alert**")
                st.write(alert)
                st.write("**Category**")
                st.write(cat)
                st.write("**Risk**")
                st.write(risk_val)
                st.write("**URL**")
                st.code(row.get("url", "-"), language="text")
                st.write("**Method**")
                st.write(row.get("method", "-"))
                st.write("**Parameter**")
                st.write(row.get("param", "-"))
                st.write("**Evidence**")
                st.code(str(row.get("evidence", "No evidence")), language="text")

            with right:
                st.subheader("Machine Learning & Verdict")
                st.metric(
                    "Prediction",
                    "Real Vulnerability" if pred == 1 else "False Positive",
                )
                if "probability" in row:
                    st.metric("Confidence", f"{float(row['probability']):.2%}")
                if "needs_verification" in row:
                    st.metric("Verification Required", "Yes" if row["needs_verification"] else "No")
                if "final_verdict" in row:
                    st.metric("Final Verdict", row["final_verdict"])

            st.divider()

            # ---- Verification Pipeline ----
            verdict = row.get("final_verdict")
            logs = None
            if "verification_logs" in row and row["verification_logs"]:
                try:
                    logs = json.loads(row["verification_logs"])
                except:
                    logs = row["verification_logs"]
            verification_pipeline(verdict, logs)

            # ---- Re-verify button ----
            if st.button("Re-verify this alert", key=f"reverify_{idx}"):
                with st.spinner("Re-verifying..."):
                    try:
                        payload = {
                            "alert": row.get("alert", ""),
                            "url": row.get("url", ""),
                            "param": row.get("param") or "",
                            "method": row.get("method") or ""
                        }
                        response = requests.post(
                            f"{API_BASE}/verify/alert",
                            json=payload,
                            timeout=60
                        )
                        if response.status_code == 200:
                            data = response.json()
                            st.session_state[key] = {
                                "verdict": data.get("verdict", "N/A"),
                                "logs": data.get("logs", {})
                            }
                            st.success(f"Re-verification complete. Verdict: {data.get('verdict', 'N/A')}")
                            st.rerun()
                        else:
                            st.error(f"Backend error: {response.text}")
                    except requests.exceptions.ConnectionError:
                        st.error("Cannot connect to the verification backend. Is the API running?")
                    except Exception as e:
                        st.error(f"Failed to re-verify: {e}")

            # ---- Display re-verify result if stored ----
            if key in st.session_state:
                result = st.session_state[key]
                st.markdown("---")
                st.markdown("**Re-verify Result**")
                st.metric("Verdict", result["verdict"])
                if result.get("logs"):
                    with st.expander("Verification Logs", expanded=True):
                        st.json(result["logs"])

            # ---- Payload recommendations ----
            payload_key = f"show_payload_{idx}"
            if st.button("Generate Payloads for this alert", key=f"payload_btn_{idx}"):
                st.session_state[payload_key] = not st.session_state.get(payload_key, False)

            if st.session_state.get(payload_key, False):
                st.markdown("**Payload Options**")
                top_k = st.slider("Number of payloads to retrieve", 1, 10, 5, key=f"topk_{idx}")
                if st.button("Fetch Payloads", key=f"fetch_{idx}"):
                    query = row.get("alert")
                    if query:
                        with st.spinner("Retrieving payloads..."):
                            results = PayloadService.recommend(query, top_k=top_k)
                        if results:
                            st.subheader("Recommended Payloads")
                            for item in results:
                                payload_card(
                                    payload=item.get("payload", ""),
                                    similarity=item.get("score"),
                                    category=item.get("category"),
                                    source=item.get("source"),
                                )
                        else:
                            st.info("No payloads found.")
                    else:
                        st.warning("No alert name to search.")
                if st.button("Hide payload options", key=f"hide_payload_{idx}"):
                    st.session_state[payload_key] = False
                    st.rerun()

            # ---- Technical details ----
            with st.expander("Technical Details (JSON)"):
                st.json(row.to_dict())

            if st.button("Close details", key=f"close_{idx}"):
                st.session_state.expanded_rows.discard(idx)
                if key in st.session_state:
                    del st.session_state[key]
                st.rerun()

            st.markdown("---")

import streamlit as st
import pandas as pd
from pathlib import Path
from utils.data_loader import load_dataset, load_payloads
import sys
sys.path.append(str(Path(__file__).resolve().parents[2] / "payload_engine"))
from recommender import recommend_payloads

st.set_page_config(page_title="Alert Details", page_icon="🔍", layout="wide")

def load_css():
    with open(Path(__file__).resolve().parent.parent / "styles" / "theme.css") as f:
        st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)
load_css()

df = load_dataset()
payloads = load_payloads()

# Get alert from query param or selectbox
alert_idx = st.query_params.get("alert_idx")
if alert_idx is not None and int(alert_idx) in df.index:
    row = df.loc[int(alert_idx)]
else:
    selected = st.selectbox("Select an Alert", df.index, format_func=lambda i: f"{df.loc[i,'alert']} ({df.loc[i,'risk']})")
    row = df.loc[selected]

st.title(f"🔍 {row['alert']}")

# ========================================
# Alert Summary (cards)
# ========================================
col1, col2, col3, col4 = st.columns(4)
col1.metric("Category", row["category"])
col2.metric("Risk", row["risk"])
col3.metric("Confidence", f"{row['confidence_score']:.0%}" if pd.notna(row['confidence_score']) else "N/A")
col4.metric("Final Verdict", row["final_verdict"])

st.divider()

# ========================================
# Tabs
# ========================================
tab1, tab2, tab3, tab4, tab5 = st.tabs(["Overview", "HTTP Context", "Prediction", "Payloads", "Verification"])

with tab1:
    st.subheader("Alert Information")
    st.json({
        "Alert": row["alert"],
        "Risk": row["risk"],
        "Category": row["category"],
        "Method": row["method"],
        "URL": row["url"],
        "Parameter": row["param"] if pd.notna(row["param"]) else "N/A",
        "Evidence": row.get("evidence", "N/A"),
        "Parameter Location": row["param_location"],
        "Needs Verification": row["needs_verification"],
        "Final Verdict": row["final_verdict"],
        "ML Probability": f"{row['proba_tp']:.2%}"
    })

with tab2:
    st.subheader("HTTP Context")
    st.code(f"Method: {row['method']}\nURL: {row['url']}\nParameter: {row['param']}\nParam Location: {row['param_location']}")
    if "evidence" in row and pd.notna(row["evidence"]):
        st.code(f"Evidence: {row['evidence']}")

with tab3:
    st.subheader("Machine Learning Prediction")
    prob = float(row["proba_tp"]) if pd.notna(row["proba_tp"]) else 0.0
    st.metric("Probability of True Positive", f"{prob:.2%}")
    st.progress(prob)
    st.write("**Prediction:**", "TP" if row["prediction"] == 1 else "FP")

    st.subheader("Local SHAP Explanation (simplified)")
    # Here you could load actual SHAP values for this alert if stored.
    # For demonstration, we'll show top contributing features from global importance.
    st.info("Top contributing features (from global SHAP):")
    st.markdown("""
    - **confidence_score** → positive
    - **risk_score** → positive
    - **payload_reflected** → positive
    - **param_location** → mixed
    """)

with tab4:
    st.subheader("Recommended Payloads")
    recs = recommend_payloads(row.to_dict(), top_n=5)
    if recs:
        for i, rec in enumerate(recs):
            with st.expander(f"Payload #{i+1}: {rec.get('payload', 'N/A')}"):
                c1, c2 = st.columns([3,1])
                c1.write(f"**Description:** {rec.get('description', 'N/A')}")
                c1.write(f"**Method:** {rec.get('method', 'N/A')}")
                c1.write(f"**Location:** {rec.get('location', 'N/A')}")
                c1.write(f"**Complexity:** {rec.get('complexity', 'N/A')}")
                if c2.button("📋 Copy", key=f"copy_{i}"):
                    # Use JavaScript to copy to clipboard
                    st.markdown(f"""
                    <script>
                    function copyText() {{
                        navigator.clipboard.writeText("{rec.get('payload', '')}");
                        alert("Copied!");
                    }}
                    </script>
                    <button onclick="copyText()">Copy</button>
                    """, unsafe_allow_html=True)
    else:
        st.info("No payloads recommended for this category.")

with tab5:
    st.subheader("Verification Result")
    status = row["verification_result"]
    if status == "Confirmed":
        st.success("✅ Confirmed")
    elif status == "Rejected":
        st.error("❌ Rejected")
    elif status == "Manual Review Required":
        st.warning("🟡 Manual Review")
    else:
        st.info(status)
    st.write("**Tool used:**", row.get("verification_tool", "N/A"))
    st.write("**Payload used:**")
    st.code(row["payload_used"] if pd.notna(row["payload_used"]) else "None")
    if "raw_output" in row and pd.notna(row["raw_output"]):
        with st.expander("Raw Output"):
            st.code(row["raw_output"])
    else:
        st.caption("No raw output stored.")

import json
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from utils.data_loader import RunData

st.set_page_config(
    page_title="Security Assessment Report",
    layout="wide",
)

st.markdown("""
<style>
.block-container { padding-top: 1rem; }
.metric-card {
    border-radius: 12px;
    padding: 15px;
    background: #111827;
    border: 1px solid #30363d;
}
.small-title { font-size: 13px; color: #9ca3af; }
.big-title { font-size: 26px; font-weight: 700; }
</style>
""", unsafe_allow_html=True)

# ---------------------------------------------------------
# Load latest run – use merged_data() if available
# ---------------------------------------------------------
analysis = RunData.analysis()
report = RunData.report()
meta = RunData.metadata()

df = RunData.merged_data()
if df.empty:
    df = analysis

if df.empty:
    st.warning("No scan results available.")
    st.stop()

# ---------------------------------------------------------
# Helpers
# ---------------------------------------------------------
def has(column):
    return column in df.columns

def csv_download(frame):
    return frame.to_csv(index=False).encode("utf-8")

def json_download(frame):
    return frame.to_json(orient="records", indent=2).encode("utf-8")

# ---------------------------------------------------------
# Executive Summary
# ---------------------------------------------------------
st.title("Security Assessment Report")

scan_name = meta.get("scan_name", "Latest Scan")
scan_date = meta.get("timestamp", "Unknown")
scanner = meta.get("scanner", "OWASP ZAP")
model = meta.get("model", "XGBoost")

c1, c2, c3, c4 = st.columns(4)
c1.metric("Target", meta.get("target", "Unknown"))
c2.metric("Scanner", scanner)
c3.metric("ML Model", model)
c4.metric("Scan", scan_name)
st.caption(f"Generated : {scan_date}")
st.divider()

# ---------------------------------------------------------
# KPI Cards – corrected metrics
# ---------------------------------------------------------
total_alerts = len(df)

predicted_tp = 0
predicted_fp = 0
if "prediction" in df.columns:
    pred = df["prediction"]
    # Handle various types: bool, int, float, string
    if pred.dtype == bool:
        predicted_tp = int(pred.sum())
        predicted_fp = int((~pred).sum())
    elif str(pred.dtype).startswith(("int", "float")):
        predicted_tp = int((pred >= 1).sum())
        predicted_fp = int((pred < 1).sum())
    else:
        s = pred.astype(str).str.lower()
        predicted_tp = int(s.isin(["1", "true", "verified", "yes"]).sum())
        predicted_fp = len(df) - predicted_tp

verified_tp = 0
verified_fp = 0
if "final_verdict" in df.columns:
    verdict = df["final_verdict"].astype(str).str.lower()
    verified_tp = int(verdict.eq("verified").sum())
    verified_fp = int(verdict.eq("false positive").sum())

high_risk = 0
if "risk" in df.columns:
    risk_lower = df["risk"].astype(str).str.lower()
    high_risk = int(risk_lower.eq("high").sum())

avg_probability = 0
if "probability" in df.columns:
    avg_probability = df["probability"].mean() * 100

k1, k2, k3, k4, k5 = st.columns(5)

k1.metric("Total Alerts", total_alerts)

k2.metric(
    "Predicted Vulnerabilities",
    predicted_tp,
    help="Alerts classified as real vulnerabilities by the ML model."
)

k3.metric(
    "Predicted False Positives",
    predicted_fp,
    help="Alerts classified as scanner noise by the ML model."
)

k4.metric("High Risk", high_risk)

k5.metric(
    "Average ML Probability",
    f"{avg_probability:.1f}%"
)

# ---- Verification Results (optional) ----
if "final_verdict" in df.columns and (verified_tp + verified_fp) > 0:
    st.subheader("Verification Results")
    a, b = st.columns(2)
    a.metric("Verified Vulnerabilities", verified_tp)
    b.metric("Confirmed False Positives", verified_fp)

st.divider()

# ---------------------------------------------------------
# Interactive Security Dashboard
# ---------------------------------------------------------
st.header("Security Dashboard")
tab1, tab2, tab3 = st.tabs(["Overview", "Risk Analysis", "Attack Surface"])

with tab1:
    r1, r2 = st.columns(2)
    with r1:
        st.subheader("Severity Distribution")
        if has("risk"):
            severity = (
                df["risk"]
                .fillna("Unknown")
                .astype(str)
                .str.replace(r"\(.*", "", regex=True)
                .str.strip()
            )
            severity = severity.replace({"Informational": "Info"})
            fig = px.pie(names=severity, hole=0.55, title="Alert Severity")
            fig.update_traces(textinfo="percent+label")
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("Risk information unavailable.")

    with r2:
        st.subheader("ML Predictions")
        if has("prediction"):
            mapping = {1: "Verified", 0: "False Positive"}
            if df["prediction"].dtype == bool:
                pred_vals = df["prediction"].astype(int)
            else:
                pred_vals = df["prediction"]
            pred = pred_vals.map(mapping).fillna("Unknown")
            fig = px.pie(names=pred, hole=0.60, title="Prediction Results")
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("Predictions unavailable.")

with tab2:
    c1, c2 = st.columns(2)
    with c1:
        st.subheader("Top Categories")
        if has("category"):
            counts = (
                df["category"]
                .fillna("Unknown")
                .value_counts()
                .head(15)
                .sort_values()
            )
            fig = px.bar(counts, orientation="h", title="Categories")
            fig.update_layout(yaxis_title="", xaxis_title="Alerts")
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No category information.")

    with c2:
        st.subheader("Prediction Confidence")
        if has("probability"):
            fig = px.histogram(df, x="probability", nbins=25, title="ML Confidence")
            fig.update_layout(xaxis_title="Probability", yaxis_title="Alerts")
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("Probability unavailable.")

with tab3:
    d1, d2 = st.columns(2)
    with d1:
        st.subheader("Top Vulnerable URLs")
        if has("url"):
            urls = (
                df["url"]
                .fillna("Unknown")
                .value_counts()
                .head(15)
                .sort_values()
            )
            fig = px.bar(urls, orientation="h", title="Affected Endpoints")
            fig.update_layout(yaxis_title="", xaxis_title="Alerts")
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No URL information.")

    with d2:
        st.subheader("Overall Risk Score")
        score = 0
        if has("risk"):
            risk_series = df["risk"].astype(str).str.lower()
            score = (
                risk_series.eq("high").sum() * 4
                + risk_series.eq("medium").sum() * 2
                + risk_series.eq("low").sum() * 1
            )
        score = min(score, 100)

        gauge = go.Figure(
            go.Indicator(
                mode="gauge+number",
                value=score,
                title={"text": "Risk Score"},
                gauge={
                    "axis": {"range": [0, 100]},
                    "bar": {"thickness": 0.35},
                    "steps": [
                        {"range": [0, 25], "color": "#00cc96"},
                        {"range": [25, 50], "color": "#FECB52"},
                        {"range": [50, 75], "color": "#FFA15A"},
                        {"range": [75, 100], "color": "#EF553B"},
                    ],
                },
            )
        )
        gauge.update_layout(height=420)
        st.plotly_chart(gauge, use_container_width=True)

st.divider()

# ---------------------------------------------------------
# Findings Explorer
# ---------------------------------------------------------
st.header("Findings Explorer")
left, right = st.columns([1, 3])

with left:
    severity_filter = st.multiselect(
        "Severity",
        sorted(df["risk"].dropna().astype(str).unique()) if has("risk") else [],
    )
    category_filter = st.multiselect(
        "Category",
        sorted(df["category"].dropna().astype(str).unique()) if has("category") else [],
    )
    if has("prediction"):
        prediction_filter = st.multiselect("Prediction", ["Verified", "False Positive"])
    else:
        prediction_filter = []

    probability = st.slider("Minimum ML Confidence", 0.0, 1.0, 0.50, 0.01)
    search = st.text_input("Search URL / Alert")

# ---------------------------------------------------------
# Filtering
# ---------------------------------------------------------
filtered = df.copy()

if severity_filter and has("risk"):
    filtered = filtered[filtered["risk"].astype(str).isin(severity_filter)]

if category_filter and has("category"):
    filtered = filtered[filtered["category"].astype(str).isin(category_filter)]

if prediction_filter and has("prediction"):
    # Convert prediction to consistent int representation
    pred_vals = filtered["prediction"]
    if pred_vals.dtype == bool:
        pred_ints = pred_vals.astype(int)
    elif str(pred_vals.dtype).startswith(("int", "float")):
        pred_ints = pred_vals
    else:
        s = pred_vals.astype(str).str.lower()
        pred_ints = s.isin(["1", "true", "verified", "yes"]).astype(int)
    mask = pd.Series(False, index=filtered.index)
    if "Verified" in prediction_filter:
        mask |= pred_ints >= 1
    if "False Positive" in prediction_filter:
        mask |= pred_ints < 1
    filtered = filtered[mask]

if has("probability"):
    filtered = filtered[filtered["probability"] >= probability]

if search:
    mask = pd.Series(False, index=filtered.index)
    if has("alert"):
        mask |= filtered["alert"].astype(str).str.contains(search, case=False, na=False)
    if has("url"):
        mask |= filtered["url"].astype(str).str.contains(search, case=False, na=False)
    filtered = filtered[mask]

# ---------------------------------------------------------
# Summary
# ---------------------------------------------------------
with right:
    st.success(f"Displaying {len(filtered)} of {len(df)} findings.")
    display_columns = [
        c for c in [
            "alert", "risk", "prediction", "probability",
            "category", "url", "parameter", "final_verdict"
        ] if has(c)
    ]
    st.dataframe(
        filtered[display_columns],
        use_container_width=True,
        hide_index=True,
        height=450,
    )

# ---------------------------------------------------------
# Detailed Findings
# ---------------------------------------------------------
st.divider()
st.header("Finding Details")

if len(filtered):
    options = filtered.index.tolist()
    selected = st.selectbox(
        "Select a finding",
        options,
        format_func=lambda i: filtered.loc[i, "alert"],
    )
    row = filtered.loc[selected]

    left, right = st.columns([2, 1])

    with left:
        st.subheader(row.get("alert", "Unknown"))
        st.markdown(f"**URL:** `{row.get('url','-')}`")
        st.markdown(f"**Parameter:** `{row.get('parameter','-')}`")
        st.markdown(f"**Category:** {row.get('category','-')}")
        st.markdown(f"**Severity:** {row.get('risk','-')}")
        st.markdown("**Evidence**")
        st.code(str(row.get("evidence", "No evidence")), language="text")

    with right:
        if has("prediction"):
            # Determine verdict string robustly
            pred_val = row.get("prediction")
            if isinstance(pred_val, bool):
                verdict = "Verified" if pred_val else "False Positive"
            elif isinstance(pred_val, (int, float)):
                verdict = "Verified" if pred_val >= 1 else "False Positive"
            else:
                s = str(pred_val).lower()
                verdict = "Verified" if s in ("1", "true", "verified", "yes") else "False Positive"
            st.metric("Prediction", verdict)

        if has("probability"):
            st.metric("Confidence", f"{row['probability']:.2%}")

        if has("final_verdict"):
            st.metric("Verification", row["final_verdict"])

# ---------------------------------------------------------
# Recommendations
# ---------------------------------------------------------
st.divider()
st.header("Recommendations")

recommendations = []
if has("category"):
    cats = filtered["category"].astype(str).unique()
    if "sqli" in cats:
        recommendations.append("Use parameterized SQL queries and prepared statements.")
    if "xss" in cats:
        recommendations.append("Sanitize and encode user-controlled output.")
    if "cmdi" in cats:
        recommendations.append("Never execute user input directly in system commands.")
    if "securecookie" in cats:
        recommendations.append("Enable Secure, HttpOnly and SameSite cookie attributes.")
    if "Security Header" in cats:
        recommendations.append("Deploy CSP, HSTS, X-Frame-Options and X-Content-Type-Options.")
    if "pathtraver" in cats:
        recommendations.append("Normalize file paths and restrict filesystem access.")

if recommendations:
    for i, rec in enumerate(recommendations, 1):
        st.info(f"Priority {i}: {rec}")
else:
    st.success("No major remediation recommendations generated.")

# ---------------------------------------------------------
# Export Center
# ---------------------------------------------------------
st.divider()
st.header("Export Center")

c1, c2, c3 = st.columns(3)

with c1:
    st.download_button(
        "Download CSV",
        data=csv_download(filtered),
        file_name="security_report.csv",
        mime="text/csv",
        use_container_width=True,
    )

with c2:
    st.download_button(
        "Download JSON",
        data=json_download(filtered),
        file_name="security_report.json",
        mime="application/json",
        use_container_width=True,
    )

with c3:
    st.button(
        "PDF Report (Coming Soon)",
        use_container_width=True,
        disabled=True,
    )

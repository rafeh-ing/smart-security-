import streamlit as st
import pandas as pd
import io
import json
import numpy as np
from components.header import render as header
from components.run_info import render as run_info
from components.metric_card import render as metric_card
from components.pinnable_metric import render as pinnable_metric
from components.tooltip import render as tooltip
from components.chart import pie, bar
from components.alert_table import render as alert_table
from utils.data_loader import RunData

st.set_page_config(
    page_title="Analysis Dashboard",
    layout="wide",
)

header(
    "ANALYSIS DASHBOARD",
    "Machine Learning Analysis, Verification and Reporting",
)

if not RunData.exists():
    st.error("No completed analysis found.")
    st.stop()

meta = RunData.metadata()
report = RunData.report()
analysis = RunData.analysis()
verification = RunData.verification()

try:
    model = RunData.model_metadata()
except Exception:
    model = {}

# Make a copy for manipulation
analysis_df = analysis.copy()

run_info(meta, report)

st.divider()

# ---------- Pinnable Metrics ----------
if 'pinned_metrics' not in st.session_state:
    st.session_state.pinned_metrics = []

def toggle_pin(key):
    if key in st.session_state.pinned_metrics:
        st.session_state.pinned_metrics.remove(key)
    else:
        st.session_state.pinned_metrics.append(key)
    st.rerun()

metrics = {
    'alerts': ("Alerts", report.get("total_alerts", len(analysis_df))),
    'verified': ("Verified", 0 if verification.empty else (verification["final_verdict"] == "Verified").sum()),
    'manual': ("Manual Review", 0 if verification.empty else (verification["final_verdict"] == "Needs Manual Review").sum()),
    'fp': ("False Positives", 0 if verification.empty else (verification["final_verdict"] == "False Positive").sum()),
}

pinned = st.session_state.pinned_metrics
unpinned = [k for k in metrics if k not in pinned]

if st.button("Reset Layout"):
    st.session_state.pinned_metrics = []
    st.rerun()

if pinned:
    st.subheader("Pinned Metrics")
    cols = st.columns(len(pinned))
    for col, key in zip(cols, pinned):
        with col:
            title, value = metrics[key]
            pinnable_metric(key, title, value, True, toggle_pin)

if unpinned:
    st.subheader("All Metrics")
    for i in range(0, len(unpinned), 4):
        group = unpinned[i:i+4]
        cols = st.columns(len(group))
        for col, key in zip(cols, group):
            with col:
                title, value = metrics[key]
                pinnable_metric(key, title, value, False, toggle_pin)

st.divider()

# ---------- Machine Learning Model ----------
st.subheader("Machine Learning Model")
left, right = st.columns(2)
classifier = model.get("model_file", "Unknown")
dataset_size = model.get("samples") or model.get("dataset_size") or model.get("dataset_samples") or "Unknown"
features = model.get("features", "Unknown")
pca = model.get("pca_components") or model.get("pca") or "Not Available"
balanced_accuracy = model.get("balanced_accuracy")
macro_f1 = model.get("macro_f1")

with left:
    st.markdown(
        f"""
**Classifier**

{classifier}

**Training Dataset**

{dataset_size:,} samples
"""
        if isinstance(dataset_size, int)
        else f"""
**Classifier**

{classifier}

**Training Dataset**

{dataset_size}
"""
    )
    st.markdown(
        f"""
**Features**

{features}

**Dimensionality Reduction**

{pca}
"""
    )

with right:
    tooltip("Balanced Accuracy", "The average accuracy across all classes, accounting for class imbalance.")
    st.metric(
        "Balanced Accuracy",
        f"{balanced_accuracy:.2%}" if isinstance(balanced_accuracy, (int, float)) else "N/A",
    )
    tooltip("Macro F1", "The macro-averaged F1 score, useful for multi-class problems.")
    st.metric(
        "Macro F1",
        f"{macro_f1:.2%}" if isinstance(macro_f1, (int, float)) else "N/A",
    )
    st.metric(
        "Deployment",
        "Production",
    )

st.divider()

# ---------- Endpoint Intelligence ----------
st.subheader("Endpoint Intelligence")

if "url" in analysis_df.columns:
    endpoint_stats = (
        analysis_df
        .groupby("url")
        .agg(
            Total_Findings=("url", "count"),
            Avg_Probability=("probability", "mean") if "probability" in analysis_df.columns else ("url", "count"),
            High_Risk=(
                "risk",
                lambda x: x.astype(str).str.contains("High", case=False).sum()
            ) if "risk" in analysis_df.columns else ("url", "count"),
            Critical=(
                "risk",
                lambda x: x.astype(str).str.contains("Critical", case=False).sum()
            ) if "risk" in analysis_df.columns else ("url", "count"),
        )
        .sort_values("Total_Findings", ascending=False)
    )
else:
    endpoint_stats = pd.DataFrame()

if not endpoint_stats.empty:
    left, right = st.columns([2, 1])
    with left:
        st.markdown("Top Vulnerable Endpoints")
        st.dataframe(endpoint_stats.head(10), use_container_width=True, height=350)
    with right:
        st.markdown("Most Targeted Endpoint")
        top = endpoint_stats.iloc[0]
        st.metric("Endpoint", endpoint_stats.index[0])
        st.metric("Findings", int(top["Total_Findings"]))
        if "Avg_Probability" in endpoint_stats.columns:
            value = top["Avg_Probability"]
            if pd.notna(value):
                st.metric("Avg ML Score", f"{value:.1%}")

    st.markdown("Endpoint Attack Surface")
    st.bar_chart(endpoint_stats["Total_Findings"].head(15))
else:
    st.info("No endpoint information available.")

st.markdown("HTTP Methods")
method_cols = [c for c in analysis_df.columns if c.startswith("method_")]
if method_cols:
    methods = {}
    for col in method_cols:
        methods[col.replace("method_", "")] = int(analysis_df[col].sum())
    st.bar_chart(pd.Series(methods))
else:
    st.info("HTTP method information unavailable.")

st.markdown("Highest Confidence Findings")
if "probability" in analysis_df.columns and len(analysis_df):
    cols = [c for c in ["alert", "url", "risk", "probability", "prediction"] if c in analysis_df.columns]
    highest = analysis_df.sort_values("probability", ascending=False)[cols].head(15)
    st.dataframe(highest, use_container_width=True, height=350)
else:
    st.info("Probability information unavailable.")

st.divider()

# ---------- Interactive Findings Explorer ----------
st.subheader("Interactive Findings Explorer")

filtered_df = analysis_df.copy()

# Search + Filters
col1, col2, col3 = st.columns(3)

with col1:
    search_text = st.text_input("Search", placeholder="Alert, URL, parameter...")

with col2:
    if "risk" in filtered_df.columns:
        risk_options = sorted(filtered_df["risk"].dropna().astype(str).unique())
        selected_risk = st.multiselect("Risk Level", risk_options, default=risk_options)
    else:
        selected_risk = []

with col3:
    if "category" in filtered_df.columns:
        category_options = sorted(filtered_df["category"].dropna().astype(str).unique())
        selected_category = st.multiselect("Category", category_options, default=category_options)
    else:
        selected_category = []

# Second row
col1, col2, col3 = st.columns(3)

with col1:
    if "prediction" in filtered_df.columns:
        prediction_options = {0: "Likely False Positive", 1: "Likely Vulnerability"}
        selected_prediction = st.multiselect(
            "ML Prediction",
            options=list(prediction_options.keys()),
            default=list(prediction_options.keys()),
            format_func=lambda x: prediction_options[x]
        )
    else:
        selected_prediction = []

with col2:
    if "probability" in filtered_df.columns:
        min_prob = float(filtered_df["probability"].min())
        max_prob = float(filtered_df["probability"].max())
        probability_range = st.slider(
            "Probability",
            min_value=0.0,
            max_value=1.0,
            value=(min_prob, max_prob),
            step=0.01
        )
    else:
        probability_range = (0.0, 1.0)

with col3:
    sortable_columns = list(filtered_df.columns)
    sort_column = st.selectbox("Sort By", sortable_columns)
    ascending = st.checkbox("Ascending", value=False)

# Apply filters
if search_text:
    mask = pd.Series(False, index=filtered_df.index)
    for column in ["alert", "url", "parameter", "category"]:
        if column in filtered_df.columns:
            mask |= filtered_df[column].fillna("").astype(str).str.contains(search_text, case=False, regex=False)
    filtered_df = filtered_df[mask]

if "risk" in filtered_df.columns and selected_risk:
    filtered_df = filtered_df[filtered_df["risk"].astype(str).isin(selected_risk)]

if "category" in filtered_df.columns and selected_category:
    filtered_df = filtered_df[filtered_df["category"].astype(str).isin(selected_category)]

if "prediction" in filtered_df.columns and selected_prediction:
    filtered_df = filtered_df[filtered_df["prediction"].isin(selected_prediction)]

if "probability" in filtered_df.columns:
    filtered_df = filtered_df[filtered_df["probability"].between(probability_range[0], probability_range[1])]

filtered_df = filtered_df.sort_values(sort_column, ascending=ascending)

# Live Statistics
st.markdown("Filter Results")
c1, c2, c3, c4 = st.columns(4)
c1.metric("Displayed Findings", len(filtered_df))
if "prediction" in filtered_df.columns:
    c2.metric("Likely Vulnerabilities", int(filtered_df["prediction"].sum()))
if "probability" in filtered_df.columns:
    c3.metric("Average Probability", f"{filtered_df['probability'].mean():.2%}")
if "url" in filtered_df.columns:
    c4.metric("Unique Endpoints", filtered_df["url"].nunique())

st.divider()

# ---------- Executive Security Assessment ----------
st.subheader("Executive Security Assessment")

assessment_col, recommendation_col = st.columns([2, 1])

total_findings = len(filtered_df)
critical_count = high_count = medium_count = low_count = 0
if "risk" in filtered_df.columns:
    risk_lower = filtered_df["risk"].fillna("").astype(str).str.lower()
    critical_count = risk_lower.str.contains("critical").sum()
    high_count = risk_lower.str.contains("high").sum()
    medium_count = risk_lower.str.contains("medium").sum()
    low_count = risk_lower.str.contains("low").sum()

predicted_tp = 0
if "prediction" in filtered_df.columns:
    predicted_tp = int(filtered_df["prediction"].fillna(0).astype(int).sum())

avg_probability = None
if "probability" in filtered_df.columns:
    avg_probability = float(filtered_df["probability"].mean())

top_category = "N/A"
if "category" in filtered_df.columns and len(filtered_df):
    top_category = filtered_df["category"].value_counts().idxmax()

top_endpoint = "N/A"
if "url" in filtered_df.columns and len(filtered_df):
    top_endpoint = filtered_df["url"].value_counts().idxmax()

with assessment_col:
    st.markdown("Executive Summary")
    summary = f"""
**Latest Scan Overview**

- Total findings analysed: **{total_findings}**
- Predicted vulnerabilities: **{predicted_tp}**
- Critical findings: **{critical_count}**
- High risk findings: **{high_count}**
- Medium risk findings: **{medium_count}**
- Low risk findings: **{low_count}**
- Most frequent category: **{top_category}**
- Most affected endpoint: `{top_endpoint}`
"""
    if avg_probability is not None:
        summary += f"- Average ML probability: **{avg_probability:.2%}**"
    st.markdown(summary)

with recommendation_col:
    st.markdown("Recommendations")
    recommendations = []
    if critical_count:
        recommendations.append("Immediately investigate Critical findings.")
    if high_count > 10:
        recommendations.append("Review High risk findings as priority.")
    if avg_probability is not None:
        if avg_probability > 0.90:
            recommendations.append("Model confidence is very high.")
        elif avg_probability > 0.70:
            recommendations.append("Model confidence is high.")
        else:
            recommendations.append("Review lower-confidence findings manually.")
    if top_category != "N/A":
        recommendations.append(f"Prioritize remediation of **{top_category}** findings.")
    if top_endpoint != "N/A":
        recommendations.append(f"Review endpoint: `{top_endpoint}`")
    if not recommendations:
        recommendations.append("No recommendations available.")
    for rec in recommendations:
        st.markdown(rec)

st.markdown("Top Remediation Priorities")
if "probability" in filtered_df.columns and "prediction" in filtered_df.columns:
    cols = [c for c in ["alert", "url", "risk", "category", "probability"] if c in filtered_df.columns]
    priorities = filtered_df[filtered_df["prediction"] == 1].sort_values("probability", ascending=False)[cols].head(10)
    st.dataframe(priorities, use_container_width=True, height=350)
else:
    st.info("No remediation priorities available.")

st.markdown("Endpoint Requiring Immediate Attention")
if "url" in filtered_df.columns:
    endpoint_focus = filtered_df.groupby("url").size().sort_values(ascending=False).head(10)
    st.bar_chart(endpoint_focus)
else:
    st.info("Endpoint information unavailable.")

st.markdown("Category Breakdown")
if "category" in filtered_df.columns:
    st.bar_chart(filtered_df["category"].value_counts())
else:
    st.info("Category information unavailable.")

st.divider()

# ---------- Vulnerability Investigation Panel ----------
st.subheader("Vulnerability Investigation")

if len(filtered_df):
    display_columns = [c for c in ["alert", "url", "risk", "category", "probability"] if c in filtered_df.columns]
    selector = st.selectbox(
        "Select a finding",
        filtered_df.index,
        format_func=lambda idx: (
            f"{filtered_df.loc[idx,'alert']}  |  {filtered_df.loc[idx,'url']}"
            if "alert" in filtered_df.columns and "url" in filtered_df.columns
            else str(idx)
        )
    )
    finding = filtered_df.loc[selector]
else:
    st.info("No findings available.")
    finding = None

if finding is not None:
    st.markdown("---")
    st.markdown("Finding Overview")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Risk", finding.get("risk", "N/A"))
    c2.metric("Category", finding.get("category", "N/A"))
    if "probability" in finding.index:
        c3.metric("ML Probability", f"{finding['probability']:.2%}")
    else:
        c3.metric("ML Probability", "N/A")
    prediction_text = "Unknown"
    if "prediction" in finding.index:
        prediction_text = "Likely Vulnerability" if int(finding["prediction"]) == 1 else "Likely False Positive"
    c4.metric("Prediction", prediction_text)

    st.markdown("Technical Details")
    left, right = st.columns(2)
    technical_fields = ["url", "parameter", "method", "confidence", "risk", "category", "alert"]
    with left:
        for field in technical_fields:
            if field in finding.index:
                st.markdown(f"**{field.replace('_', ' ').title()}**")
                st.code(str(finding[field]))
    with right:
        optional = ["evidence", "attack", "otherinfo", "description", "solution"]
        for field in optional:
            if field in finding.index:
                value = str(finding[field])
                if value and value != "nan":
                    st.markdown(f"**{field.title()}**")
                    st.text_area("", value, height=120, disabled=True, key=field)

    st.markdown("Machine Learning Features")
    if "features" in finding.index:
        features = finding["features"]
        if isinstance(features, dict):
            feature_df = pd.DataFrame({"Feature": list(features.keys()), "Value": list(features.values())})
            st.dataframe(feature_df, use_container_width=True, height=400)
        else:
            st.info("Feature vector unavailable.")
    else:
        st.info("No feature vector stored.")

    st.markdown("Verification")
    verification_fields = ["final_verdict", "verification_logs"]
    for field in verification_fields:
        if field in finding.index:
            st.markdown(f"**{field.replace('_', ' ').title()}**")
            st.code(str(finding[field]))

    with st.expander("Raw Finding Data"):
        st.json({k: (v if not isinstance(v, np.generic) else v.item()) for k, v in finding.items()})

st.divider()

# ---------- Reporting & Export Center ----------
st.subheader("Reporting & Export Center")

left, right = st.columns([2, 1])

with left:
    st.markdown("Executive Summary")
    report_lines = []
    report_lines.append("# Security Scan Summary")
    report_lines.append("")
    report_lines.append(f"Total Findings: {len(filtered_df)}")
    if "prediction" in filtered_df.columns:
        tp = int(filtered_df["prediction"].sum())
        fp = len(filtered_df) - tp
        report_lines.append(f"Likely Vulnerabilities: {tp}")
        report_lines.append(f"Likely False Positives: {fp}")
    if "risk" in filtered_df.columns:
        risk = filtered_df["risk"].fillna("Unknown").value_counts()
        report_lines.append("")
        report_lines.append("Risk Distribution")
        for k, v in risk.items():
            report_lines.append(f"- {k}: {v}")
    if "category" in filtered_df.columns:
        cats = filtered_df["category"].value_counts().head(10)
        report_lines.append("")
        report_lines.append("Top Categories")
        for k, v in cats.items():
            report_lines.append(f"- {k}: {v}")
    executive_report = "\n".join(report_lines)
    st.text_area("", executive_report, height=350, disabled=True)

with right:
    st.markdown("Export")
    csv = filtered_df.to_csv(index=False).encode("utf-8")
    st.download_button(
        "Download CSV",
        csv,
        file_name="filtered_findings.csv",
        mime="text/csv"
    )
    json_data = json.dumps(filtered_df.to_dict(orient="records"), indent=2, default=str)
    st.download_button(
        "Download JSON",
        json_data,
        file_name="filtered_findings.json",
        mime="application/json"
    )
    st.download_button(
        "Executive Report",
        executive_report,
        file_name="executive_report.txt",
        mime="text/plain"
    )

st.markdown("Current Scan Metadata")
meta_table = {}
meta_table["Displayed Findings"] = len(filtered_df)
if "url" in filtered_df.columns:
    meta_table["Unique Endpoints"] = filtered_df["url"].nunique()
if "category" in filtered_df.columns:
    meta_table["Categories"] = filtered_df["category"].nunique()
if "prediction" in filtered_df.columns:
    meta_table["Predicted Vulnerabilities"] = int(filtered_df["prediction"].sum())
if "probability" in filtered_df.columns:
    meta_table["Average Probability"] = round(filtered_df["probability"].mean(), 4)
st.table(pd.DataFrame(meta_table.items(), columns=["Metric", "Value"]))

st.markdown("Highest Priority Findings")
priority_columns = [c for c in ["alert", "url", "risk", "probability", "category"] if c in filtered_df.columns]
if "probability" in filtered_df.columns and len(filtered_df):
    st.dataframe(
        filtered_df.sort_values("probability", ascending=False)[priority_columns].head(20),
        use_container_width=True,
        height=400
    )
else:
    st.info("No probability information available.")

st.divider()

# ---------- Final Alert Table (using filtered_df) ----------
st.subheader("Latest Alerts")
# Use filtered_df (already filtered and sorted) and show first 25
alert_table(filtered_df.head(25))

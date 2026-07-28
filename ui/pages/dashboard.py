import streamlit as st

from components.header import render as header
from components.run_info import render as run_info
from components.metric_card import render as metric_card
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

# ==========================================================
# Load latest run
# ==========================================================

if not RunData.exists():
    st.error("No completed analysis found.")
    st.stop()

meta = RunData.metadata()
report = RunData.report()
analysis = RunData.analysis()
verification = RunData.verification()

# Optional model metadata
try:
    model = RunData.model_metadata()
except Exception:
    model = {}

run_info(meta, report)

st.divider()

# ==========================================================
# Machine Learning Model
# ==========================================================

st.subheader("Machine Learning Model")

left, right = st.columns(2)

classifier = model.get("model_file", "Unknown")

dataset_size = (
    model.get("samples")
    or model.get("dataset_size")
    or model.get("dataset_samples")
    or "Unknown"
)

features = model.get("features", "Unknown")

pca = (
    model.get("pca_components")
    or model.get("pca")
    or "Not Available"
)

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

    st.metric(
        "Balanced Accuracy",
        (
            f"{balanced_accuracy:.2%}"
            if isinstance(balanced_accuracy, (int, float))
            else "N/A"
        ),
    )

    st.metric(
        "Macro F1",
        (
            f"{macro_f1:.2%}"
            if isinstance(macro_f1, (int, float))
            else "N/A"
        ),
    )

    st.metric(
        "Deployment",
        "Production",
    )

st.divider()

# ==========================================================
# Scan Summary
# ==========================================================

verified = 0
manual = 0
false_positive = 0

if not verification.empty and "final_verdict" in verification.columns:

    verified = (
        verification["final_verdict"] == "Verified"
    ).sum()

    manual = (
        verification["final_verdict"] == "Needs Manual Review"
    ).sum()

    false_positive = (
        verification["final_verdict"] == "False Positive"
    ).sum()

total_alerts = report.get("total_alerts", len(analysis))

c1, c2, c3, c4 = st.columns(4)

with c1:
    metric_card("Alerts", total_alerts)

with c2:
    metric_card("Verified", verified)

with c3:
    metric_card("Manual Review", manual)

with c4:
    metric_card("False Positives", false_positive)

st.divider()

# ==========================================================
# Analytics
# ==========================================================

left, right = st.columns(2)

with left:

    risk_distribution = report.get("risk_distribution")

    if risk_distribution:

        pie(
            "Risk Distribution",
            list(risk_distribution.keys()),
            list(risk_distribution.values()),
        )

with right:

    categories = report.get("categories")

    if categories:

        bar(
            "Alert Categories",
            list(categories.keys()),
            list(categories.values()),
        )

st.divider()

# ==========================================================
# Latest Alerts
# ==========================================================

st.subheader("Latest Alerts")

if not verification.empty:

    preferred_columns = [
        "alert",
        "category",
        "risk",
        "prediction",
        "probability",
        "final_verdict",
    ]

    available_columns = [
        c for c in preferred_columns if c in verification.columns
    ]

    alert_table(
        verification[available_columns].head(25)
    )

else:

    alert_table(
        analysis.head(25)
    )

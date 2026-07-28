import json

import pandas as pd
import streamlit as st

from utils.data_loader import RunData

st.set_page_config(
    page_title="Reports",
    page_icon="📑",
    layout="wide",
)

# ==========================================================
# Load Data
# ==========================================================

analysis = RunData.analysis()
verification = RunData.verification()
report = RunData.report()
meta = RunData.metadata()

# Prefer verification results if available
df = verification if not verification.empty else analysis

st.title("📑 Report Center")

if df.empty:
    st.warning("No analysis results available.")
    st.stop()

# ==========================================================
# Helper Functions
# ==========================================================


def has(column: str) -> bool:
    return column in df.columns


def csv_download(dataframe: pd.DataFrame):
    return dataframe.to_csv(index=False).encode("utf-8")


def json_download(dataframe: pd.DataFrame):
    return dataframe.to_json(
        orient="records",
        indent=2,
    ).encode("utf-8")


# ==========================================================
# Dataset Summary
# ==========================================================

with st.expander("📊 Dataset Summary", expanded=True):

    total_alerts = len(df)

    total_features = len(df.columns)

    categories = (
        df["category"].nunique()
        if has("category")
        else 0
    )

    verified_rate = "-"

    if has("final_verdict"):

        verified_rate = (
            df["final_verdict"]
            .eq("Verified")
            .mean()
        )

        verified_rate = f"{verified_rate:.1%}"

    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        "Alerts",
        total_alerts,
    )

    c2.metric(
        "Columns",
        total_features,
    )

    c3.metric(
        "Categories",
        categories,
    )

    c4.metric(
        "Verification Rate",
        verified_rate,
    )

    st.divider()

    st.subheader("Dataset Statistics")

    st.dataframe(
        df.describe(include="all"),
        width="stretch",
    )

    st.divider()

    c1, c2 = st.columns(2)

    with c1:

        st.download_button(
            "⬇ Download CSV",
            data=csv_download(df),
            file_name="analysis_report.csv",
            mime="text/csv",
            width="stretch",
        )

    with c2:

        st.download_button(
            "⬇ Download JSON",
            data=json_download(df),
            file_name="analysis_report.json",
            mime="application/json",
            width="stretch",
        )

# ==========================================================
# Prediction Report
# ==========================================================

with st.expander("🤖 Prediction Report"):

    if has("prediction"):

        positives = int((df["prediction"] == 1).sum())

        negatives = int((df["prediction"] == 0).sum())

        probability = "-"

        if has("probability"):

            probability = f"{df['probability'].mean():.2%}"

        c1, c2, c3 = st.columns(3)

        c1.metric(
            "Predicted Vulnerabilities",
            positives,
        )

        c2.metric(
            "Predicted False Positives",
            negatives,
        )

        c3.metric(
            "Average Probability",
            probability,
        )

        export_columns = [
            c
            for c in [
                "alert",
                "prediction",
                "probability",
                "risk",
                "category",
            ]
            if has(c)
        ]

        st.download_button(
            "⬇ Download Prediction Report",
            data=csv_download(df[export_columns]),
            file_name="prediction_report.csv",
            mime="text/csv",
            width="stretch",
        )

    else:

        st.info("Prediction results are not available.")

# ==========================================================
# Verification Report
# ==========================================================

with st.expander("✅ Verification Report"):

    if has("final_verdict"):

        verdicts = df["final_verdict"].value_counts()

        st.bar_chart(
            verdicts,
            width="stretch",
        )

        st.dataframe(
            verdicts.rename_axis("Verdict")
            .reset_index(name="Count"),
            width="stretch",
        )

        export_columns = [
            c
            for c in [
                "alert",
                "risk",
                "category",
                "prediction",
                "probability",
                "final_verdict",
                "url",
                "parameter",
            ]
            if has(c)
        ]

        st.download_button(
            "⬇ Download Verification Report",
            data=csv_download(df[export_columns]),
            file_name="verification_report.csv",
            mime="text/csv",
            width="stretch",
        )

    else:

        st.info(
            "No verification results are available."
        )

# ==========================================================
# Run Metadata
# ==========================================================

with st.expander("ℹ Analysis Run"):

    st.json(meta)

# ==========================================================
# Raw Report
# ==========================================================

with st.expander("📄 Raw Report"):

    st.json(report)

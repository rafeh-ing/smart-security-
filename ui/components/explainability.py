import streamlit as st
import pandas as pd
from pathlib import Path


def explainability():

    # ==========================================================
    # Paths
    # ==========================================================

    ROOT = Path(__file__).resolve().parents[2]

    DATA = ROOT / "processed" / "platform" / "platform_dataset.csv"
    SHAP_TOP10 = ROOT / "reports" / "shap_top10.png"
    SHAP_BEESWARM = ROOT / "reports" / "shap_beeswarm.png"
    FEATURES = ROOT / "reports" / "security_feature_importance.csv"

    df = pd.read_csv(DATA)

    st.title("🧠 Explainable AI")

    st.markdown("""
This module explains how the Machine Learning classifier evaluates
security alerts and identifies the features that contribute the most
to each prediction.
""")

    st.divider()

    # ==========================================================
    # Alert Selection
    # ==========================================================

    selected = st.selectbox(
        "Select an Alert",
        df.index,
        format_func=lambda i: f"{df.loc[i,'alert']} ({df.loc[i,'risk']})"
    )

    row = df.loc[selected]

    col1, col2 = st.columns([2, 1])

    with col1:

        st.subheader("Alert Information")

        st.write("**Alert:**", row["alert"])
        st.write("**Risk:**", row["risk"])
        st.write("**Category:**", row["category"])
        st.write("**Method:**", row["method"])
        st.write("**URL:**", row["url"])

        parameter = row["param"]

        if pd.isna(parameter):
            parameter = "N/A"

        st.write("**Parameter:**", parameter)

    with col2:

        st.subheader("Prediction")

        if row["prediction"] == 1:
            st.success("Real Vulnerability")
        else:
            st.error("Scanner Noise")

        probability = float(row["proba_tp"])

        st.metric(
            "Confidence",
            f"{probability:.1%}"
        )

        st.progress(probability)

    st.divider()

    # ==========================================================
    # Technical Features
    # ==========================================================

    st.subheader("Technical Features Used by the Model")

    technical = {
        "Risk Score": row["risk_score"],
        "Confidence Score": row["confidence_score"],
        "Parameter Location": row["param_location"],
        "Needs Verification": row["needs_verification"],
        "Final Verdict": row["final_verdict"]
    }

    st.json(technical)

    st.divider()

    # ==========================================================
    # SHAP
    # ==========================================================

    st.subheader("Global Explainability")

    left, right = st.columns(2)

    with left:

        st.markdown("### Top 10 Features")

        if SHAP_TOP10.exists():
            st.image(str(SHAP_TOP10), width="stretch")
        else:
            st.warning("shap_top10.png not found.")

    with right:

        st.markdown("### SHAP Beeswarm")

        if SHAP_BEESWARM.exists():
            st.image(str(SHAP_BEESWARM), width="stretch")
        else:
            st.warning("shap_beeswarm.png not found.")

    st.divider()

    # ==========================================================
    # Feature Importance
    # ==========================================================

    st.subheader("Global Feature Importance")

    if FEATURES.exists():

        importance = pd.read_csv(FEATURES)

        st.dataframe(
            importance,
            width="stretch",
            hide_index=True
        )

        if len(importance.columns) >= 2:

            importance = importance.sort_values(
                by=importance.columns[1],
                ascending=False
            )

            st.bar_chart(
                importance.set_index(
                    importance.columns[0]
                )
            )

    else:

        st.warning("security_feature_importance.csv not found.")

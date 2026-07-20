import streamlit as st
import pandas as pd

from components.data_loader import load_platform_dataset


def scan_results():

    df = load_platform_dataset()

    st.title("📋 Scan Results")

    st.caption("Explore classified vulnerabilities and analyst decisions")

    st.divider()

    # -------------------------
    # Filters
    # -------------------------

    c1, c2, c3 = st.columns(3)

    risk_filter = c1.multiselect(
        "Risk",
        sorted(df["risk"].dropna().unique()),
        default=sorted(df["risk"].dropna().unique())
    )

    category_filter = c2.multiselect(
        "Category",
        sorted(df["category"].dropna().unique()),
        default=sorted(df["category"].dropna().unique())
    )

    verdict_filter = c3.multiselect(
        "Final Verdict",
        sorted(df["final_verdict"].dropna().unique()),
        default=sorted(df["final_verdict"].dropna().unique())
    )

    filtered = df[
        df["risk"].isin(risk_filter)
        &
        df["category"].isin(category_filter)
        &
        df["final_verdict"].isin(verdict_filter)
    ]

    st.success(f"{len(filtered)} alerts displayed")

    st.dataframe(
        filtered,
        width="stretch",
        hide_index=True
    )

    st.divider()

    st.subheader("Alert Inspector")

    if len(filtered):

        idx = st.selectbox(
            "Select Alert",
            filtered.index
        )

        row = filtered.loc[idx]

        st.json({
            "Alert": row["alert"],
            "Category": row["category"],
            "Risk": row["risk"],
            "Confidence": row["confidence"],
            "Prediction": int(row["prediction"]),
            "Probability": round(row["proba_tp"],3),
            "Needs Verification": bool(row["needs_verification"]),
            "Final Verdict": row["final_verdict"]
        })


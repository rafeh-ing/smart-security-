import streamlit as st
import plotly.express as px

from components.data_loader import load_platform_dataset

def dashboard():

    df = load_platform_dataset()

    st.title("🛡 Smart Security Verification Platform")

    st.caption("AI-powered vulnerability classification, verification and payload recommendation")

    st.divider()

    # ===========================
    # KPI CARDS
    # ===========================

    total_alerts = len(df)

    verified = (
        df["final_verdict"]
        .eq("Verified Vulnerability")
        .sum()
    )

    pending = (
        df["needs_verification"]
        .sum()
    )

    payloads = (
        df["recommended_payloads"]
        .astype(str)
        .ne("[]")
        .sum()
    )

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Alerts", total_alerts)
    c2.metric("Verified", verified)
    c3.metric("Needs Verification", pending)
    c4.metric("Payload Coverage", payloads)

    st.divider()

    # ===========================
    # CHARTS
    # ===========================

    left, right = st.columns(2)

    with left:

        st.subheader("Risk Distribution")

        risk = (
            df["risk"]
            .fillna("Unknown")
            .value_counts()
            .reset_index()
        )

        risk.columns = ["Risk", "Count"]

        fig = px.pie(

            risk,

            names="Risk",

            values="Count",

            hole=0.45

        )

        st.plotly_chart(
            fig,
            width="stretch"
        )

    with right:

        st.subheader("Vulnerability Categories")

        cat = (
            df["category"]
            .value_counts()
            .reset_index()
        )

        cat.columns = ["Category", "Count"]

        fig = px.bar(

            cat,

            x="Category",

            y="Count"

        )

        st.plotly_chart(
            fig,
            width="stretch"
        )

    st.divider()

    st.subheader("Recent Alerts")

    cols = [
        "alert",
        "category",
        "risk",
        "final_verdict"
    ]

    st.dataframe(

        df[cols].head(15),

        width="stretch",

        hide_index=True

    )

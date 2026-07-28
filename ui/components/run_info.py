import streamlit as st


def render(metadata: dict, report: dict):

    st.subheader("Execution Summary")

    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        "Run",
        metadata.get("run", "-"),
    )

    c2.metric(
        "Source",
        metadata.get("source", "-"),
    )

    c3.metric(
        "Generated",
        metadata.get("created", "-"),
    )

    c4.metric(
        "Alerts",
        report.get("total_alerts", 0),
    )

    st.divider()

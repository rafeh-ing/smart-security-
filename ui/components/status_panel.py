import streamlit as st


def render():

    st.subheader("System Status")

    c1, c2, c3 = st.columns(3)

    c1.metric(
        "Backend",
        "Online",
    )

    c2.metric(
        "Analysis",
        "Ready",
    )

    c3.metric(
        "Payload Engine",
        "Ready",
    )

    st.divider()

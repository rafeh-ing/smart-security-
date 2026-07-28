import streamlit as st

from utils.data_loader import RunData


def render():

    with st.sidebar:

        st.title("SMART SECURITY PLATFORM")

        st.caption("AI-Assisted Vulnerability Analysis")

        st.divider()

        st.page_link(
            "app.py",
            label="Overview",
        )

        st.page_link(
            "pages/live_scan.py",
            label="Live Scan",
        )

        st.page_link(
            "pages/dashboard.py",
            label="Analysis Dashboard",
        )

        st.page_link(
            "pages/scan_results.py",
            label="Scan Results",
        )

        st.page_link(
            "pages/payload_engine.py",
            label="Payload Intelligence",
        )

        st.page_link(
            "pages/reports.py",
            label="Reports",
        )

        st.page_link(
            "pages/settings.py",
            label="Settings",
        )

        st.divider()

        if RunData.exists():

            meta = RunData.metadata()

            st.caption("Latest Run")

            st.code(
                meta.get("run", "-")
            )

        else:

            st.info("No analysis has been executed yet.")

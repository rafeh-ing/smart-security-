import requests
import streamlit as st

from components.header import render as header
from components.sidebar import render as sidebar


API = "http://127.0.0.1:8000"


st.set_page_config(
    page_title="Scanner",
    layout="wide",
)

sidebar()

header(
    "Scanner",
    "Execute an OWASP ZAP live scan",
)

# ======================================================
# Configuration
# ======================================================

st.subheader("Target Configuration")

project = st.text_input(
    "Project Name",
    placeholder="benchmark_live",
)

target = st.text_input(
    "Target URL",
    placeholder="http://localhost:3000",
)

profile = st.selectbox(
    "Scan Profile",
    [
        "Standard",
    ],
)

st.divider()

# ======================================================
# Expected Outputs
# ======================================================

st.subheader("Generated Outputs")

col1, col2 = st.columns(2)

with col1:

    st.write("scan.json")

    st.write("analysis.json")

with col2:

    st.write("verification.json")

    st.write("report.json")

st.divider()

# ======================================================
# Execute
# ======================================================

if st.button(
    "START SCAN",
    width="stretch",
):

    if not project.strip():

        st.error("Project name is required.")

        st.stop()

    if not target.strip():

        st.error("Target URL is required.")

        st.stop()

    if not target.startswith(
        (
            "http://",
            "https://",
        )
    ):

        st.error("Invalid URL.")

        st.stop()

    progress = st.progress(0)

    status = st.empty()

    status.write("Initializing scanner...")

    progress.progress(10)

    try:

        status.write("Submitting scan request...")

        progress.progress(30)

        response = requests.post(

            f"{API}/scan/live",

            json={

                "project_name": project,

                "target_url": target,

            },

            timeout=None,

        )

        progress.progress(80)

        response.raise_for_status()

        result = response.json()

        progress.progress(100)

        status.write("Completed.")

        st.success("Scan completed successfully.")

        st.divider()

        st.subheader("Run Summary")

        c1, c2 = st.columns(2)

        c1.metric(

            "Run",

            result["run"],

        )

        c2.metric(

            "Alerts",

            result["alerts"],

        )

        st.divider()

        nav1, nav2, nav3 = st.columns(3)

        if nav1.button("Analysis"):

            st.switch_page("pages/dashboard.py")

        if nav2.button("Verification"):

            st.switch_page("pages/verification.py")

        if nav3.button("Overview"):

            st.switch_page("app.py")

    except Exception as e:

        st.error(str(e))

import requests
import streamlit as st
import pandas as pd
from pathlib import Path
from components.header import render as header
from components.sidebar import render as sidebar
from utils.data_loader import RunData
import os

API_BASE = os.getenv("API_URL", "http://localhost:8000")
st.set_page_config(
    page_title="Scanner",
    layout="wide",
)

# Sidebar navigation (main)
sidebar()

# Back button in sidebar
st.sidebar.markdown("---")
if st.sidebar.button("← Back", use_container_width=True):
    st.switch_page("app.py")

header(
    "SCANNER",
    "Run a live scan or upload an existing ZAP scan JSON",
)

# --------------------------------------------------
# Tabs: Live Scan | Upload Scan
# --------------------------------------------------
tab1, tab2 = st.tabs(["Live Scan", "Upload Scan"])

# ======================================================
# TAB 1: Live Scan
# ======================================================
with tab1:
    st.subheader("Target Configuration")
    project = st.text_input("Project Name", placeholder="benchmark_live", key="live_project")
    target = st.text_input("Target URL", placeholder="http://localhost:3000", key="live_target")
    profile = st.selectbox("Scan Profile", ["Standard"])

    st.divider()
    st.subheader("Generated Outputs")
    col1, col2 = st.columns(2)
    with col1:
        st.write("scan.json")
        st.write("analysis.json")
    with col2:
        st.write("verification.json")
        st.write("report.json")

    st.divider()

    # ---- Scan trigger ----
    if st.button("START SCAN", width="stretch", key="start_scan"):
        if not project.strip():
            st.error("Project name is required.")
            st.stop()
        if not target.strip():
            st.error("Target URL is required.")
            st.stop()
        if not target.startswith(("http://", "https://")):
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
                f"{API_BASE}/scan/live",
                json={"project_name": project, "target_url": target},
                timeout=None,
            )
            progress.progress(80)
            response.raise_for_status()
            result = response.json()
            progress.progress(100)
            status.write("Completed.")

            # Store results in session state
            st.session_state.live_scan_result = result
            st.session_state.live_scan_project = project
            st.session_state.live_scan_target = target

            # Rerun to display results
            st.rerun()

        except Exception as e:
            st.error(f"Scan failed: {e}")

    # ---- Display stored results if they exist ----
    if st.session_state.get("live_scan_result") is not None:
        result = st.session_state.live_scan_result
        project = st.session_state.live_scan_project
        target = st.session_state.live_scan_target

        st.success("Scan completed successfully.")

        st.divider()
        st.subheader("Run Summary")

        run_id = result.get("run", "N/A")
        alerts_count = result.get("alerts", 0)

        c1, c2 = st.columns(2)
        c1.metric("Run", run_id)
        c2.metric("Alerts", alerts_count)

        with st.expander("View Full Scan Details", expanded=True):
            st.write(f"**Project:** {project}")
            st.write(f"**Target:** {target}")
            st.write(f"**Run ID:** {run_id}")
            st.write(f"**Total Alerts:** {alerts_count}")

            report = result.get("report")
            if report and isinstance(report, dict):
                risk_dist = report.get("risk_distribution")
                if risk_dist:
                    st.bar_chart(risk_dist)

        # ---- Show Alert Details ----
        show_alerts_key = "show_alerts_live"
        if st.button("Show Alert Details", key="toggle_live_alerts", use_container_width=True):
            st.session_state[show_alerts_key] = not st.session_state.get(show_alerts_key, False)

        if st.session_state.get(show_alerts_key, False):
            st.subheader("Alerts from this scan")
            if RunData.exists():
                analysis_df = RunData.analysis()
                if not analysis_df.empty:
                    st.dataframe(analysis_df.head(25))
                else:
                    st.info("No alerts found in the analysis data.")
            else:
                st.warning("Analysis data not yet available. Please refresh or check the run.")

        # ---------- Navigation Buttons ----------
        st.write("Navigate to:")
        nav1, nav2, nav3 = st.columns(3)
        if nav1.button("Dashboard", use_container_width=True):
            st.switch_page("pages/dashboard.py")
        if nav2.button("Scan Results", use_container_width=True):
            st.switch_page("pages/scan_results.py")
        if nav3.button("Overview", use_container_width=True):
            st.switch_page("app.py")

# ======================================================
# TAB 2: Upload Scan
# ======================================================
with tab2:
    st.subheader("Upload an Existing Scan JSON")
    st.markdown("Upload a ZAP scan JSON file (from `run_scan.py` or exported from ZAP).")
    uploaded_file = st.file_uploader(
        "Choose a JSON file",
        type="json",
        key="uploaded_file",
    )

    if uploaded_file is not None:
        if st.button("Analyse Upload", width="stretch", key="upload_btn"):
            with st.spinner("Uploading and analysing..."):
                try:
                    files = {"file": (uploaded_file.name, uploaded_file.getvalue(), "application/json")}
                    response = requests.post(
                        f"{API_BASE}/scan/upload",
                        files=files,
                        timeout=60,
                    )

                    if response.status_code != 200:
                        st.error(f"Upload failed (HTTP {response.status_code}): {response.text}")
                        st.stop()

                    result = response.json()

                    # Store result in session state
                    st.session_state.upload_scan_result = result

                    # Rerun to display results
                    st.rerun()

                except requests.exceptions.ConnectionError:
                    st.error("Cannot connect to the API server. Is it running?")
                except requests.exceptions.JSONDecodeError:
                    st.error("The server returned an invalid JSON response. Please check the backend.")
                    st.code(response.text, language="text")
                except Exception as e:
                    st.error(f"Upload failed: {e}")

        # ---- Display stored upload results if they exist ----
        if st.session_state.get("upload_scan_result") is not None:
            result = st.session_state.upload_scan_result

            if isinstance(result, dict):
                st.success("Upload and analysis completed.")
                st.divider()
                st.subheader("Upload Summary")

                run_id = result.get("run", "N/A")
                alerts_found = result.get("alerts_found", 0)
                source = result.get("source", "uploaded_scan")

                c1, c2, c3 = st.columns(3)
                c1.metric("Run", run_id)
                c2.metric("Alerts Found", alerts_found)
                c3.metric("Source", source)

                report = result.get("report")
                if report and isinstance(report, dict):
                    st.subheader("Report Overview")
                    col1, col2 = st.columns(2)
                    with col1:
                        risk_dist = report.get("risk_distribution")
                        if risk_dist:
                            st.bar_chart(risk_dist)
                    with col2:
                        categories = report.get("categories")
                        if categories:
                            cat_df = pd.DataFrame(
                                list(categories.items()),
                                columns=["Category", "Count"]
                            )
                            st.dataframe(cat_df)

            elif isinstance(result, list):
                st.warning("Upload succeeded, but the backend returned a list of alerts (not a summary dict).")
                st.info(f"Received {len(result)} alerts. Displaying first 5 as preview:")
                st.dataframe(pd.DataFrame(result[:5]))

            else:
                st.error(f"Unexpected response format: {type(result)}")
                st.json(result)

            # ---- Show Alert Details for upload ----
            show_alerts_key = "show_alerts_upload"
            if st.button("Show Alert Details", key="toggle_upload_alerts", use_container_width=True):
                st.session_state[show_alerts_key] = not st.session_state.get(show_alerts_key, False)

            if st.session_state.get(show_alerts_key, False):
                st.subheader("Alerts from this upload")
                if RunData.exists():
                    analysis_df = RunData.analysis()
                    if not analysis_df.empty:
                        st.dataframe(analysis_df.head(25))
                    else:
                        st.info("No alerts found in the analysis data.")
                else:
                    st.warning("Analysis data not yet available. Please refresh or check the run.")

            # ---------- Navigation Buttons ----------
            st.write("Navigate to:")
            nav_col1, nav_col2, nav_col3 = st.columns(3)
            if nav_col1.button("Dashboard", use_container_width=True):
                st.switch_page("pages/dashboard.py")
            if nav_col2.button("Scan Results", use_container_width=True):
                st.switch_page("pages/scan_results.py")
            if nav_col3.button("Overview", use_container_width=True):
                st.switch_page("app.py")

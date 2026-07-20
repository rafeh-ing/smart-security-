import streamlit as st
import requests
import time

st.set_page_config(
    page_title="Live Scan",
    page_icon="🛰️",
    layout="wide"
)

API = "http://127.0.0.1:8000"

st.title("🛰️ Live Security Scan")
st.caption("Run an OWASP ZAP scan directly from the Smart Security Platform")

st.divider()

project = st.text_input(
    "Project Name",
    placeholder="dvwa"
)

url = st.text_input(
    "Target URL",
    placeholder="http://localhost:8081"
)

col1, col2 = st.columns(2)

spider = col1.checkbox(
    "Spider Scan",
    value=True
)

capture = col2.checkbox(
    "Capture Request / Response",
    value=True
)

st.divider()

if st.button(
    "🚀 Start Scan",
    use_container_width=True
):

    if project == "" or url == "":
        st.error("Project name and target URL are required.")
        st.stop()

    progress = st.progress(0)

    status = st.empty()

    status.info("Starting scan...")

    progress.progress(10)

    time.sleep(0.5)

    status.info("Running OWASP ZAP Spider...")

    progress.progress(30)
    st.write("Project:", project)
    st.write("Target:", url)
    response = requests.post(
    f"{API}/scan/live",
    json={
        "project_name": project,
        "target_url": url
    },
    timeout=None
)

st.write("Project:", project)
st.write("Target URL:", url)
st.write("HTTP Status:", response.status_code)

if response.status_code != 200:
    st.error("The API returned an error.")
    st.code(response.text)
    st.stop()

progress.progress(90)

status.success("Scan completed successfully.")

progress.progress(100)

result = response.json()

st.success("Analysis Finished")

st.json(result)

st.balloons()

time.sleep(2)

st.switch_page("pages/scan_results.py")

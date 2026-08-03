import json
import platform
import sys
import shutil
import subprocess
from pathlib import Path
import streamlit as st
from utils.data_loader import RunData

st.set_page_config(
    page_title="Settings",
    layout="wide",
)

# ==========================================================
# Load Data
# ==========================================================

model = RunData.model_metadata()
analysis = RunData.analysis()
verification = RunData.verification()
meta = RunData.metadata()

# ==========================================================
# Load Payload Metadata
# ==========================================================

payload_file = Path("payload_engine/artifacts/payload_metadata.json")
payload_count = 0
payload_categories = set()
payload_generated = "-"

if payload_file.exists():
    with open(payload_file, encoding="utf-8") as f:
        payload_data = json.load(f)
    if isinstance(payload_data, dict):
        payload_count = payload_data.get("payload_count", 0)
        payload_generated = payload_data.get("generated_at", "-")
        categories = payload_data.get("categories", [])
        payload_categories = {str(c) for c in categories if c is not None}
    elif isinstance(payload_data, list):
        payload_count = len(payload_data)
        payload_categories = {
            str(p.get("category") or "Unknown")
            for p in payload_data if isinstance(p, dict)
        }

st.title("Settings")

# ==========================================================
# Application
# ==========================================================

st.subheader("Application")
c1, c2, c3 = st.columns(3)
c1.metric("Current Run", meta.get("run", "-"))
c2.metric("Alerts Loaded", len(analysis))
c3.metric("Framework", "Streamlit")
st.divider()

# ==========================================================
# Machine Learning Model
# ==========================================================

st.subheader("Machine Learning Model")
classifier = model.get("model_file", "Unknown")
feature_count = model.get("features", 0)
feature_list = model.get("feature_list", [])
threshold = "-"
probability_column = None
for candidate in ("probability", "proba_tp"):
    if candidate in analysis.columns:
        probability_column = candidate
        break
if probability_column:
    threshold = f"{analysis[probability_column].min():.2f}"

c1, c2, c3, c4 = st.columns(4)
c1.metric("Model", classifier)
c2.metric("Features", feature_count)
c3.metric("Feature List", len(feature_list))
c4.metric("Lowest Probability", threshold)
st.divider()

# ==========================================================
# Verification Engine
# ==========================================================

st.subheader("Verification Engine")

# ---- Detect tools via shutil.which ----
sqlmap_path = shutil.which("sqlmap")
xsstrike_path = shutil.which("xsstrike")

# ---- Helper to get version ----
def get_tool_version(cmd, args, fallback="unknown"):
    try:
        result = subprocess.run(
            [cmd] + args,
            capture_output=True,
            text=True,
            timeout=5,
        )
        output = result.stdout + result.stderr
        # Try to extract version from first line
        lines = output.strip().splitlines()
        if lines:
            return lines[0][:100]  # first line, truncated
        return fallback
    except Exception:
        return fallback

# Display sqlmap status
if sqlmap_path:
    c1, c2 = st.columns([3, 1])
    c1.success(f"sqlmap Available at: {sqlmap_path}")
    version = get_tool_version("sqlmap", ["--version"], "version unknown")
    c2.metric("Version", version)
else:
    st.error("sqlmap Not Found in PATH. Please install sqlmap and add it to your PATH.")

# Add a test button for sqlmap
if sqlmap_path:
    if st.button("Test sqlmap", key="test_sqlmap"):
        with st.spinner("Running sqlmap --version ..."):
            try:
                result = subprocess.run(
                    ["sqlmap", "--version"],
                    capture_output=True,
                    text=True,
                    timeout=10,
                )
                output = result.stdout + result.stderr
                st.expander("sqlmap Output", expanded=True).code(output, language="text")
            except Exception as e:
                st.error(f"Error running sqlmap: {e}")

st.divider()

# Display XSStrike status
if xsstrike_path:
    c1, c2 = st.columns([3, 1])
    c1.success(f"XSStrike Available at: {xsstrike_path}")
    version = get_tool_version("xsstrike", ["-h"], "version unknown")
    c2.metric("Version", version)
else:
    st.error("XSStrike Not Found in PATH. Please install XSStrike and add it to your PATH.")

if xsstrike_path:
    if st.button("Test XSStrike", key="test_xsstrike"):
        with st.spinner("Running xsstrike -h ..."):
            try:
                result = subprocess.run(
                    ["xsstrike", "-h"],
                    capture_output=True,
                    text=True,
                    timeout=10,
                )
                output = result.stdout + result.stderr
                st.expander("XSStrike Output", expanded=True).code(output, language="text")
            except Exception as e:
                st.error(f"Error running xsstrike: {e}")

st.divider()

# ---- Load verification data status ----
if not verification.empty and "final_verdict" in verification.columns:
    st.info(f"{len(verification)} verified alerts loaded.")
else:
    st.warning("No verification results available.")

st.divider()

# ==========================================================
# Payload Library
# ==========================================================

st.subheader("Payload Library")
c1, c2, c3 = st.columns(3)
c1.metric("Payloads", f"{payload_count:,}")
c2.metric("Categories", len(payload_categories))
c3.metric("Generated", payload_generated)
if payload_categories:
    st.caption("Categories: " + ", ".join(sorted(payload_categories)))
st.divider()

# ==========================================================
# Current Analysis
# ==========================================================

st.subheader("Current Analysis")
verified = 0
manual = 0
false_positive = 0
if not verification.empty and "final_verdict" in verification.columns:
    verified = (verification["final_verdict"] == "Verified").sum()
    manual = (verification["final_verdict"] == "Needs Manual Review").sum()
    false_positive = (verification["final_verdict"] == "False Positive").sum()

c1, c2, c3 = st.columns(3)
c1.metric("Verified", verified)
c2.metric("Manual Review", manual)
c3.metric("False Positives", false_positive)
st.divider()

# ==========================================================
# Environment
# ==========================================================

st.subheader("Environment")
c1, c2, c3 = st.columns(3)
c1.metric("Operating System", platform.system())
c2.metric("Python", sys.version.split()[0])
c3.metric("Streamlit", st.__version__)

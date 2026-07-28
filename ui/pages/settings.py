import json
import platform
import sys
from pathlib import Path

import streamlit as st

from utils.data_loader import RunData

st.set_page_config(
    page_title="Settings",
    page_icon="⚙",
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

    # ------------------------------------------------------
    # Metadata format
    # ------------------------------------------------------

    if isinstance(payload_data, dict):

        payload_count = payload_data.get(
            "payload_count",
            0,
        )

        payload_generated = payload_data.get(
            "generated_at",
            "-",
        )

        categories = payload_data.get(
            "categories",
            [],
        )

        payload_categories = {
            str(category)
            for category in categories
            if category is not None
        }

    # ------------------------------------------------------
    # Payload list format
    # ------------------------------------------------------

    elif isinstance(payload_data, list):

        payload_count = len(payload_data)

        payload_categories = {

            str(
                payload.get("category") or "Unknown"
            )

            for payload in payload_data

            if isinstance(payload, dict)

        }

# ==========================================================
# Page
# ==========================================================

st.title("⚙ Settings")
# ==========================================================
# Application
# ==========================================================

st.subheader("Application")

c1, c2, c3 = st.columns(3)

c1.metric(
    "Current Run",
    meta.get("run", "-"),
)

c2.metric(
    "Alerts Loaded",
    len(analysis),
)

c3.metric(
    "Framework",
    "Streamlit",
)

st.divider()

# ==========================================================
# Machine Learning Model
# ==========================================================

st.subheader("Machine Learning Model")

classifier = model.get(
    "model_file",
    "Unknown",
)

feature_count = model.get(
    "features",
    0,
)

feature_list = model.get(
    "feature_list",
    [],
)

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

sqlmap_exists = Path("tools/sqlmap").exists()

xsstrike_exists = (
    Path("tools/XSStrike").exists()
    or Path("tools/xsstrike").exists()
)

c1, c2 = st.columns(2)

if sqlmap_exists:
    c1.success("sqlmap Available")
else:
    c1.error("sqlmap Not Found")

if xsstrike_exists:
    c2.success("XSStrike Available")
else:
    c2.error("XSStrike Not Found")

if (
    not verification.empty
    and "final_verdict" in verification.columns
):

    st.info(
        f"{len(verification)} verified alerts loaded."
    )

else:

    st.warning(
        "No verification results available."
    )

st.divider()

# ==========================================================
# Payload Library
# ==========================================================

st.subheader("Payload Library")

c1, c2, c3 = st.columns(3)

c1.metric(
    "Payloads",
    f"{payload_count:,}",
)

c2.metric(
    "Categories",
    len(payload_categories),
)

c3.metric(
    "Generated",
    payload_generated,
)

if payload_categories:

    st.caption(
        "Categories: "
        + ", ".join(
            sorted(payload_categories)
        )
    )

st.divider()
# ==========================================================
# Current Analysis
# ==========================================================

st.subheader("Current Analysis")

verified = 0
manual = 0
false_positive = 0

if (
    not verification.empty
    and "final_verdict" in verification.columns
):

    verified = (
        verification["final_verdict"] == "Verified"
    ).sum()

    manual = (
        verification["final_verdict"]
        == "Needs Manual Review"
    ).sum()

    false_positive = (
        verification["final_verdict"]
        == "False Positive"
    ).sum()

c1, c2, c3 = st.columns(3)

c1.metric(
    "Verified",
    verified,
)

c2.metric(
    "Manual Review",
    manual,
)

c3.metric(
    "False Positives",
    false_positive,
)

st.divider()

# ==========================================================
# Environment
# ==========================================================

st.subheader("Environment")

c1, c2, c3 = st.columns(3)

c1.metric(
    "Operating System",
    platform.system(),
)

c2.metric(
    "Python",
    sys.version.split()[0],
)

c3.metric(
    "Streamlit",
    st.__version__,
)

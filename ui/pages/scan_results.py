import streamlit as st

from components.header import render as header
from components.alert_table import render as alert_table

from utils.data_loader import RunData

st.set_page_config(
    page_title="Alert Investigation",
    layout="wide",
)

header(
    "ALERT INVESTIGATION",
    "Inspect alerts, machine learning decisions and verification results",
)

# --------------------------------------------------------
# Load Data
# --------------------------------------------------------

if not RunData.exists():

    st.error("No analysis available.")

    st.stop()

analysis = RunData.analysis()
verification = RunData.verification()

df = verification if not verification.empty else analysis

if df.empty:

    st.warning("No alerts found.")

    st.stop()

# --------------------------------------------------------
# Filters
# --------------------------------------------------------

st.subheader("Filters")

c1, c2, c3, c4 = st.columns(4)

risk = c1.multiselect(
    "Risk",
    sorted(df["risk"].dropna().unique())
    if "risk" in df.columns else [],
)

category = c2.multiselect(
    "Category",
    sorted(df["category"].dropna().unique())
    if "category" in df.columns else [],
)

verdict = c3.multiselect(
    "Verdict",
    sorted(df["final_verdict"].dropna().unique())
    if "final_verdict" in df.columns else [],
)

prediction = c4.multiselect(
    "Prediction",
    sorted(df["prediction"].dropna().unique())
    if "prediction" in df.columns else [],
)

filtered = df.copy()

if risk:
    filtered = filtered[
        filtered["risk"].isin(risk)
    ]

if category:
    filtered = filtered[
        filtered["category"].isin(category)
    ]

if verdict and "final_verdict" in filtered.columns:
    filtered = filtered[
        filtered["final_verdict"].isin(verdict)
    ]

if prediction and "prediction" in filtered.columns:
    filtered = filtered[
        filtered["prediction"].isin(prediction)
    ]

st.divider()

# --------------------------------------------------------
# Alert Table
# --------------------------------------------------------

st.subheader(f"Matching Alerts ({len(filtered)})")

visible_columns = [

    c for c in [

        "alert",
        "category",
        "risk",
        "prediction",
        "probability",
        "final_verdict",

    ]

    if c in filtered.columns

]

alert_table(
    filtered[visible_columns]
)

st.divider()

# --------------------------------------------------------
# Alert Selection
# --------------------------------------------------------

selected = st.selectbox(
    "Select Alert",
    filtered.index,
    format_func=lambda i:
        filtered.loc[i].get(
            "alert",
            f"Alert {i}",
        ),
)

row = filtered.loc[selected]

# --------------------------------------------------------
# Overview
# --------------------------------------------------------

left, right = st.columns(2)

with left:

    st.subheader("Alert")

    st.write("**Alert**")
    st.write(row.get("alert", "-"))

    st.write("**Category**")
    st.write(row.get("category", "-"))

    st.write("**Risk**")
    st.write(row.get("risk", "-"))

    st.write("**URL**")
    st.code(row.get("url", "-"))

    st.write("**Method**")
    st.write(row.get("method", "-"))

    st.write("**Parameter**")
    st.write(row.get("param", "-"))

with right:

    st.subheader("Machine Learning")

    st.metric(
        "Prediction",
        "Real Vulnerability"
        if row.get("prediction", 0) == 1
        else "False Positive",
    )

    if "probability" in row:

        st.metric(
            "Confidence",
            f"{float(row['probability']):.2%}",
        )

    if "needs_verification" in row:

        st.metric(
            "Verification",
            "Required"
            if row["needs_verification"]
            else "Not Required",
        )

    if "final_verdict" in row:

        st.metric(
            "Final Verdict",
            row["final_verdict"],
        )

st.divider()

# --------------------------------------------------------
# Evidence
# --------------------------------------------------------

st.subheader("Evidence")

st.code(
    str(
        row.get(
            "evidence",
            "No evidence available.",
        )
    ),
    language="text",
)

# --------------------------------------------------------
# Payloads
# --------------------------------------------------------

st.subheader("Recommended Payloads")

payloads = row.get("payloads", [])

if isinstance(payloads, list) and payloads:

    for payload in payloads:

        with st.container(border=True):

            st.code(payload)

else:

    st.info(
        "No payload recommendations available."
    )

st.divider()

# --------------------------------------------------------
# Raw Alert
# --------------------------------------------------------

with st.expander(
    "Technical Details"
):

    st.json(
        row.to_dict()
    )

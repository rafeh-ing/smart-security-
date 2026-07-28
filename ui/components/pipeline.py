import streamlit as st


def render():

    st.subheader("Analysis Pipeline")

    st.code(
        """
Target
    │
    ▼
OWASP ZAP Scan
    │
    ▼
Machine Learning Classification
    │
    ▼
Verification
    │
    ▼
Payload Recommendation
    │
    ▼
Report Generation
""",
        language="text",
    )

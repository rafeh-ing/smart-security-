import streamlit as st

from components.data_loader import load_platform_dataset


def get_value(row, column, default="Not Available"):
    """Safely retrieve a column value."""
    return row[column] if column in row.index else default


def alert_details():

    df = load_platform_dataset()

    st.title("🔎 Alert Investigation")

    alert = st.selectbox(
        "Select Alert",
        df.index,
        format_func=lambda i: f"{df.loc[i,'alert']} ({df.loc[i,'risk']})"
    )

    row = df.loc[alert]

    st.divider()

    col1, col2 = st.columns(2)

    # ==========================================================
    # Basic Information
    # ==========================================================

    with col1:

        st.subheader("Basic Information")

        st.write("**Alert:**", get_value(row, "alert"))
        st.write("**Risk:**", get_value(row, "risk"))
        st.write("**Category:**", get_value(row, "category", "Unknown"))
        st.write("**URL:**", get_value(row, "url"))
        st.write("**Method:**", get_value(row, "method"))
        st.write("**Parameter:**", get_value(row, "param"))
        st.write("**CWE:**", get_value(row, "cweid"))

    # ==========================================================
    # Machine Learning Decision
    # ==========================================================

    with col2:

        st.subheader("Machine Learning Decision")

        prediction = get_value(row, "prediction", 0)

        st.metric(
            "Prediction",
            "Real Vulnerability"
            if prediction == 1
            else "Scanner Noise"
        )

        probability = get_value(row, "proba_tp", 0)

        try:
            probability = f"{float(probability):.3f}"
        except Exception:
            probability = str(probability)

        st.metric("Probability", probability)

        st.metric(
            "Needs Verification",
            "Yes"
            if get_value(row, "needs_verification", False)
            else "No"
        )

        verdict = get_value(
            row,
            "final_verdict",
            "Real Vulnerability"
            if prediction == 1
            else "Scanner Noise"
        )

        st.metric("Final Verdict", verdict)

    # ==========================================================
    # Evidence
    # ==========================================================

    st.divider()

    st.subheader("Evidence")

    st.code(str(get_value(row, "evidence", "")))

    # ==========================================================
    # Payload Recommendations
    # ==========================================================

    st.divider()

    st.subheader("Recommended Payloads")

    payloads = get_value(row, "recommended_payloads", [])

    if payloads:

        if isinstance(payloads, list):

            for payload in payloads:
                st.code(payload)

        else:

            st.write(payloads)

    else:

        st.info("No payload recommendations available.")

    # ==========================================================
    # Verification
    # ==========================================================

    st.divider()

    st.subheader("Verification Result")

    verification = get_value(row, "verification_result", None)

    if verification:

        st.success(verification)

    else:

        st.info("Verification has not been executed yet.")

    # ==========================================================
    # Technical Features
    # ==========================================================

    with st.expander("Technical Features Used by the ML Model"):

        technical_cols = [
            "risk_score",
            "confidence_score",
            "evidence_length",
            "has_evidence",
            "payload_reflected",
            "has_xss_marker",
            "param_location",
            "has_cwe",
            "alerts_on_endpoint",
            "distinct_params_on_endpoint",
            "proba_tp",
            "needs_verification",
            "prediction"
        ]

        features = {
            col: row[col]
            for col in technical_cols
            if col in row.index
        }

        st.json(features)

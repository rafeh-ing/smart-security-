import ast
import streamlit as st

from components.data_loader import load_platform_dataset


def payload_engine():

    st.title("💣 Payload Recommendation Engine")
    st.caption("Context-aware payload recommendation module (F3.1 - F3.3)")

    df = load_platform_dataset()

    # -------------------------------------------------
    # Alert Selection
    # -------------------------------------------------

    selected = st.selectbox(

        "Select Alert",

        df.index,

        format_func=lambda i: f"{df.loc[i,'alert']}"

    )

    row = df.loc[selected]

    st.divider()

    # -------------------------------------------------
    # Alert Overview
    # -------------------------------------------------

    c1, c2 = st.columns(2)

    with c1:

        st.subheader("Alert Information")

        st.write("**Alert**", row.get("alert","-"))
        st.write("**Category**", row.get("category","Unknown"))
        st.write("**Risk**", row.get("risk","-"))
        st.write("**Method**", row.get("method","-"))
        st.write("**Parameter**", row.get("param","-"))
        st.write("**Parameter Location**", row.get("param_location","-"))

    with c2:

        st.subheader("Machine Learning")

        prediction = (
            "Real Vulnerability"
            if row.get("prediction",0)==1
            else "Scanner Noise"
        )

        st.metric("Prediction",prediction)

        st.metric(
            "Confidence",
            f"{row.get('proba_tp',0):.3f}"
        )

        st.metric(
            "Needs Verification",
            "Yes"
            if row.get("needs_verification",False)
            else "No"
        )

    st.divider()

    # -------------------------------------------------
    # Payloads
    # -------------------------------------------------

    st.subheader("Recommended Payloads")

    payloads = row.get("recommended_payloads",[])

    if isinstance(payloads,str):

        try:
            payloads = ast.literal_eval(payloads)

        except Exception:

            payloads=[]

    if len(payloads)==0:

        st.warning("No payload recommendation available for this alert.")

    else:

        for i,p in enumerate(payloads,start=1):

            with st.container(border=True):

                st.markdown(f"### Payload {i}")

                st.code(p)

    st.divider()

    # -------------------------------------------------
    # Recommendation Summary
    # -------------------------------------------------

    st.subheader("Recommendation Summary")

    a,b,c = st.columns(3)

    with a:

        if row.get("category","Unknown")!="Unknown":
            st.success("✔ Category Supported")
        else:
            st.error("Unknown Category")

    with b:

        if row.get("param_location",""):
            st.success("✔ Context Match")
        else:
            st.warning("Unknown Context")

    with c:

        if len(payloads):
            st.success("✔ Verification Ready")
        else:
            st.error("No Payloads")

    st.divider()

    # -------------------------------------------------
    # Pipeline
    # -------------------------------------------------

    st.subheader("Verification Workflow")

    st.code(
'''
Alert
   │
   ▼
Payload Recommendation
   │
   ▼
verify_payload_bridge.py
   │
   ▼
verify_sql.py / verify_xss.py
   │
   ▼
Replay HTTP Request
   │
   ▼
Verification Result
'''
    )

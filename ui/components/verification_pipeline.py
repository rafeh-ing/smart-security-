import streamlit as st

def render(verdict, logs=None):
    """
    Render the verification pipeline for a single alert.
    verdict: string (Confirmed, Rejected, Manual Review Required, Not Verified, etc.)
    logs: dict with tool names as keys and output strings (optional)
    """
    st.subheader("Verification Pipeline")
    
    # Define stages
    stages = [
        {"name": "Verify SQL", "tool": "sqlmap"},
        {"name": "Verify XSS", "tool": "xsstrike"},
        {"name": "Security Checks", "tool": "combined"},
        {"name": "Verification Result", "tool": "final"},
    ]
    
    # Determine statuses
    if not verdict or verdict == "Not Verified":
        statuses = ["pending"] * len(stages)
        result_text = "Not verified"
    else:
        statuses = ["pending"] * len(stages)
        if logs:
            if "sqlmap" in logs:
                statuses[0] = "done"
            if "xsstrike" in logs:
                statuses[1] = "done"
            if any(t in logs for t in ["sqlmap", "xsstrike"]):
                statuses[2] = "done"
        # If verdict is not pending, mark final as done
        if verdict not in ["Not Verified", "Unknown"]:
            statuses[3] = "done"
        result_text = verdict
    
    # Render each stage
    for i, stage in enumerate(stages):
        col1, col2 = st.columns([0.2, 2])
        if statuses[i] == "done":
            col1.write("[DONE]")
            col2.markdown(f"**{stage['name']}**")
        elif statuses[i] == "running":
            col1.write("[RUN]")
            col2.markdown(f"**{stage['name']}** (running...)")
        else:
            col1.write("[PENDING]")
            col2.markdown(f"**{stage['name']}** (pending)")
        # Show logs if present for this tool
        if logs and stage["tool"] in logs:
            with st.expander(f"Output from {stage['tool']}"):
                st.code(logs[stage["tool"]], language="text")
        if i < len(stages) - 1:
            st.markdown("   │")
            st.markdown("   ▼")
    
    st.divider()
    # Final verdict
    if verdict:
        if verdict.lower() == "confirmed":
            st.success("Verification Result: Verified Vulnerability")
        elif verdict.lower() == "rejected":
            st.info("Verification Result: Scanner Noise (Rejected)")
        elif verdict.lower() == "manual review required":
            st.warning("Verification Result: Manual Review Required")
        elif verdict.lower() == "not verified":
            st.info("No verification performed.")
        else:
            st.info(f"Verification Result: {verdict}")
    else:
        st.info("No verification performed.")

import streamlit as st
from utils.data_loader import RunData

def render():
    with st.sidebar:
        st.title("SMART SECURITY PLATFORM")
        st.caption("AI-Assisted Vulnerability Analysis")
        st.divider()

        st.page_link("app.py", label="Overview")
        st.page_link("pages/live_scan.py", label="Live Scan")
        st.page_link("pages/dashboard.py", label="Analysis Dashboard")
        st.page_link("pages/scan_results.py", label="Scan Results")
        st.page_link("pages/payload_engine.py", label="Payload Intelligence")
        st.page_link("pages/reports.py", label="Reports")
        st.page_link("pages/settings.py", label="Settings")

        st.divider()

        # ---------- Global Search (fixed label) ----------
        st.subheader("Search")
        search_query = st.text_input(
            "Search",  # non‑empty label
            placeholder="Search alerts, payloads...",
            label_visibility="collapsed"
        )
        if search_query:
            if RunData.exists():
                analysis = RunData.analysis()
                if not analysis.empty and "alert" in analysis.columns:
                    mask = (
                        analysis["alert"].str.contains(search_query, case=False, na=False) |
                        analysis["category"].str.contains(search_query, case=False, na=False)
                    )
                    results = analysis[mask]
                    if not results.empty:
                        st.caption(f"Found {len(results)} alerts")
                        for idx, row in results.iterrows():
                            if st.button(row["alert"], key=f"search_{idx}"):
                                st.session_state['search_alert'] = row["alert"]
                                st.switch_page("pages/scan_results.py")
                    else:
                        st.caption("No matching alerts")
            else:
                st.info("No analysis data loaded")

        st.divider()

        if RunData.exists():
            meta = RunData.metadata()
            st.caption("Latest Run")
            st.code(meta.get("run", "-"))
        else:
            st.info("No analysis has been executed yet.")

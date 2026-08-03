import streamlit as st

def render():
    st.markdown(
        """
        <script>
        document.addEventListener('keydown', function(e) {
            // Ctrl+Shift+S -> start scan (button with text "START SCAN")
            if (e.ctrlKey && e.shiftKey && (e.key === 'S' || e.key === 's')) {
                e.preventDefault();
                var scanBtn = document.querySelector('button:contains("START SCAN")');
                if (scanBtn) scanBtn.click();
            }
            // Ctrl+Shift+F -> focus search input in sidebar
            if (e.ctrlKey && e.shiftKey && (e.key === 'F' || e.key === 'f')) {
                e.preventDefault();
                var searchInput = document.querySelector('input[placeholder="Search alerts, payloads..."]');
                if (searchInput) searchInput.focus();
            }
        });
        </script>
        """,
        unsafe_allow_html=True,
    )

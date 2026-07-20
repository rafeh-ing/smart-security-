import streamlit as st
import pandas as pd
from pathlib import Path
from utils.data_loader import load_payloads

st.set_page_config(page_title="Payload Knowledge Base", page_icon="📚", layout="wide")

def load_css():
    with open(Path(__file__).resolve().parent.parent / "styles" / "theme.css") as f:
        st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)
load_css()

payloads = load_payloads()  # list of dicts

st.title("📚 Payload Knowledge Base")

# ========================================
# Statistics
# ========================================
total = len(payloads)
categories = set(p["category"] for p in payloads)
methods = set(p["method"] for p in payloads)

col1, col2, col3 = st.columns(3)
col1.metric("Total Payloads", total)
col2.metric("Categories Covered", len(categories))
col3.metric("Methods", len(methods))

st.divider()

# ========================================
# Filter
# ========================================
cat_filter = st.selectbox("Filter by Category", ["All"] + sorted(categories))
method_filter = st.selectbox("Filter by Method", ["All"] + sorted(methods))
search = st.text_input("Search Payload")

filtered = payloads
if cat_filter != "All":
    filtered = [p for p in filtered if p["category"] == cat_filter]
if method_filter != "All":
    filtered = [p for p in filtered if p["method"] == method_filter]
if search:
    filtered = [p for p in filtered if search.lower() in p["payload"].lower() or search.lower() in p["description"].lower()]

st.success(f"Showing {len(filtered)} payloads")

# ========================================
# Card Display
# ========================================
for p in filtered:
    with st.expander(f"{p['category']} – {p['payload'][:50]}..."):
        col1, col2 = st.columns([3,1])
        col1.write(f"**Description:** {p['description']}")
        col1.write(f"**Method:** {p['method']}")
        col1.write(f"**Location:** {p.get('location', 'N/A')}")
        col1.write(f"**Complexity:** {p.get('complexity', 'N/A')}")
        if col2.button("📋 Copy", key=f"copy_{p['id']}"):
            st.markdown(f"""
            <script>
            navigator.clipboard.writeText("{p['payload']}");
            alert("Copied!");
            </script>
            """, unsafe_allow_html=True)
        st.code(p["payload"])

# ========================================
# Distribution Charts
# ========================================
st.divider()
st.subheader("Payload Distribution")
col1, col2 = st.columns(2)
with col1:
    cat_counts = pd.DataFrame([{"Category": p["category"]} for p in payloads]).value_counts().reset_index()
    cat_counts.columns = ["Category", "Count"]
    st.bar_chart(cat_counts.set_index("Category"))
with col2:
    method_counts = pd.DataFrame([{"Method": p["method"]} for p in payloads]).value_counts().reset_index()
    method_counts.columns = ["Method", "Count"]
    st.bar_chart(method_counts.set_index("Method"))

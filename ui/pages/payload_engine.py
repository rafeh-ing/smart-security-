import streamlit as st
import sys
from pathlib import Path

# -----------------------------------------------------------------
# Add project root to sys.path so we can import payload_engine
# -----------------------------------------------------------------
ROOT = Path(__file__).resolve().parents[2]   # -> smart-security-dataset/
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from payload_engine.services.payload_service import PayloadService

from components.header import render as header
from components.metric_card import render as metric
from components.pipeline import render as pipeline
from components.payload_card import render as payload_card
from utils.data_loader import RunData

st.set_page_config(
    page_title="Payload Intelligence",
    layout="wide",
)

header(
    "PAYLOAD INTELLIGENCE",
    "AI-Assisted Semantic Payload Recommendation",
)

# ---------------------------------------------------------
# Load available alerts
# ---------------------------------------------------------
alert_options = []
alert_dict = {}

if RunData.exists():
    analysis = RunData.analysis()
    if not analysis.empty and "alert" in analysis.columns:
        for idx, row in analysis.iterrows():
            label = f"{row['alert']} ({row.get('risk', 'N/A')})"
            alert_options.append(label)
            alert_dict[label] = row['alert']  # store alert name

    # Also load from verification if available
    verification = RunData.verification()
    if not verification.empty and "alert" in verification.columns:
        for idx, row in verification.iterrows():
            label = f"{row['alert']} ({row.get('risk', 'N/A')})"
            if label not in alert_options:
                alert_options.append(label)
                alert_dict[label] = row['alert']

# ---------------------------------------------------------
# Selection Mode
# ---------------------------------------------------------
mode = st.radio(
    "Select payload source",
    ["Select from Dataset", "Type Alert Name", "Select from Latest Scan"],
    horizontal=True,
)

query = ""
if mode == "Select from Dataset":
    if alert_options:
        selected_label = st.selectbox("Choose an alert", alert_options)
        query = alert_dict.get(selected_label, "")
    else:
        st.warning("No alerts available in dataset.")
        query = ""

elif mode == "Type Alert Name":
    query = st.text_input("Enter alert name or keyword", placeholder="e.g., SQL Injection")

elif mode == "Select from Latest Scan":
    if alert_options:
        selected_label = st.selectbox("Choose an alert from latest scan", alert_options)
        query = alert_dict.get(selected_label, "")
    else:
        st.warning("No alerts from latest scan.")
        query = ""

top_k = st.slider("Top-k", 1, 10, 5)
search = st.button("Recommend Payloads", width="stretch")

st.divider()

# ---------------------------------------------------------
# System Info (left)
# ---------------------------------------------------------
left, right = st.columns([1, 1])
with left:
    st.subheader("AI Retrieval Engine")
    metric("Embedding Model", "SentenceTransformer")
    metric("Vector Database", "FAISS")
    metric("Retrieval", "Semantic Similarity")
    metric("Recommendation", "Top-k Ranking")

with right:
    st.subheader("Retrieval Pipeline")
    pipeline()

st.divider()

# ---------------------------------------------------------
# Search and Results
# ---------------------------------------------------------
if search:
    if not query.strip():
        st.warning("Please enter a query or select an alert.")
        st.stop()

    with st.spinner("Searching payload knowledge base..."):
        results = PayloadService.recommend(query, top_k)

    st.subheader(f"Results ({len(results)})")
    if not results:
        st.info("No payloads found.")
    else:
        for item in results:
            payload_card(
                payload=item.get("payload", ""),
                similarity=item.get("score"),
                category=item.get("category"),
                source=item.get("source"),
            )

    st.divider()
    st.subheader("System Information")
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.metric("Embedding Model", "all-MiniLM-L6-v2")
    with c2:
        st.metric("Vector Index", "FAISS")
    with c3:
        st.metric("Top-k", top_k)
    with c4:
        st.metric("Returned", len(results))

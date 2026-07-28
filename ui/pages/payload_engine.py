import streamlit as st

from components.header import render as header
from components.metric_card import render as metric
from components.pipeline import render as pipeline
from components.payload_card import render as payload_card

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from payload_engine.services.payload_service import PayloadService

st.set_page_config(

    page_title="Payload Intelligence",

    layout="wide",

)


header(

    "PAYLOAD INTELLIGENCE",

    "AI-Assisted Semantic Payload Recommendation",

)

# ---------------------------------------------------------
# Search
# ---------------------------------------------------------

st.subheader("Search")

query = st.text_input(

    "Security Query",

    placeholder="SQL Injection on id parameter",

)

top_k = st.slider(

    "Top-k",

    1,

    10,

    5,

)

search = st.button(

    "Recommend Payloads",

    width="stretch",

)

st.divider()

# ---------------------------------------------------------
# System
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
# Search
# ---------------------------------------------------------

if search:

    if not query.strip():

        st.warning("Please enter a query.")

        st.stop()

    with st.spinner("Searching payload knowledge base..."):

        results = PayloadService.recommend(

            query,

            top_k,

        )

    st.subheader(

        f"Results ({len(results)})"

    )

    if not results:

        st.info(

            "No payloads found."

        )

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
        st.metric(
            "Embedding Model",
            "all-MiniLM-L6-v2",
        )

    with c2:
        st.metric(
            "Vector Index",
            "FAISS",
        )

    with c3:
        st.metric(
            "Top-k",
            top_k,
        )

    with c4:
        st.metric(
            "Returned",
            len(results),
        )

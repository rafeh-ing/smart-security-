import streamlit as st


def render(payload, similarity=None, category=None, source=None):

    with st.container(border=True):

        st.code(payload, language="text")

        c1, c2, c3 = st.columns(3)

        c1.metric(
            "Similarity",
            "-" if similarity is None else f"{similarity:.3f}",
        )

        c2.metric(
            "Category",
            category or "-",
        )

        c3.metric(
            "Source",
            source or "-",
        )

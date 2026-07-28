import streamlit as st


def render(title: str, value, help_text: str | None = None):

    with st.container(border=True):

        st.caption(title)

        st.markdown(
            f"<h2 style='margin:0'>{value}</h2>",
            unsafe_allow_html=True,
        )

        if help_text:
            st.caption(help_text)

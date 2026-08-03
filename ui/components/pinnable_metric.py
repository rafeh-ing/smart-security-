import streamlit as st

def render(key: str, title: str, value, pinned: bool, on_pin):
    with st.container(border=True):
        cols = st.columns([2, 1, 0.5])
        cols[0].caption(title)
        cols[1].markdown(f"<h2 style='margin:0'>{value}</h2>", unsafe_allow_html=True)
        if cols[2].button("Pin" if not pinned else "Unpin", key=f"pin_{key}"):
            on_pin(key)

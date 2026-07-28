import streamlit as st


def render(
    title,
    description,
    page,
):
    st.markdown(f"### {title}")

    st.write(description)

    if st.button(
        "Open",
        key=page,
        width="stretch",
    ):
        st.switch_page(page)

    st.divider()

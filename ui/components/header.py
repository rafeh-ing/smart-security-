import streamlit as st


def render(title: str, subtitle: str = ""):

    st.markdown(
        f"""
<div class="ssp-header">

<div class="ssp-title">
{title}
</div>

<div class="ssp-subtitle">
{subtitle}
</div>

</div>
""",
        unsafe_allow_html=True,
    )

    st.divider()

import streamlit as st


def render(df):

    wanted = [

        "alert",
        "risk",
        "url",
        "parameter",
    ]

    cols = [c for c in wanted if c in df.columns]

    st.dataframe(

        df[cols],

        width="stretch",

        height=500,
    )

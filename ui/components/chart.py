import plotly.express as px

import streamlit as st

import pandas as pd


def pie(title, labels, values):

    df = pd.DataFrame({

        "Label": labels,

        "Value": values,

    })

    fig = px.pie(

        df,

        names="Label",

        values="Value",

        title=title,

    )

    st.plotly_chart(

        fig,

        width="stretch",

    )


def bar(title, labels, values):

    df = pd.DataFrame({

        "Label": labels,

        "Value": values,

    })

    fig = px.bar(

        df,

        x="Label",

        y="Value",

        title=title,

    )

    st.plotly_chart(

        fig,

        width="stretch",

    )

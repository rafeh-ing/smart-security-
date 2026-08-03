import streamlit as st

def render(term: str, explanation: str):
    st.markdown(
        f"""
        <style>
        .tooltip {{
            position: relative;
            display: inline-block;
            border-bottom: 1px dotted #888;
            cursor: help;
            color: #00cc66;
            font-weight: bold;
        }}
        .tooltip .tooltiptext {{
            visibility: hidden;
            width: 300px;
            background-color: #1a1a1a;
            color: #c0c0c0;
            text-align: left;
            border: 1px solid #333;
            padding: 8px;
            border-radius: 4px;
            position: absolute;
            z-index: 1;
            bottom: 125%;
            left: 50%;
            margin-left: -150px;
            font-family: 'Courier New', Courier, monospace;
            font-size: 12px;
        }}
        .tooltip:hover .tooltiptext {{
            visibility: visible;
        }}
        </style>
        <span class="tooltip">
            {term}
            <span class="tooltiptext">{explanation}</span>
        </span>
        """,
        unsafe_allow_html=True,
    )

import streamlit as st

def render(title: str, subtitle: str = ""):
    # Inject the vintage/classic theme CSS
    st.markdown(
        """
        <style>
        /* Global vintage theme */
        body {
            background-color: #0c0c0c;
            color: #c0c0c0;
            font-family: 'Courier New', Courier, monospace;
        }
        .stApp {
            background-color: #0c0c0c;
        }
        h1, h2, h3, h4, h5, h6 {
            color: #00cc66;
            font-family: 'Courier New', Courier, monospace;
            text-transform: uppercase;
            letter-spacing: 1px;
        }
        .stSidebar {
            background-color: #1a1a1a;
            border-right: 2px solid #333;
        }
        .stButton > button {
            background-color: #1a1a1a;
            color: #00cc66;
            border: 1px solid #00cc66;
            border-radius: 0;
            font-family: 'Courier New', Courier, monospace;
            text-transform: uppercase;
            transition: 0.3s;
        }
        .stButton > button:hover {
            background-color: #00cc66;
            color: #0c0c0c;
        }
        .stDataFrame, .stTable {
            border: 1px solid #333;
            font-family: 'Courier New', Courier, monospace;
        }
        .stMetric {
            background-color: #1a1a1a;
            border: 1px solid #333;
            padding: 10px;
        }
        .stMetric label {
            color: #888;
            font-family: 'Courier New', Courier, monospace;
            text-transform: uppercase;
        }
        .stMetric .stMetricValue {
            color: #00cc66;
            font-weight: bold;
        }
        .stCodeBlock {
            background-color: #1a1a1a;
            border: 1px solid #333;
        }
        .stAlert {
            background-color: #1a1a1a;
            border-left: 4px solid #ffaa00;
        }
        .stExpander {
            border: 1px solid #333;
        }
        .stExpander > summary {
            color: #00cc66;
            font-family: 'Courier New', Courier, monospace;
            text-transform: uppercase;
        }
        .stDivider {
            border-top: 2px solid #333;
        }
        .stSelectbox, .stTextInput, .stMultiselect {
            background-color: #1a1a1a;
            border: 1px solid #333;
            color: #c0c0c0;
            font-family: 'Courier New', Courier, monospace;
        }
        .stSlider > div {
            background-color: #1a1a1a;
        }
        .stTabs [data-baseweb="tab-list"] {
            background-color: #1a1a1a;
            border-bottom: 2px solid #333;
        }
        .stTabs [data-baseweb="tab"] {
            color: #888;
            font-family: 'Courier New', Courier, monospace;
            text-transform: uppercase;
        }
        .stTabs [aria-selected="true"] {
            color: #00cc66;
            border-bottom: 2px solid #00cc66;
        }
        /* Header styling */
        .ssp-header {
            padding: 10px 0 5px 0;
            border-bottom: 2px solid #333;
            margin-bottom: 15px;
        }
        .ssp-title {
            font-size: 28px;
            font-weight: bold;
            color: #00cc66;
            font-family: 'Courier New', Courier, monospace;
            letter-spacing: 3px;
            text-transform: uppercase;
        }
        .ssp-subtitle {
            font-size: 14px;
            color: #888;
            font-family: 'Courier New', Courier, monospace;
            margin-top: 2px;
        }
        /* Metric cards */
        .metric-card {
            background-color: #1a1a1a;
            border: 1px solid #333;
            padding: 10px;
            margin: 5px 0;
        }
        .metric-card .title {
            color: #888;
            font-size: 12px;
            text-transform: uppercase;
            letter-spacing: 1px;
        }
        .metric-card .value {
            color: #00cc66;
            font-size: 24px;
            font-weight: bold;
            font-family: 'Courier New', Courier, monospace;
        }
        /* Table styling */
        .dataframe {
            background-color: #1a1a1a !important;
            color: #c0c0c0 !important;
            border: 1px solid #333 !important;
        }
        .dataframe th {
            background-color: #0c0c0c !important;
            color: #00cc66 !important;
            border-bottom: 2px solid #333 !important;
            text-transform: uppercase;
        }
        .dataframe td {
            border-bottom: 1px solid #333 !important;
        }
        /* Code blocks */
        .stCodeBlock {
            background-color: #0c0c0c !important;
            border: 1px solid #333 !important;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(
        f"""
        <div class="ssp-header">
            <div class="ssp-title">{title}</div>
            <div class="ssp-subtitle">{subtitle}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.divider()

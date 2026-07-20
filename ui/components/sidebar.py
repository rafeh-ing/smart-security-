from streamlit_option_menu import option_menu
import streamlit as st

def sidebar():

    with st.sidebar:

        selected = option_menu(

            menu_title="🛡 Smart Security Platform",

            options=[
                "Dashboard",
                "Scan Results",
                "Alert Details",
                "Explainability",
                "Payload Engine",
                "Verification",
                "Reports",
                "Settings"
            ],

            icons=[
                "speedometer2",
                "table",
                "search",
                "cpu",
                "bug",
                "shield-check",
                "file-earmark-bar-graph",
                "gear"
            ],

            default_index=0,
        )

    return selected

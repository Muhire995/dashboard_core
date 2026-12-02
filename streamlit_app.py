"""Inkomoko People Analytics: entry point.

Run locally:   streamlit run streamlit_app.py
Streamlit Community Cloud: set the main file to streamlit_app.py.
"""
from pathlib import Path

import streamlit as st

from core.theme import inject_theme

st.set_page_config(
    page_title="Inkomoko People Analytics",
    page_icon=str(Path(__file__).parent / "assets" / "inkomoko_logo.png"),
    layout="wide",
    initial_sidebar_state="expanded",
)
inject_theme()

pages = [
    st.Page("views/home.py", title="Home", default=True),
    st.Page("views/review.py", title="Professional Review 2026", url_path="professional-review"),
    st.Page("views/leave.py", title="Annual Leave Balances", url_path="annual-leave"),
]
st.navigation(pages, position="hidden").run()

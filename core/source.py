"""Where each dashboard gets its data.

Order: a file uploaded in this session (kept in session_state so it survives moving between
dashboards) -> a local file (only exists when running on your own PC, e.g. Downloads).
Data files are never part of the repository.
"""
from html import escape
from pathlib import Path
from typing import Callable, Optional, Tuple

import streamlit as st

HOME_PAGE = "views/home.py"
REVIEW_PAGE = "views/review.py"
LEAVE_PAGE = "views/leave.py"


def stored(key: str) -> Optional[Tuple[str, bytes]]:
    return st.session_state.get(f"data_{key}")


def resolve(key: str, local: Callable[[], Optional[Path]]) -> Optional[Tuple[str, bytes]]:
    """Current data for a dashboard without drawing any widget (used by the home page)."""
    if stored(key):
        return stored(key)
    path = local()
    if path is not None and path.exists():
        return path.name, path.read_bytes()
    return None


def data_source(key: str, label: str, types: list, local: Callable[[], Optional[Path]]):
    """Sidebar uploader. Returns (file name, bytes) or None."""
    up = st.file_uploader(label, type=types, key=f"upload_{key}")
    if up is not None:
        st.session_state[f"data_{key}"] = (up.name, up.getvalue())
    current = resolve(key, local)
    if current:
        origin = "Uploaded file" if stored(key) else "Local file"
        st.markdown(f'<div class="sb-file">{origin}: {escape(current[0])}</div>', unsafe_allow_html=True)
        if stored(key) and st.button("Remove uploaded file", key=f"clear_{key}"):
            del st.session_state[f"data_{key}"]
            st.rerun()
    return current


def back_to_home(other_label: str, other_page: str):
    """Sidebar links: back to the dashboard list, or jump straight to the other dashboard."""
    if st.button("← All dashboards", key="nav_home"):
        st.switch_page(HOME_PAGE)
    if st.button(f"Go to {other_label}", key="nav_other"):
        st.switch_page(other_page)

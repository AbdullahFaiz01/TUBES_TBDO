"""Paket komponen UI modular (Theme, Styles, Navbar, Sidebar, Footer, dan Widgets)."""

from __future__ import annotations

from typing import Literal

import streamlit as st

from components.footer import render_footer
from components.navbar import APP_MODES, render_navbar, set_active_mode
from components.sidebar import render_sidebar
from components.styles import load_styles
from components.theme import detect_system_theme, get_effective_theme, toggle_light_dark
from components.widgets import (
    render_data_table,
    render_five_tuple_strip,
    render_page_header,
    render_section_heading,
    render_state_path,
    render_status_callout,
)


def load_layout_header() -> tuple[str, Literal["light", "dark"]]:
    """Memuat tema (auto-detect sistem + toggle Navbar), CSS, Sidebar, dan Navbar minimalis."""
    if "app_mode" not in st.session_state or st.session_state["app_mode"] not in APP_MODES:
        st.session_state["app_mode"] = APP_MODES[0]
    if "tbo_nav_nonce" not in st.session_state:
        st.session_state["tbo_nav_nonce"] = 0

    active_mode: str = st.session_state["app_mode"]
    effective_theme = get_effective_theme()
    nav_nonce: int = st.session_state["tbo_nav_nonce"]

    load_styles(effective_theme=effective_theme, nav_nonce=nav_nonce)
    render_sidebar(active_mode)
    render_navbar(active_mode, effective_theme)
    return active_mode, effective_theme


__all__ = [
    "APP_MODES",
    "detect_system_theme",
    "get_effective_theme",
    "toggle_light_dark",
    "load_styles",
    "load_layout_header",
    "render_navbar",
    "render_sidebar",
    "render_footer",
    "set_active_mode",
    "render_page_header",
    "render_section_heading",
    "render_five_tuple_strip",
    "render_data_table",
    "render_status_callout",
    "render_state_path",
]

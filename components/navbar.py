"""Komponen Top Navbar minimalis (Opsi 1 Dashboard): 1 Hamburger + Breadcrumb + Toggle Tema."""

from __future__ import annotations

import html
from typing import Literal

import streamlit as st

from components.theme import toggle_light_dark

APP_MODES: tuple[str, ...] = (
    "Simulasi DFA",
    "Simulasi NFA",
    "Konversi NFA ke DFA",
)


def set_active_mode(mode: str) -> None:
    """Callback perpindahan mode aktif yang juga memicu auto-scroll kembali ke atas."""
    if st.session_state.get("app_mode") != mode:
        st.session_state["app_mode"] = mode
        st.session_state["tbo_nav_nonce"] = st.session_state.get("tbo_nav_nonce", 0) + 1


def render_navbar(active_mode: str, effective_theme: Literal["light", "dark"]) -> None:
    """Merender top navbar full-width minimalis tanpa duplikasi logo atau menu Sidebar."""
    safe_mode = html.escape(active_mode)

    with st.container(
        key="tbo_navbar",
        horizontal=True,
        horizontal_alignment="distribute",
        vertical_alignment="center",
        wrap=False,
        gap="small",
    ):
        # Kiri: 1 tombol Hamburger untuk buka/tutup Sidebar + breadcrumb lokasi halaman aktif
        with st.container(key="tbo_nav_left", width="content"):
            st.html(
                f"""
                <div class="tbo-nav-left">
                    <button
                        id="tbo-hamburger-btn"
                        type="button"
                        class="tbo-hamburger-btn"
                        aria-label="Buka atau tutup sidebar"
                        title="Buka atau tutup sidebar"
                    >
                        <span class="tbo-ham-bar"></span>
                        <span class="tbo-ham-bar"></span>
                        <span class="tbo-ham-bar"></span>
                    </button>
                    <nav class="tbo-breadcrumb" aria-label="Lokasi halaman">
                        <span class="tbo-crumb-root">Simulator TBO</span>
                        <span class="tbo-crumb-sep" aria-hidden="true">/</span>
                        <span class="tbo-crumb-current">{safe_mode}</span>
                    </nav>
                </div>
                """,
                width="content",
            )

        # Kanan: Satu tombol Toggle Dark / Light Mode
        with st.container(key="tbo_nav_actions", width="content"):
            is_dark = effective_theme == "dark"
            st.button(
                "Light" if is_dark else "Dark",
                icon=":material/light_mode:" if is_dark else ":material/dark_mode:",
                key="navbar_theme_toggle",
                type="secondary",
                help=(
                    "Beralih ke Mode Terang"
                    if is_dark
                    else "Beralih ke Mode Gelap"
                ),
                on_click=toggle_light_dark,
            )

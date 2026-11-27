"""Pengelola tema otomatis sesuai sistem (OS/Browser) dan toggle Dark/Light di Navbar."""

from __future__ import annotations

from typing import Literal

import streamlit as st

EffectiveTheme = Literal["light", "dark"]

THEME_OVERRIDE_KEY = "tbo_theme_override"


def detect_system_theme() -> EffectiveTheme:
    """Membaca tema aktif dari konteks browser Streamlit (otomatis mengikuti sistem OS)."""
    try:
        detected = st.context.theme.get("type")
        if detected in ("dark", "light"):
            return detected
    except Exception:
        pass
    return "light"


def get_effective_theme() -> EffectiveTheme:
    """Mengembalikan tema yang sedang aktif ('light' atau 'dark').

    Secara default mengikuti deteksi sistem/browser dari Streamlit; jika tombol toggle
    diklik, nilai override dipakai dan disinkronkan dengan konteks tema Streamlit.
    """
    sys_theme = detect_system_theme()
    override = st.session_state.get(THEME_OVERRIDE_KEY)
    if override in ("light", "dark"):
        # Jika tema native Streamlit sudah ikut berubah menyamai override, bersihkan override
        if override == sys_theme:
            st.session_state.pop(THEME_OVERRIDE_KEY, None)
            return sys_theme
        return override
    return sys_theme


def toggle_light_dark() -> None:
    """Callback tombol Navbar untuk beralih langsung antara mode Dark dan Light."""
    current = get_effective_theme()
    st.session_state[THEME_OVERRIDE_KEY] = "light" if current == "dark" else "dark"

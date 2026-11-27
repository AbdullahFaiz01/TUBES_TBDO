"""Komponen Sidebar Dashboard: identitas brand, navigasi 3 mode, teori ringkas, dan notasi."""

from __future__ import annotations

import streamlit as st

from components.navbar import APP_MODES, set_active_mode

_MODE_DESCRIPTIONS: dict[str, tuple[str, str]] = {
    "Simulasi DFA": (
        "Deterministic Finite Automata",
        "Setiap pasangan (q, c) wajib memiliki tepat satu state tujuan: δ : Q × Σ → Q.",
    ),
    "Simulasi NFA": (
        "Nondeterministic Finite Automata",
        "Satu pasangan (q, c) dapat menuju nol, satu, atau beberapa state: δ : Q × Σ → P(Q).",
    ),
    "Konversi NFA ke DFA": (
        "Algoritma Subset Construction (BFS)",
        "Membentuk DFA ekuivalen dari himpunan reachable subset state beserta Dead State ∅.",
    ),
}

_MODE_ICONS: dict[str, str] = {
    "Simulasi DFA": ":material/arrow_forward:",
    "Simulasi NFA": ":material/alt_route:",
    "Konversi NFA ke DFA": ":material/sync_alt:",
}


def render_sidebar(active_mode: str) -> None:
    """Merender sidebar utama sebagai pusat brand dan navigasi mode (Opsi 1 Dashboard)."""
    with st.sidebar:
        # Tombol tutup di dalam sidebar hanya tampil di mobile (<= 768px) saat drawer menutupi layar
        st.html(
            """
            <div class="tbo-sidebar-head">
                <div class="tbo-brand">
                    <span class="tbo-brand-mark" aria-hidden="true">δ</span>
                    <div>
                        <div class="tbo-brand-title">Automata Lab</div>
                        <div class="tbo-brand-sub">Teori Bahasa &amp; Otomata</div>
                    </div>
                </div>
                <button
                    id="tbo-sidebar-mobile-close"
                    type="button"
                    class="tbo-sidebar-mobile-close"
                    aria-label="Tutup menu sidebar"
                    title="Tutup menu"
                >✕</button>
            </div>
            """
        )

        st.html('<div class="tbo-sidebar-section-label">Pilih Mode Simulator</div>')
        for mode in APP_MODES:
            is_current = mode == active_mode
            st.button(
                mode,
                icon=_MODE_ICONS[mode],
                key=f"sidebar_mode_{mode}",
                type="primary" if is_current else "secondary",
                width="stretch",
                on_click=set_active_mode,
                args=(mode,),
            )

        ctx_title, ctx_desc = _MODE_DESCRIPTIONS[active_mode]
        st.html(
            f"""
            <div class="tbo-sidebar-context">
                <strong>{ctx_title}</strong>
                <span>{ctx_desc}</span>
            </div>
            """
        )

        st.html(
            """
            <div class="tbo-sidebar-section-label">Konvensi Notasi</div>
            <div class="tbo-notation-list">
                <div class="tbo-notation-row">
                    <span class="tbo-notation-sym">→</span><span>State awal (q₀)</span>
                </div>
                <div class="tbo-notation-row">
                    <span class="tbo-notation-sym">*</span><span>Final state (q ∈ F)</span>
                </div>
                <div class="tbo-notation-row">
                    <span class="tbo-notation-sym">∅</span><span>Himpunan kosong / Dead State</span>
                </div>
                <div class="tbo-notation-row">
                    <span class="tbo-notation-sym">ε</span><span>String kosong ("")</span>
                </div>
            </div>
            <div class="tbo-sidebar-credit">
                Developed by <strong>AFR</strong> · Mata Kuliah TBO
            </div>
            """
        )

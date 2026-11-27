"""Komponen Footer full-width bergaya web standar dengan kredit AFR dan tombol scroll ke atas."""

from __future__ import annotations

import html

import streamlit as st


def render_footer(active_mode: str) -> None:
    """Merender footer penuh di bagian bawah halaman lengkap dengan kredit AFR."""
    safe_mode = html.escape(active_mode)
    st.html(
        f"""
        <div class="tbo-footer-full" role="contentinfo">
            <div class="tbo-footer-inner">
                <div class="tbo-footer-top">
                    <div class="tbo-footer-brand-col">
                        <div class="tbo-brand">
                            <span class="tbo-brand-mark" aria-hidden="true">δ</span>
                            <div>
                                <div class="tbo-brand-title">Automata Lab</div>
                                <div class="tbo-brand-sub">Teori Bahasa dan Otomata (TBO)</div>
                            </div>
                        </div>
                        <p class="tbo-footer-desc">
                            Simulator interaktif untuk Deterministic Finite Automata (DFA),
                            Nondeterministic Finite Automata (NFA) standar, dan konversi NFA ke DFA
                            dengan algoritma Subset Construction.
                        </p>
                    </div>
                    <div class="tbo-footer-meta-col">
                        <span class="tbo-footer-mode-pill">Mode: {safe_mode}</span>
                        <button
                            id="tbo-back-to-top-btn"
                            type="button"
                            class="tbo-footer-top-btn"
                            aria-label="Kembali ke bagian atas halaman"
                        >
                            <span class="tbo-top-arrow" aria-hidden="true">↑</span>
                            <span>Kembali ke Atas</span>
                        </button>
                    </div>
                </div>
                <div class="tbo-footer-bottom">
                    <span>© 2026 Automata Lab · Tugas Besar Teori Bahasa dan Otomata</span>
                    <span class="tbo-footer-credit">Developed by <strong>AFR</strong></span>
                </div>
            </div>
        </div>
        """
    )

"""Komponen UI ulang-pakai (header, strip 5-tuple, tabel bertema, jalur state, banner hasil)."""

from __future__ import annotations

import html

import pandas as pd
import streamlit as st

from core.models import format_symbol_set, sorted_states

_OK_CELL_VALUES = frozenset({"Ya", "Cocok", "Diterima"})
_ERR_CELL_VALUES = frozenset({"Ditolak", "Tidak Cocok", "∅ (jalur buntu)"})
_MUTED_CELL_VALUES = frozenset({"Tidak", "∅"})


def render_page_header(title: str, subtitle: str) -> None:
    """Merender judul halaman dan subjudul."""
    safe_title = html.escape(title)
    safe_sub = html.escape(subtitle)
    st.html(
        f"""
        <div class="tbo-page-header">
            <h1 class="tbo-page-title">{safe_title}</h1>
            <p class="tbo-page-subtitle">{safe_sub}</p>
        </div>
        """
    )


def render_section_heading(step_number: int, title: str, description: str | None = None) -> None:
    """Merender kepala tahapan kerja berurutan (1. Definisi -> 2. Visualisasi -> 3. Uji String)."""
    safe_title = html.escape(title)
    desc_html = (
        f'<p class="tbo-section-desc">{html.escape(description)}</p>'
        if description
        else ""
    )
    st.html(
        f"""
        <div class="tbo-section-head">
            <span class="tbo-step-num">{step_number}</span>
            <div>
                <h2 class="tbo-section-title">{safe_title}</h2>
                {desc_html}
            </div>
        </div>
        """
    )


def render_five_tuple_strip(
    machine_type: str,
    states: set[str],
    alphabet: set[str],
    start_state: str,
    final_states: set[str],
    state_order: list[str] | None = None,
) -> None:
    """Menampilkan ringkasan formal 5-tuple M = (Q, Sigma, delta, q0, F) dalam grid responsif."""
    ordered_q = state_order if state_order is not None else sorted_states(states)
    q_text = "{" + ", ".join(ordered_q) + "}" if ordered_q else "∅"
    sigma_text = format_symbol_set(alphabet)
    f_ordered = [s for s in ordered_q if s in final_states]
    f_text = "{" + ", ".join(f_ordered) + "}" if f_ordered else "∅"

    st.html(
        f"""
        <div class="tbo-tuple-box">
            <div class="tbo-tuple-caption">Definisi Formal 5-Tuple ({html.escape(machine_type)}) · M = (Q, Σ, δ, q₀, F)</div>
            <div class="tbo-tuple-grid">
                <div class="tbo-tuple-item">
                    <div class="tbo-tuple-key">Himpunan State (Q)</div>
                    <div class="tbo-tuple-val">{html.escape(q_text)}</div>
                </div>
                <div class="tbo-tuple-item">
                    <div class="tbo-tuple-key">Alfabet Input (Σ)</div>
                    <div class="tbo-tuple-val">{html.escape(sigma_text)}</div>
                </div>
                <div class="tbo-tuple-item">
                    <div class="tbo-tuple-key">State Awal (q₀)</div>
                    <div class="tbo-tuple-val">{html.escape(start_state)}</div>
                </div>
                <div class="tbo-tuple-item">
                    <div class="tbo-tuple-key">Final State (F)</div>
                    <div class="tbo-tuple-val">{html.escape(f_text)}</div>
                </div>
            </div>
        </div>
        """
    )


def render_data_table(
    df: pd.DataFrame,
    status_columns: set[str] | None = None,
) -> None:
    """Merender DataFrame pandas sebagai tabel HTML semantik yang 100% sinkron Light & Dark."""
    status_cols = status_columns or set()
    headers_html = "".join(
        f"<th>{html.escape(str(col))}</th>" for col in df.columns
    )

    body_rows: list[str] = []
    for _, row in df.iterrows():
        cells: list[str] = []
        for col in df.columns:
            raw_val = "" if pd.isna(row[col]) else str(row[col])
            safe_val = html.escape(raw_val)
            if col in status_cols:
                if raw_val in _OK_CELL_VALUES:
                    cell_html = f'<span class="tbo-pill tbo-pill-ok">{safe_val}</span>'
                elif raw_val in _ERR_CELL_VALUES or (col == "Status Ekuivalen" and raw_val == "Tidak"):
                    cell_html = f'<span class="tbo-pill tbo-pill-err">{safe_val}</span>'
                elif raw_val in _MUTED_CELL_VALUES:
                    cell_html = f'<span class="tbo-pill tbo-pill-muted">{safe_val}</span>'
                else:
                    cell_html = safe_val
                cells.append(f"<td>{cell_html}</td>")
            else:
                cells.append(f'<td class="tbo-td-mono">{safe_val}</td>')
        body_rows.append(f"<tr>{''.join(cells)}</tr>")

    st.html(
        f"""
        <div class="tbo-table-wrap">
            <table class="tbo-table">
                <thead><tr>{headers_html}</tr></thead>
                <tbody>{''.join(body_rows)}</tbody>
            </table>
        </div>
        """
    )


def render_status_callout(
    accepted: bool,
    reason: str,
    extra_note: str | None = None,
) -> None:
    """Merender banner keputusan ACCEPTED / REJECTED dengan kontras WCAG AA di Light & Dark."""
    variant = "is-accepted" if accepted else "is-rejected"
    title = "DITERIMA (ACCEPTED)" if accepted else "DITOLAK (REJECTED)"
    extra_html = (
        f'<div class="tbo-status-extra">{html.escape(extra_note)}</div>'
        if extra_note
        else ""
    )
    st.html(
        f"""
        <div class="tbo-status-banner {variant}" role="status">
            <div class="tbo-status-title">{title}</div>
            <div class="tbo-status-body">{html.escape(reason)}</div>
            {extra_html}
        </div>
        """
    )


def render_state_path(
    path: list[str],
    final_states: set[str],
    accepted: bool,
    invalid_symbol: str | None = None,
    label: str = "Ringkasan Lintasan State",
) -> None:
    """Menampilkan lintasan perpindahan state sebagai rantai visual yang mudah dibaca."""
    parts: list[str] = []
    last_idx = len(path) - 1
    for idx, state in enumerate(path):
        css_cls = "tbo-state-node"
        if idx == last_idx:
            if accepted and state in final_states:
                css_cls += " is-final"
            elif not accepted:
                css_cls += " is-stop-reject"
        parts.append(f'<span class="{css_cls}">{html.escape(state)}</span>')
        if idx < last_idx:
            parts.append('<span class="tbo-path-arrow">→</span>')

    if invalid_symbol is not None:
        safe_sym = html.escape(invalid_symbol)
        parts.append('<span class="tbo-path-arrow">×</span>')
        parts.append(
            f'<span class="tbo-state-node is-stop-reject">simbol \'{safe_sym}\' ∉ Σ</span>'
        )

    st.html(
        f"""
        <div class="tbo-path-wrap">
            <div class="tbo-path-label">{html.escape(label)}</div>
            <div class="tbo-path-chain">{"".join(parts)}</div>
        </div>
        """
    )

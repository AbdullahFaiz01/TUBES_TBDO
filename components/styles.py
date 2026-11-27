"""Stylesheet global (Light & Dark), animasi hover halus, Hamburger real (data-collapsed), dan auto-scroll."""

from __future__ import annotations

from typing import Literal

import streamlit as st

_LIGHT_TOKENS = """
    --bg-canvas: #F7F6F2;
    --bg-surface: #FFFFFF;
    --bg-subtle: #EEF1F5;
    --bg-input: #FFFFFF;
    --bg-table-hover: #F5F7FA;
    --ink-primary: #111827;
    --ink-secondary: #475569;
    --border-subtle: #DDE2E7;
    --border-strong: #CBD5E1;
    --accent: #0F4C5C;
    --accent-hover: #0B3945;
    --accent-on: #FFFFFF;
    --accent-soft: #E6F1F4;
    --accent-soft-ink: #0F4C5C;
    --ok-bg: #DCFCE7;
    --ok-border: #86EFAC;
    --ok-ink: #14532D;
    --err-bg: #FEE2E2;
    --err-border: #FCA5A5;
    --err-ink: #7F1D1D;
    --warn-bg: #FEF3C7;
    --warn-border: #FCD34D;
    --warn-ink: #78350F;
    --shadow-nav: 0 1px 6px rgba(17, 24, 39, 0.06);
    --shadow-hover: 0 6px 16px rgba(15, 76, 92, 0.10);
    --color-scheme: light;
"""

_DARK_TOKENS = """
    --bg-canvas: #0D1117;
    --bg-surface: #161B22;
    --bg-subtle: #21262D;
    --bg-input: #0D1117;
    --bg-table-hover: #1C232D;
    --ink-primary: #E6EDF3;
    --ink-secondary: #9BA7B4;
    --border-subtle: #2B323B;
    --border-strong: #3D4652;
    --accent: #2DD4BF;
    --accent-hover: #5EEAD4;
    --accent-on: #042F2E;
    --accent-soft: #112A2E;
    --accent-soft-ink: #5EEAD4;
    --ok-bg: #0F291E;
    --ok-border: #1F6F4A;
    --ok-ink: #86EFAC;
    --err-bg: #2D1418;
    --err-border: #882A33;
    --err-ink: #FCA5A5;
    --warn-bg: #2D220E;
    --warn-border: #8A6116;
    --warn-ink: #FDE68A;
    --shadow-nav: 0 1px 10px rgba(0, 0, 0, 0.35);
    --shadow-hover: 0 6px 18px rgba(0, 0, 0, 0.32);
    --color-scheme: dark;
"""

_BASE_CSS_TEMPLATE = """
<style>
@import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500;600&family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap');

:root {{
    {active_tokens}
    --radius-sm: 7px;
    --radius-md: 11px;
    --ease-out: cubic-bezier(0.16, 1, 0.3, 1);
    --dur-fast: 160ms;
    --dur-smooth: 220ms;
}}

/* ==================== BASE & BROWSER SURFACES ==================== */
html {{
    scroll-behavior: smooth;
    color-scheme: var(--color-scheme);
}}

html, body, .stApp, [data-testid="stAppViewContainer"] {{
    font-family: 'Plus Jakarta Sans', system-ui, -apple-system, sans-serif !important;
    background-color: var(--bg-canvas) !important;
    color: var(--ink-primary) !important;
    overflow-x: clip;
}}

/* Elemen main data-testid="stMain" adalah scroll container utama Streamlit (height: 100dvh; overflow: auto) */
[data-testid="stMain"] {{
    font-family: 'Plus Jakarta Sans', system-ui, -apple-system, sans-serif !important;
    background-color: var(--bg-canvas) !important;
    color: var(--ink-primary) !important;
    overflow-y: auto !important;
    overflow-x: hidden !important;
}}

::selection {{
    background-color: var(--accent);
    color: var(--accent-on);
}}

::-webkit-scrollbar {{
    width: 8px;
    height: 8px;
}}
::-webkit-scrollbar-track {{
    background: var(--bg-canvas);
}}
::-webkit-scrollbar-thumb {{
    background: var(--border-strong);
    border-radius: 4px;
}}
::-webkit-scrollbar-thumb:hover {{
    background: var(--ink-secondary);
}}

/* Sembunyikan chrome bawaan Streamlit */
header[data-testid="stHeader"] {{
    height: 0 !important;
    min-height: 0 !important;
    padding: 0 !important;
    margin: 0 !important;
    background: transparent !important;
    border: none !important;
    overflow: visible !important;
    pointer-events: none !important;
}}

[data-testid="stAppDeployButton"],
[data-testid="stStatusWidget"],
[data-testid="stDecoration"],
footer:not(.tbo-footer-full) {{
    display: none !important;
}}

/* Pindahkan tombol sidebar native & MainMenu ke luar viewport (tetap clickable oleh JS) */
[data-testid="stExpandSidebarButton"],
[data-testid="stSidebarCollapseButton"],
[data-testid="stMainMenu"],
[data-testid="stMainMenuPopover"] {{
    position: fixed !important;
    top: -9999px !important;
    left: -9999px !important;
    opacity: 0 !important;
    pointer-events: auto !important;
}}

[data-testid="stSidebarHeader"] {{
    height: 0 !important;
    min-height: 0 !important;
    padding: 0 !important;
    margin: 0 !important;
    overflow: visible !important;
}}

/* Full-bleed root agar Navbar & Footer menempel penuh, dan overflow visible agar sticky bekerja */
[data-testid="stMainBlockContainer"],
.block-container {{
    max-width: 100% !important;
    padding: 0 !important;
    margin: 0 !important;
    overflow: visible !important;
}}

[data-testid="stMainBlockContainer"] > [data-testid="stVerticalBlock"] {{
    gap: 0 !important;
    overflow: visible !important;
}}

/* Blok style/script tersembunyi di awal halaman tidak mengambil tinggi layar */
[data-testid="stMainBlockContainer"] > [data-testid="stVerticalBlock"] > div:has(#top-nav),
[data-testid="stMainBlockContainer"] > [data-testid="stVerticalBlock"] > div:has(#tbo-style-anchor) {{
    height: 0 !important;
    min-height: 0 !important;
    margin: 0 !important;
    padding: 0 !important;
    overflow: hidden !important;
}}

/* ==================== TOP NAVBAR STICKY MINIMALIS (OPSI 1 DASHBOARD) ==================== */
/* Tempelkan position: sticky pada direct child stVerticalBlock agar sticky sepanjang halaman */
[data-testid="stMainBlockContainer"] > [data-testid="stVerticalBlock"] > div:has(.st-key-tbo_navbar),
[data-testid="stLayoutWrapper"]:has(> .st-key-tbo_navbar) {{
    position: sticky !important;
    top: 0 !important;
    z-index: 950 !important;
    width: 100% !important;
}}

.st-key-tbo_navbar {{
    width: 100% !important;
    background-color: var(--bg-surface) !important;
    border-bottom: 1px solid var(--border-subtle) !important;
    border-radius: 0 !important;
    padding: 0.55rem clamp(0.9rem, 3vw, 2rem) !important;
    box-shadow: var(--shadow-nav);
}}

.st-key-tbo_navbar [data-testid="stHtml"],
.st-key-tbo_navbar .stButton {{
    margin: 0 !important;
}}

.tbo-nav-left {{
    display: inline-flex;
    align-items: center;
    gap: 0.85rem;
    min-height: 44px;
}}

/* 1 Tombol Hamburger halus dengan animasi bar saat hover & status sidebar */
.tbo-hamburger-btn {{
    appearance: none;
    display: inline-flex;
    flex-direction: column;
    align-items: flex-start;
    justify-content: center;
    gap: 5px;
    width: 44px;
    height: 44px;
    padding: 0 12px;
    border-radius: var(--radius-sm);
    border: 1px solid var(--border-strong);
    background-color: var(--bg-canvas);
    cursor: pointer;
    flex-shrink: 0;
    transition:
        background-color var(--dur-smooth) var(--ease-out),
        border-color var(--dur-smooth) var(--ease-out),
        transform var(--dur-smooth) var(--ease-out),
        box-shadow var(--dur-smooth) var(--ease-out);
}}

.tbo-hamburger-btn:hover {{
    border-color: var(--accent);
    background-color: var(--accent-soft);
    transform: translateY(-1px);
    box-shadow: var(--shadow-hover);
}}

.tbo-hamburger-btn:active {{
    transform: translateY(0) scale(0.96);
}}

.tbo-ham-bar {{
    display: block;
    width: 18px;
    height: 2px;
    border-radius: 2px;
    background-color: var(--ink-primary);
    transform-origin: left center;
    transition:
        transform var(--dur-smooth) var(--ease-out),
        width var(--dur-smooth) var(--ease-out),
        background-color var(--dur-smooth) var(--ease-out);
}}

/* Staggered bar halus saat sidebar tertutup untuk menandakan aksi "buka" */
.stApp:has(section[data-testid="stSidebar"][data-collapsed="true"]) .tbo-ham-bar:nth-child(2) {{
    width: 14px;
}}
.stApp:has(section[data-testid="stSidebar"][data-collapsed="true"]) .tbo-ham-bar:nth-child(3) {{
    width: 11px;
}}

.tbo-hamburger-btn:hover .tbo-ham-bar {{
    background-color: var(--accent-soft-ink);
}}
.tbo-hamburger-btn:hover .tbo-ham-bar:nth-child(1) {{
    transform: translateX(1px);
}}
.tbo-hamburger-btn:hover .tbo-ham-bar:nth-child(2) {{
    width: 13px;
    transform: translateX(3px);
}}
.tbo-hamburger-btn:hover .tbo-ham-bar:nth-child(3) {{
    width: 18px;
    transform: translateX(1px);
}}

/* Breadcrumb lokasi halaman di Navbar */
.tbo-breadcrumb {{
    display: inline-flex;
    align-items: center;
    gap: 0.48rem;
    font-size: 0.9rem;
    white-space: nowrap;
}}

.tbo-crumb-root {{
    color: var(--ink-secondary);
    font-weight: 500;
}}

.tbo-crumb-sep {{
    color: var(--border-strong);
    font-weight: 400;
}}

.tbo-crumb-current {{
    color: var(--ink-primary);
    font-weight: 700;
    letter-spacing: -0.01em;
}}

/* Animasi hover khusus ikon matahari/bulan pada tombol Toggle Tema di Navbar */
.st-key-navbar_theme_toggle .stButton > button {{
    white-space: nowrap !important;
}}
.st-key-navbar_theme_toggle .stButton > button span[data-testid="stIconMaterial"] {{
    display: inline-block !important;
    transition: transform 280ms var(--ease-out) !important;
}}
.st-key-navbar_theme_toggle .stButton > button:hover span[data-testid="stIconMaterial"] {{
    transform: rotate(22deg) scale(1.14) !important;
}}

/* ==================== MAIN CONTENT WRAPPER ==================== */
.st-key-tbo_main_content {{
    width: 100%;
    max-width: 1180px;
    margin: 0 auto !important;
    padding: clamp(1.35rem, 2.5vw, 2.15rem) clamp(1rem, 3vw, 2rem) 2.75rem clamp(1rem, 3vw, 2rem) !important;
    min-height: calc(100vh - 200px);
}}

/* ==================== SIDEBAR DASHBOARD ==================== */
section[data-testid="stSidebar"] {{
    background-color: var(--bg-surface) !important;
    border-right: 1px solid var(--border-subtle) !important;
    color: var(--ink-primary) !important;
}}

section[data-testid="stSidebar"] [data-testid="stSidebarContent"] {{
    padding-top: 0.95rem !important;
}}

.tbo-sidebar-head {{
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 0.6rem;
    padding-bottom: 0.95rem;
    margin-bottom: 0.9rem;
    border-bottom: 1px solid var(--border-subtle);
}}

.tbo-brand {{
    display: inline-flex;
    align-items: center;
    gap: 0.68rem;
    text-decoration: none;
    cursor: default;
}}

.tbo-brand-mark {{
    display: inline-flex;
    align-items: center;
    justify-content: center;
    width: 36px;
    height: 36px;
    border-radius: 9px;
    background-color: var(--accent);
    color: var(--accent-on);
    font-family: 'IBM Plex Mono', monospace;
    font-size: 1.2rem;
    font-weight: 700;
    line-height: 1;
    flex-shrink: 0;
    transition: transform var(--dur-smooth) var(--ease-out), box-shadow var(--dur-smooth) var(--ease-out);
}}

.tbo-brand:hover .tbo-brand-mark {{
    transform: scale(1.07) rotate(-5deg);
    box-shadow: var(--shadow-hover);
}}

.tbo-brand-title {{
    font-size: 1rem;
    font-weight: 700;
    letter-spacing: -0.02em;
    color: var(--ink-primary);
    line-height: 1.15;
    white-space: nowrap;
}}

.tbo-brand-sub {{
    font-size: 0.74rem;
    color: var(--ink-secondary);
    line-height: 1.2;
    white-space: nowrap;
}}

/* Tombol tutup di dalam sidebar HANYA muncul di mobile saat sidebar menutupi layar */
.tbo-sidebar-mobile-close {{
    display: none;
    appearance: none;
    align-items: center;
    justify-content: center;
    width: 40px;
    height: 40px;
    border-radius: var(--radius-sm);
    border: 1px solid var(--border-strong);
    background-color: var(--bg-canvas);
    color: var(--ink-primary);
    font-size: 1rem;
    font-weight: 600;
    cursor: pointer;
    flex-shrink: 0;
    transition:
        background-color var(--dur-smooth) var(--ease-out),
        border-color var(--dur-smooth) var(--ease-out),
        transform var(--dur-smooth) var(--ease-out);
}}

.tbo-sidebar-mobile-close:hover {{
    border-color: var(--accent);
    background-color: var(--accent-soft);
    color: var(--accent-soft-ink);
    transform: rotate(90deg);
}}

.tbo-sidebar-section-label {{
    font-size: 0.75rem;
    font-weight: 600;
    color: var(--ink-secondary);
    margin: 0.5rem 0 0.45rem 0;
}}

.tbo-sidebar-context {{
    background-color: var(--bg-canvas);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-sm);
    padding: 0.8rem 0.9rem;
    margin: 0.95rem 0;
    font-size: 0.82rem;
    line-height: 1.5;
    color: var(--ink-secondary);
    transition: border-color var(--dur-smooth) var(--ease-out), transform var(--dur-smooth) var(--ease-out);
}}

.tbo-sidebar-context:hover {{
    border-color: var(--border-strong);
}}

.tbo-sidebar-context strong {{
    color: var(--ink-primary);
    display: block;
    margin-bottom: 0.25rem;
}}

/* Daftar Konvensi Notasi dengan animasi hover lembut per baris */
.tbo-notation-list {{
    display: flex;
    flex-direction: column;
    gap: 0.35rem;
    margin-top: 0.3rem;
}}

.tbo-notation-row {{
    display: flex;
    align-items: center;
    gap: 0.7rem;
    padding: 0.28rem 0.35rem;
    border-radius: var(--radius-sm);
    font-size: 0.82rem;
    color: var(--ink-secondary);
    transition: background-color var(--dur-fast) var(--ease-out), color var(--dur-fast) var(--ease-out);
}}

.tbo-notation-row:hover {{
    background-color: var(--bg-canvas);
    color: var(--ink-primary);
}}

.tbo-notation-sym {{
    font-family: 'IBM Plex Mono', monospace;
    font-weight: 600;
    color: var(--accent-soft-ink);
    background-color: var(--accent-soft);
    border-radius: 5px;
    padding: 0.1rem 0.42rem;
    text-align: center;
    min-width: 1.8rem;
    flex-shrink: 0;
    transition: transform var(--dur-smooth) var(--ease-out), background-color var(--dur-smooth) var(--ease-out), color var(--dur-smooth) var(--ease-out);
}}

.tbo-notation-row:hover .tbo-notation-sym {{
    transform: scale(1.1);
    background-color: var(--accent);
    color: var(--accent-on);
}}

.tbo-sidebar-credit {{
    margin-top: 1.4rem;
    padding-top: 0.85rem;
    border-top: 1px solid var(--border-subtle);
    font-size: 0.78rem;
    color: var(--ink-secondary);
}}

.tbo-sidebar-credit strong {{
    color: var(--accent-soft-ink);
}}

/* Tombol navigasi mode di Sidebar dengan animasi geser halus + animasi ikon */
section[data-testid="stSidebar"] .stButton > button {{
    justify-content: flex-start !important;
    padding-left: 0.9rem !important;
    gap: 0.55rem !important;
}}

section[data-testid="stSidebar"] .stButton > button span[data-testid="stIconMaterial"] {{
    display: inline-block !important;
    transition: transform var(--dur-smooth) var(--ease-out) !important;
}}

section[data-testid="stSidebar"] .stButton > button[kind="secondary"]:hover {{
    transform: translateX(3px) !important;
}}

section[data-testid="stSidebar"] .stButton > button:hover span[data-testid="stIconMaterial"] {{
    transform: translateX(2px) scale(1.14) !important;
}}

/* ==================== TIPOGRAFI & SELURUH WIDGET STREAMLIT ==================== */
h1, .tbo-page-title {{
    font-family: 'Plus Jakarta Sans', system-ui, sans-serif !important;
    font-size: clamp(1.45rem, 2.4vw, 2rem) !important;
    font-weight: 700 !important;
    letter-spacing: -0.025em !important;
    line-height: 1.2 !important;
    color: var(--ink-primary) !important;
    margin: 0 !important;
}}

.tbo-page-subtitle {{
    font-size: clamp(0.9rem, 1.15vw, 1rem);
    color: var(--ink-secondary);
    line-height: 1.55;
    max-width: 72ch;
    margin: 0.45rem 0 0 0;
}}

.tbo-page-header {{
    padding: 0.15rem 0 1.2rem 0;
    border-bottom: 1px solid var(--border-subtle);
    margin-bottom: 1.25rem;
}}

.stMarkdown, .stMarkdown p, .stMarkdown li, label, [data-testid="stWidgetLabel"] p {{
    color: var(--ink-primary) !important;
}}

[data-testid="stCaptionContainer"], [data-testid="stCaptionContainer"] p {{
    color: var(--ink-secondary) !important;
}}

code, pre, .tbo-mono {{
    font-family: 'IBM Plex Mono', ui-monospace, SFMono-Regular, monospace !important;
    font-variant-numeric: tabular-nums;
}}

.stMarkdown code {{
    background-color: var(--bg-subtle) !important;
    color: var(--ink-primary) !important;
    border: 1px solid var(--border-subtle);
    padding: 0.12rem 0.35rem;
    border-radius: 4px;
}}

button:focus-visible,
a:focus-visible,
input:focus-visible,
textarea:focus-visible,
select:focus-visible,
[tabindex]:focus-visible {{
    outline: 2px solid var(--accent) !important;
    outline-offset: 2px !important;
}}

/* Seluruh tombol & pseudo-state dengan transisi smooth + animasi ikon */
.stButton > button,
.stDownloadButton > button {{
    min-height: 44px !important;
    border-radius: var(--radius-sm) !important;
    font-weight: 600 !important;
    font-size: 0.875rem !important;
    box-shadow: none !important;
    transition:
        background-color var(--dur-smooth) var(--ease-out),
        border-color var(--dur-smooth) var(--ease-out),
        color var(--dur-smooth) var(--ease-out),
        transform var(--dur-smooth) var(--ease-out),
        box-shadow var(--dur-smooth) var(--ease-out) !important;
}}

.stButton > button:active,
.stDownloadButton > button:active {{
    transform: translateY(0) scale(0.98) !important;
}}

.stDownloadButton > button span[data-testid="stIconMaterial"] {{
    display: inline-block !important;
    transition: transform var(--dur-smooth) var(--ease-out) !important;
}}

.stDownloadButton > button:hover span[data-testid="stIconMaterial"] {{
    transform: translateY(2px) scale(1.1) !important;
}}

.stButton > button[kind="primary"],
.stButton > button[kind="primary"]:focus,
.stButton > button[kind="primary"]:focus:not(:active),
.stButton > button[kind="primary"]:active {{
    background-color: var(--accent) !important;
    border: 1px solid var(--accent) !important;
    color: var(--accent-on) !important;
}}
.stButton > button[kind="primary"] * {{
    color: var(--accent-on) !important;
}}
.stButton > button[kind="primary"]:hover {{
    background-color: var(--accent-hover) !important;
    border-color: var(--accent-hover) !important;
    color: var(--accent-on) !important;
    box-shadow: var(--shadow-hover) !important;
}}

.stButton > button[kind="secondary"],
.stButton > button[kind="secondary"]:focus,
.stButton > button[kind="secondary"]:focus:not(:active),
.stButton > button[kind="secondary"]:active,
.stDownloadButton > button,
.stDownloadButton > button:focus,
.stDownloadButton > button:focus:not(:active),
.stDownloadButton > button:active {{
    background-color: var(--bg-surface) !important;
    border: 1px solid var(--border-strong) !important;
    color: var(--ink-primary) !important;
}}
.stButton > button[kind="secondary"] *,
.stDownloadButton > button * {{
    color: inherit !important;
}}
.stButton > button[kind="secondary"]:hover,
.stDownloadButton > button:hover {{
    border-color: var(--accent) !important;
    background-color: var(--accent-soft) !important;
    color: var(--accent-soft-ink) !important;
    transform: translateY(-1px) !important;
    box-shadow: var(--shadow-hover) !important;
}}

/* Selectbox, Multiselect, Input, Textarea (Streamlit 1.67) */
[data-testid="stSelectbox"] div[class*="equpb2c0"],
[data-testid="stMultiSelect"] div[class*="equpb2c0"],
[data-testid="stTextInputRootElement"],
[data-testid="stTextAreaRootElement"],
[data-baseweb="input"],
[data-baseweb="base-input"],
[data-baseweb="textarea"],
[data-baseweb="select"] > div {{
    background-color: var(--bg-input) !important;
    border-color: var(--border-strong) !important;
    color: var(--ink-primary) !important;
    transition: border-color var(--dur-fast) var(--ease-out), box-shadow var(--dur-fast) var(--ease-out) !important;
}}

[data-testid="stSelectbox"] div[class*="equpb2c0"]:hover,
[data-testid="stTextInputRootElement"]:hover,
[data-testid="stTextAreaRootElement"]:hover {{
    border-color: var(--accent) !important;
}}

[data-testid="stSelectbox"] input,
[data-testid="stSelectbox"] button,
[data-testid="stMultiSelect"] input,
[data-testid="stTextInputRootElement"] input,
[data-testid="stTextAreaRootElement"] textarea {{
    color: var(--ink-primary) !important;
    background-color: transparent !important;
}}

/* Kontras tinggi pada chip tag Multiselect (Himpunan State Akhir F) di Mode Terang & Gelap */
[data-testid="stMultiSelectTagsContainer"] [role="group"] > div,
[data-testid="stMultiSelectTagsContainer"] [role="group"] > span {{
    background-color: var(--accent) !important;
    color: var(--accent-on) !important;
    font-weight: 600 !important;
}}
[data-testid="stMultiSelectTagsContainer"] [role="group"] span,
[data-testid="stMultiSelectTagsContainer"] [role="group"] button,
[data-testid="stMultiSelectTagsContainer"] [role="group"] svg {{
    color: var(--accent-on) !important;
    fill: var(--accent-on) !important;
}}

[data-testid="stRadio"] label:not(:has(input:checked)) > div:first-child,
[data-testid="stCheckbox"] label:not(:has(input:checked)) > div:first-child {{
    background-color: var(--bg-input) !important;
    border-color: var(--border-strong) !important;
}}

[data-testid="stExpander"] {{
    background-color: var(--bg-surface) !important;
    border: 1px solid var(--border-subtle) !important;
    border-radius: var(--radius-md) !important;
    transition: border-color var(--dur-smooth) var(--ease-out) !important;
}}
[data-testid="stExpander"]:hover {{
    border-color: var(--border-strong) !important;
}}
[data-testid="stExpander"] summary,
[data-testid="stExpander"] summary p {{
    color: var(--ink-primary) !important;
}}

[data-testid="stMetric"] {{
    background-color: var(--bg-surface);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-md);
    padding: 0.75rem 0.9rem;
    transition: border-color var(--dur-smooth) var(--ease-out), transform var(--dur-smooth) var(--ease-out), box-shadow var(--dur-smooth) var(--ease-out);
}}
[data-testid="stMetric"]:hover {{
    border-color: var(--accent);
    transform: translateY(-2px);
    box-shadow: var(--shadow-hover);
}}
[data-testid="stMetricLabel"] p {{
    color: var(--ink-secondary) !important;
}}
[data-testid="stMetricValue"] {{
    color: var(--ink-primary) !important;
}}

button[data-baseweb="tab"] {{
    color: var(--ink-secondary) !important;
    font-weight: 600 !important;
    transition: color var(--dur-fast) var(--ease-out) !important;
}}
button[data-baseweb="tab"]:hover {{
    color: var(--ink-primary) !important;
}}
button[data-baseweb="tab"][aria-selected="true"] {{
    color: var(--accent-soft-ink) !important;
}}

[data-testid="stAlert"] {{
    border-radius: var(--radius-md) !important;
}}

/* ==================== SECTION HEADERS & WORKBENCH COMPONENTS ==================== */
.tbo-section-head {{
    display: flex;
    align-items: flex-start;
    gap: 0.75rem;
    margin: 1.65rem 0 0.9rem 0;
}}

.tbo-step-num {{
    flex-shrink: 0;
    width: 1.85rem;
    height: 1.85rem;
    border-radius: var(--radius-sm);
    background-color: var(--accent-soft);
    color: var(--accent-soft-ink);
    font-family: 'IBM Plex Mono', monospace;
    font-size: 0.85rem;
    font-weight: 600;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    margin-top: 0.1rem;
    transition: transform var(--dur-smooth) var(--ease-out), background-color var(--dur-smooth) var(--ease-out), color var(--dur-smooth) var(--ease-out);
}}

.tbo-section-head:hover .tbo-step-num {{
    transform: scale(1.08);
    background-color: var(--accent);
    color: var(--accent-on);
}}

.tbo-section-title {{
    font-size: clamp(1.05rem, 1.5vw, 1.22rem);
    font-weight: 700;
    color: var(--ink-primary);
    margin: 0;
    line-height: 1.3;
}}

.tbo-section-desc {{
    font-size: 0.875rem;
    color: var(--ink-secondary);
    margin: 0.2rem 0 0 0;
    line-height: 1.45;
}}

/* Strip 5-Tuple Formal dengan animasi kartu saat hover */
.tbo-tuple-box {{
    background-color: var(--bg-surface);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-md);
    padding: 0.95rem 1rem;
    margin: 0.75rem 0 1.1rem 0;
}}

.tbo-tuple-caption {{
    font-size: 0.8rem;
    font-weight: 600;
    color: var(--ink-secondary);
    margin-bottom: 0.65rem;
}}

.tbo-tuple-grid {{
    display: grid;
    grid-template-columns: repeat(4, minmax(0, 1fr));
    gap: 0.75rem;
}}

.tbo-tuple-item {{
    background-color: var(--bg-canvas);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-sm);
    padding: 0.65rem 0.8rem;
    min-width: 0;
    transition:
        border-color var(--dur-smooth) var(--ease-out),
        transform var(--dur-smooth) var(--ease-out),
        box-shadow var(--dur-smooth) var(--ease-out);
}}

.tbo-tuple-item:hover {{
    border-color: var(--accent);
    transform: translateY(-2px);
    box-shadow: var(--shadow-hover);
}}

.tbo-tuple-key {{
    font-size: 0.76rem;
    font-weight: 600;
    color: var(--ink-secondary);
    margin-bottom: 0.25rem;
}}

.tbo-tuple-val {{
    font-family: 'IBM Plex Mono', monospace;
    font-size: 0.9rem;
    font-weight: 500;
    color: var(--ink-primary);
    word-break: break-word;
    overflow-wrap: anywhere;
}}

/* Tabel data semantik responsif */
.tbo-table-wrap {{
    width: 100%;
    overflow-x: auto;
    background-color: var(--bg-surface);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-md);
    margin: 0.45rem 0 1rem 0;
}}

.tbo-table {{
    width: 100%;
    border-collapse: collapse;
    font-size: 0.875rem;
    text-align: left;
}}

.tbo-table thead th {{
    background-color: var(--bg-subtle);
    color: var(--ink-secondary);
    font-weight: 600;
    font-size: 0.79rem;
    padding: 0.68rem 0.9rem;
    border-bottom: 1px solid var(--border-subtle);
    white-space: nowrap;
}}

.tbo-table tbody td {{
    padding: 0.62rem 0.9rem;
    border-bottom: 1px solid var(--border-subtle);
    color: var(--ink-primary);
    vertical-align: middle;
    transition: background-color var(--dur-fast) var(--ease-out);
}}

.tbo-table tbody tr:last-child td {{
    border-bottom: none;
}}

.tbo-table tbody tr:hover td {{
    background-color: var(--bg-table-hover);
}}

.tbo-td-mono {{
    font-family: 'IBM Plex Mono', monospace;
    font-variant-numeric: tabular-nums;
}}

.tbo-pill {{
    display: inline-block;
    padding: 0.16rem 0.55rem;
    border-radius: 4px;
    font-size: 0.78rem;
    font-weight: 600;
    white-space: nowrap;
    transition: transform var(--dur-fast) var(--ease-out);
}}

.tbo-table tbody tr:hover .tbo-pill {{
    transform: scale(1.03);
}}

.tbo-pill-ok {{
    background-color: var(--ok-bg);
    color: var(--ok-ink);
    border: 1px solid var(--ok-border);
}}

.tbo-pill-err {{
    background-color: var(--err-bg);
    color: var(--err-ink);
    border: 1px solid var(--err-border);
}}

.tbo-pill-muted {{
    background-color: var(--bg-subtle);
    color: var(--ink-secondary);
    border: 1px solid var(--border-subtle);
}}

/* Lintasan State dengan animasi node hover */
.tbo-path-wrap {{
    background-color: var(--bg-surface);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-md);
    padding: 0.85rem 1rem;
    margin: 0.75rem 0 1rem 0;
}}

.tbo-path-label {{
    font-size: 0.8rem;
    font-weight: 600;
    color: var(--ink-secondary);
    margin-bottom: 0.55rem;
}}

.tbo-path-chain {{
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 0.42rem;
}}

.tbo-state-node {{
    display: inline-flex;
    align-items: center;
    font-family: 'IBM Plex Mono', monospace;
    font-size: 0.86rem;
    font-weight: 600;
    padding: 0.26rem 0.64rem;
    border-radius: var(--radius-sm);
    background-color: var(--bg-subtle);
    border: 1px solid var(--border-strong);
    color: var(--ink-primary);
    transition:
        transform var(--dur-smooth) var(--ease-out),
        border-color var(--dur-smooth) var(--ease-out),
        box-shadow var(--dur-smooth) var(--ease-out);
}}

.tbo-state-node:hover {{
    transform: translateY(-2px) scale(1.04);
    border-color: var(--accent);
    box-shadow: var(--shadow-hover);
}}

.tbo-state-node.is-final {{
    background-color: var(--ok-bg);
    border-color: var(--ok-border);
    color: var(--ok-ink);
}}

.tbo-state-node.is-stop-reject {{
    background-color: var(--err-bg);
    border-color: var(--err-border);
    color: var(--err-ink);
}}

.tbo-path-arrow {{
    color: var(--ink-secondary);
    font-family: 'IBM Plex Mono', monospace;
    font-size: 0.85rem;
    user-select: none;
}}

.tbo-status-banner {{
    border-radius: var(--radius-md);
    padding: 0.9rem 1.05rem;
    margin: 0.75rem 0 0.85rem 0;
    border: 1px solid transparent;
}}

.tbo-status-banner.is-accepted {{
    background-color: var(--ok-bg);
    border-color: var(--ok-border);
    color: var(--ok-ink);
}}

.tbo-status-banner.is-rejected {{
    background-color: var(--err-bg);
    border-color: var(--err-border);
    color: var(--err-ink);
}}

.tbo-status-title {{
    font-size: 0.95rem;
    font-weight: 700;
    margin-bottom: 0.2rem;
}}

.tbo-status-body {{
    font-size: 0.88rem;
    line-height: 1.5;
}}

.tbo-status-extra {{
    margin-top: 0.45rem;
    padding-top: 0.45rem;
    border-top: 1px solid currentColor;
    opacity: 0.9;
    font-size: 0.84rem;
    font-weight: 500;
}}

/* Kartu Diagram Graphviz dengan border hover halus */
.st-key-dfa_graph_card,
.st-key-nfa_graph_card,
.st-key-conv_nfa_card,
.st-key-conv_dfa_card {{
    background-color: var(--bg-surface);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-md);
    padding: 1rem;
    transition: border-color var(--dur-smooth) var(--ease-out), box-shadow var(--dur-smooth) var(--ease-out);
}}

.st-key-dfa_graph_card:hover,
.st-key-nfa_graph_card:hover,
.st-key-conv_nfa_card:hover,
.st-key-conv_dfa_card:hover {{
    border-color: var(--border-strong);
    box-shadow: var(--shadow-hover);
}}

[data-testid="stGraphVizChart"] {{
    width: 100%;
    overflow-x: auto;
}}

[data-testid="stGraphVizChart"] svg {{
    max-width: 100%;
    height: auto !important;
}}

/* ==================== FOOTER FULL-WIDTH ==================== */
.tbo-footer-full {{
    width: 100%;
    background-color: var(--bg-surface);
    border-top: 1px solid var(--border-subtle);
    margin-top: 2rem;
}}

.tbo-footer-inner {{
    max-width: 1180px;
    margin: 0 auto;
    padding: 1.6rem clamp(1rem, 3vw, 2rem) 1.35rem clamp(1rem, 3vw, 2rem);
}}

.tbo-footer-top {{
    display: flex;
    flex-wrap: wrap;
    align-items: flex-start;
    justify-content: space-between;
    gap: 1.25rem 2rem;
    padding-bottom: 1.25rem;
    border-bottom: 1px solid var(--border-subtle);
}}

.tbo-footer-brand-col {{
    display: flex;
    flex-direction: column;
    gap: 0.45rem;
    max-width: 440px;
}}

.tbo-footer-desc {{
    font-size: 0.84rem;
    color: var(--ink-secondary);
    line-height: 1.55;
    margin: 0;
}}

.tbo-footer-meta-col {{
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 0.75rem 1.25rem;
}}

.tbo-footer-mode-pill {{
    font-size: 0.8rem;
    font-weight: 600;
    color: var(--accent-soft-ink);
    background-color: var(--accent-soft);
    padding: 0.35rem 0.75rem;
    border-radius: var(--radius-sm);
}}

.tbo-footer-top-btn {{
    appearance: none;
    display: inline-flex;
    align-items: center;
    gap: 0.45rem;
    min-height: 44px;
    padding: 0 0.95rem;
    border-radius: var(--radius-sm);
    border: 1px solid var(--border-strong);
    background-color: var(--bg-canvas);
    color: var(--ink-primary);
    font-family: inherit;
    font-size: 0.82rem;
    font-weight: 600;
    cursor: pointer;
    transition:
        border-color var(--dur-smooth) var(--ease-out),
        background-color var(--dur-smooth) var(--ease-out),
        color var(--dur-smooth) var(--ease-out),
        transform var(--dur-smooth) var(--ease-out),
        box-shadow var(--dur-smooth) var(--ease-out);
}}

.tbo-top-arrow {{
    display: inline-block;
    transition: transform var(--dur-smooth) var(--ease-out);
}}

.tbo-footer-top-btn:hover {{
    border-color: var(--accent);
    background-color: var(--accent-soft);
    color: var(--accent-soft-ink);
    transform: translateY(-2px);
    box-shadow: var(--shadow-hover);
}}

.tbo-footer-top-btn:hover .tbo-top-arrow {{
    transform: translateY(-2px);
}}

.tbo-footer-top-btn:active {{
    transform: translateY(0) scale(0.97);
}}

.tbo-footer-bottom {{
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    justify-content: space-between;
    gap: 0.65rem 1.5rem;
    padding-top: 1rem;
    font-size: 0.82rem;
    color: var(--ink-secondary);
}}

.tbo-footer-credit strong {{
    color: var(--accent-soft-ink);
    font-weight: 700;
}}

/* ==================== RESPONSIVE BREAKPOINTS ==================== */
@media (max-width: 1024px) {{
    .tbo-tuple-grid {{
        grid-template-columns: repeat(2, minmax(0, 1fr));
    }}
}}

@media (max-width: 768px) {{
    .tbo-sidebar-mobile-close {{
        display: inline-flex;
    }}
}}

@media (max-width: 640px) {{
    .st-key-tbo_navbar {{
        padding: 0.45rem 0.75rem !important;
    }}

    .tbo-crumb-root,
    .tbo-crumb-sep {{
        display: none;
    }}

    .tbo-tuple-grid {{
        grid-template-columns: 1fr;
    }}

    .tbo-section-head {{
        margin: 1.2rem 0 0.7rem 0;
    }}

    .tbo-footer-top,
    .tbo-footer-bottom {{
        flex-direction: column;
        align-items: flex-start;
    }}

    .tbo-footer-meta-col {{
        width: 100%;
        justify-content: space-between;
    }}
}}

@media (prefers-reduced-motion: reduce) {{
    html {{
        scroll-behavior: auto;
    }}
    * {{
        transition: none !important;
        transform: none !important;
    }}
}}
</style>
"""

_UI_BRIDGE_JS_TEMPLATE = """
<script>
(function () {{
    const NAV_NONCE = {nav_nonce};

    function scrollToPageTop(smooth) {{
        const behavior = smooth ? 'smooth' : 'auto';
        const containers = [
            document.querySelector('[data-testid="stMain"]'),
            document.querySelector('[data-testid="stAppViewContainer"]'),
            document.scrollingElement,
            document.documentElement,
            document.body,
        ];
        containers.forEach(function (el) {{
            if (!el) return;
            try {{
                if (typeof el.scrollTo === 'function') {{
                    el.scrollTo({{ top: 0, behavior: behavior }});
                }} else {{
                    el.scrollTop = 0;
                }}
            }} catch (_err) {{
                el.scrollTop = 0;
            }}
        }});
        try {{
            window.scrollTo({{ top: 0, behavior: behavior }});
        }} catch (_err) {{
            window.scrollTo(0, 0);
        }}
    }}

    function isSidebarCollapsed() {{
        const sidebar = document.querySelector('section[data-testid="stSidebar"]');
        if (!sidebar) return true;
        const attr = sidebar.getAttribute('data-collapsed');
        if (attr === 'true') return true;
        if (attr === 'false') return false;
        return sidebar.getBoundingClientRect().width < 40;
    }}

    function toggleSidebar() {{
        if (!isSidebarCollapsed()) {{
            const closeBtn =
                document.querySelector('[data-testid="stSidebarCollapseButton"] button') ||
                document.querySelector('button[aria-label="Collapse sidebar"]');
            if (closeBtn) closeBtn.click();
        }} else {{
            const openBtn =
                document.querySelector('button[data-testid="stExpandSidebarButton"]') ||
                document.querySelector('[data-testid="stExpandSidebarButton"] button') ||
                document.querySelector('button[aria-label="Expand sidebar"]');
            if (openBtn) openBtn.click();
        }}
    }}

    function switchNativeStreamlitTheme(targetLabel) {{
        const selector = '[data-testid="stMainMenuItem-theme-' + targetLabel + '"]';
        const existing = document.querySelector(selector);
        if (existing) {{
            existing.click();
            return;
        }}
        const menuBtn = document.querySelector('[data-testid="stMainMenuButton"]');
        if (!menuBtn) return;
        menuBtn.click();
        setTimeout(function () {{
            const item = document.querySelector(selector);
            if (item) {{
                item.click();
            }} else if (menuBtn.getAttribute('aria-expanded') === 'true') {{
                menuBtn.click();
            }}
        }}, 25);
    }}

    if (window.__tboSidebarObserver) {{
        window.__tboSidebarObserver.disconnect();
        window.__tboSidebarObserver = null;
    }}

    window.__tboOnClick = function (ev) {{
        const target = ev.target;
        if (!target || !target.closest) return;

        if (
            target.closest('#tbo-hamburger-btn') ||
            target.closest('#tbo-sidebar-mobile-close')
        ) {{
            ev.preventDefault();
            toggleSidebar();
            return;
        }}

        if (target.closest('#tbo-back-to-top-btn')) {{
            ev.preventDefault();
            scrollToPageTop(true);
            return;
        }}

        // Saat klik tombol pindah mode di Sidebar, langsung gulir ke atas
        if (target.closest('section[data-testid="stSidebar"] .stButton button')) {{
            scrollToPageTop(false);
        }}

        const themeBtn = target.closest('.st-key-navbar_theme_toggle button');
        if (themeBtn) {{
            const labelEl = themeBtn.querySelector('p') || themeBtn;
            const txt = (labelEl.textContent || '').trim();
            if (txt === 'Light') {{
                switchNativeStreamlitTheme('Light');
            }} else if (txt === 'Dark') {{
                switchNativeStreamlitTheme('Dark');
            }}
        }}
    }};

    window.__tboOnKeyDown = function (ev) {{
        if (ev.key === 'Escape' && window.innerWidth <= 768 && !isSidebarCollapsed()) {{
            toggleSidebar();
        }}
    }};

    if (!window.__tboDocEventsBound) {{
        window.__tboDocEventsBound = true;
        document.addEventListener('click', function (ev) {{
            if (typeof window.__tboOnClick === 'function') window.__tboOnClick(ev);
        }});
        document.addEventListener('keydown', function (ev) {{
            if (typeof window.__tboOnKeyDown === 'function') window.__tboOnKeyDown(ev);
        }});
    }}

    // Setiap kali berpindah halaman (NAV_NONCE naik), pastikan halaman baru benar-benar di paling atas
    if (NAV_NONCE > 0 && window.__tboLastNavNonce !== NAV_NONCE) {{
        window.__tboLastNavNonce = NAV_NONCE;
        if (window.innerWidth <= 768 && !isSidebarCollapsed()) {{
            toggleSidebar();
        }}
        scrollToPageTop(false);
        requestAnimationFrame(function () {{
            scrollToPageTop(false);
        }});
        setTimeout(function () {{
            scrollToPageTop(false);
        }}, 120);
        setTimeout(function () {{
            scrollToPageTop(false);
        }}, 300);
    }}
}})();
</script>
"""


def load_styles(effective_theme: Literal["light", "dark"], nav_nonce: int = 0) -> None:
    """Memuat CSS tema, animasi hover halus, bridge tombol Hamburger, dan auto-scroll halaman."""
    active_tokens = _DARK_TOKENS if effective_theme == "dark" else _LIGHT_TOKENS
    css = _BASE_CSS_TEMPLATE.format(active_tokens=active_tokens)
    js = _UI_BRIDGE_JS_TEMPLATE.format(nav_nonce=nav_nonce)
    # Pisahkan CSS dan JS agar perpindahan halaman (nav_nonce) tidak me-remount <style>
    st.html(f'<div id="tbo-style-anchor" style="height:0;overflow:hidden;"></div>{css}')
    st.html(
        f'<div id="top-nav" style="height:0;overflow:hidden;"></div>{js}',
        unsafe_allow_javascript=True,
    )

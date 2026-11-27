"""Generator diagram state berbasis Graphviz DOT untuk DFA dan NFA (FR-05, Light & Dark)."""

from __future__ import annotations

import shutil
from collections import defaultdict

import graphviz

from core.converter import ConversionResult
from core.models import DFA, NFA, format_state_set, sorted_states

_GRAPH_PALETTES: dict[str, dict[str, str]] = {
    "light": {
        "node_fill": "#FFFFFF",
        "node_border": "#1E293B",
        "node_font": "#111827",
        "edge_color": "#475569",
        "edge_font": "#111827",
        "final_fill": "#F0FDF4",
        "final_border": "#166534",
        "dead_fill": "#F1F5F9",
        "dead_border": "#64748B",
        "active_fill": "#E6F1F4",
        "active_border": "#0F4C5C",
        "active_edge": "#0F4C5C",
        "ok_fill": "#DCFCE7",
        "ok_border": "#15803D",
        "err_fill": "#FEE2E2",
        "err_border": "#B91C1C",
    },
    "dark": {
        "node_fill": "#1E2631",
        "node_border": "#94A3B8",
        "node_font": "#E6EDF3",
        "edge_color": "#94A3B8",
        "edge_font": "#E6EDF3",
        "final_fill": "#0F291E",
        "final_border": "#4ADE80",
        "dead_fill": "#161B22",
        "dead_border": "#64748B",
        "active_fill": "#112A2E",
        "active_border": "#2DD4BF",
        "active_edge": "#2DD4BF",
        "ok_fill": "#0F291E",
        "ok_border": "#4ADE80",
        "err_fill": "#2D1418",
        "err_border": "#F87171",
    },
}


def _get_palette(theme: str) -> dict[str, str]:
    """Mengembalikan palet warna Graphviz sesuai tema 'light' atau 'dark'."""
    return _GRAPH_PALETTES["dark"] if theme == "dark" else _GRAPH_PALETTES["light"]


def _make_start_marker_id(states: set[str]) -> str:
    """Membuat ID unik untuk node panah awal tak terlihat agar tidak bentrok dengan nama state."""
    marker = "__start__"
    while marker in states:
        marker = f"_{marker}_"
    return marker


def _configure_base_graph(name: str, theme: str = "light") -> graphviz.Digraph:
    """Menyiapkan konfigurasi visual standar TBO dengan orientasi kiri-ke-kanan (LR)."""
    pal = _get_palette(theme)
    dot = graphviz.Digraph(name=name)
    dot.attr(
        rankdir="LR",
        bgcolor="transparent",
        pad="0.22",
        nodesep="0.58",
        ranksep="0.72",
    )
    dot.attr(
        "node",
        fontname="Helvetica",
        fontsize="12",
        color=pal["node_border"],
        fontcolor=pal["node_font"],
        style="filled",
        fillcolor=pal["node_fill"],
        penwidth="1.4",
    )
    dot.attr(
        "edge",
        fontname="Helvetica",
        fontsize="11",
        color=pal["edge_color"],
        fontcolor=pal["edge_font"],
        arrowsize="0.82",
        penwidth="1.25",
    )
    return dot


def build_dfa_graph(
    dfa: DFA,
    state_order: list[str] | None = None,
    custom_labels: dict[str, str] | None = None,
    dead_state: str | None = None,
    active_path: list[str] | None = None,
    accepted: bool | None = None,
    theme: str = "light",
) -> graphviz.Digraph:
    """Menghasilkan objek graphviz.Digraph untuk diagram state DFA (mendukung Light & Dark)."""
    pal = _get_palette(theme)
    dot = _configure_base_graph("DFA", theme=theme)
    ordered = state_order if state_order is not None else sorted_states(dfa.states)

    visited_states = set(active_path) if active_path else set()
    last_state = active_path[-1] if active_path else None
    traversed_edges: set[tuple[str, str]] = (
        {(active_path[i], active_path[i + 1]) for i in range(len(active_path) - 1)}
        if active_path and len(active_path) > 1
        else set()
    )

    start_marker = _make_start_marker_id(dfa.states)
    dot.node(start_marker, label="", shape="none", width="0", height="0", style="")

    for state in ordered:
        shape = "doublecircle" if state in dfa.final_states else "circle"
        label = custom_labels.get(state, state) if custom_labels else state
        node_attrs: dict[str, str] = {"shape": shape, "label": label}

        if state == last_state and accepted is not None:
            if accepted:
                node_attrs["fillcolor"] = pal["ok_fill"]
                node_attrs["color"] = pal["ok_border"]
                node_attrs["penwidth"] = "2.4"
            else:
                node_attrs["fillcolor"] = pal["err_fill"]
                node_attrs["color"] = pal["err_border"]
                node_attrs["penwidth"] = "2.4"
        elif state in visited_states:
            node_attrs["fillcolor"] = pal["active_fill"]
            node_attrs["color"] = pal["active_border"]
            node_attrs["penwidth"] = "2.0"
        elif state in dfa.final_states:
            node_attrs["fillcolor"] = pal["final_fill"]
            node_attrs["color"] = pal["final_border"]
        elif dead_state is not None and state == dead_state:
            node_attrs["fillcolor"] = pal["dead_fill"]
            node_attrs["color"] = pal["dead_border"]

        dot.node(state, **node_attrs)

    start_edge_attrs = {"color": pal["active_edge"], "penwidth": "1.8"} if active_path else {}
    dot.edge(start_marker, dfa.start_state, **start_edge_attrs)

    grouped_edges: dict[tuple[str, str], list[str]] = defaultdict(list)
    for (src, symbol), dst in dfa.transitions.items():
        grouped_edges[(src, dst)].append(symbol)

    order_index = {state: idx for idx, state in enumerate(ordered)}
    sorted_pairs = sorted(
        grouped_edges.keys(),
        key=lambda pair: (order_index.get(pair[0], 999), order_index.get(pair[1], 999)),
    )

    for src, dst in sorted_pairs:
        symbols_label = ", ".join(sorted(grouped_edges[(src, dst)]))
        edge_attrs: dict[str, str] = {"label": f" {symbols_label}"}
        if (src, dst) in traversed_edges:
            edge_attrs["color"] = pal["active_edge"]
            edge_attrs["fontcolor"] = pal["active_edge"]
            edge_attrs["penwidth"] = "2.2"
        dot.edge(src, dst, **edge_attrs)

    return dot


def build_nfa_graph(
    nfa: NFA,
    state_order: list[str] | None = None,
    active_states: frozenset[str] | set[str] | None = None,
    matching_final_states: frozenset[str] | set[str] | None = None,
    theme: str = "light",
) -> graphviz.Digraph:
    """Menghasilkan objek graphviz.Digraph untuk diagram state NFA standar (Light & Dark)."""
    pal = _get_palette(theme)
    dot = _configure_base_graph("NFA", theme=theme)
    ordered = state_order if state_order is not None else sorted_states(nfa.states)
    active_set = set(active_states) if active_states else set()
    matched_set = set(matching_final_states) if matching_final_states else set()

    start_marker = _make_start_marker_id(nfa.states)
    dot.node(start_marker, label="", shape="none", width="0", height="0", style="")

    for state in ordered:
        shape = "doublecircle" if state in nfa.final_states else "circle"
        node_attrs: dict[str, str] = {"shape": shape, "label": state}

        if state in matched_set:
            node_attrs["fillcolor"] = pal["ok_fill"]
            node_attrs["color"] = pal["ok_border"]
            node_attrs["penwidth"] = "2.4"
        elif state in active_set:
            node_attrs["fillcolor"] = pal["active_fill"]
            node_attrs["color"] = pal["active_border"]
            node_attrs["penwidth"] = "2.2"
        elif state in nfa.final_states:
            node_attrs["fillcolor"] = pal["final_fill"]
            node_attrs["color"] = pal["final_border"]

        dot.node(state, **node_attrs)

    dot.edge(start_marker, nfa.start_state)

    grouped_edges: dict[tuple[str, str], list[str]] = defaultdict(list)
    for (src, symbol), targets in nfa.transitions.items():
        for dst in targets:
            grouped_edges[(src, dst)].append(symbol)

    order_index = {state: idx for idx, state in enumerate(ordered)}
    sorted_pairs = sorted(
        grouped_edges.keys(),
        key=lambda pair: (order_index.get(pair[0], 999), order_index.get(pair[1], 999)),
    )

    for src, dst in sorted_pairs:
        symbols_label = ", ".join(sorted(set(grouped_edges[(src, dst)])))
        dot.edge(src, dst, label=f" {symbols_label}")

    return dot


def build_conversion_labels(
    conversion: ConversionResult, label_mode: str = "short"
) -> dict[str, str]:
    """Menyusun kamus label node untuk diagram DFA hasil konversi."""
    if label_mode == "combined":
        return {
            alias: f"{alias}:\\n{format_state_set(conversion.alias_to_subset[alias])}"
            for alias in conversion.state_order
        }
    return {alias: alias for alias in conversion.state_order}


def is_graphviz_binary_available() -> bool:
    """Memeriksa apakah binary sistem 'dot' (Graphviz) tersedia untuk ekspor PNG/SVG."""
    return shutil.which("dot") is not None


def render_graph_png(dot: graphviz.Digraph) -> bytes | None:
    """Merender diagram Graphviz ke bytes PNG jika binary 'dot' tersedia, else None."""
    if not is_graphviz_binary_available():
        return None
    try:
        return dot.pipe(format="png")
    except Exception:
        return None

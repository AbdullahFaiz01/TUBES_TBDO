"""Entry point Streamlit untuk Simulator DFA, NFA, dan Konversi NFA ke DFA (TBO)."""

from __future__ import annotations

from typing import Literal

import pandas as pd
import streamlit as st

from components import (
    load_layout_header,
    render_data_table,
    render_five_tuple_strip,
    render_footer,
    render_page_header,
    render_section_heading,
    render_state_path,
    render_status_callout,
)
from core.converter import (
    ConversionResult,
    check_equivalence,
    check_equivalence_batch,
    convert_nfa_to_dfa,
    parse_batch_strings,
)
from core.dfa import simulate_dfa, validate_dfa
from core.models import (
    DFA,
    NFA,
    format_state_set,
    format_string_display,
    parse_alphabet_input,
    parse_states_input,
    parse_transition_targets,
    sorted_states,
)
from core.nfa import simulate_nfa, validate_nfa
from utils.presets import DFAPreset, NFAPreset, PresetTestCase, get_dfa_presets, get_nfa_presets
from utils.visualizer import (
    build_conversion_labels,
    build_dfa_graph,
    build_nfa_graph,
    is_graphviz_binary_available,
    render_graph_png,
)


def _set_session_value(key: str, value: str) -> None:
    """Callback untuk mengubah nilai input di session_state sebelum widget dirender."""
    st.session_state[key] = value


def _format_state_marker(state: str, start_state: str, final_states: set[str]) -> str:
    """Memberi penanda konvensi Bab 4: panah '→' untuk state awal dan '*' untuk state akhir."""
    prefixes: list[str] = []
    if state == start_state:
        prefixes.append("→")
    if state in final_states:
        prefixes.append("*")
    if prefixes:
        return f"{' '.join(prefixes)} {state}"
    return state


def _build_dfa_transition_df(
    dfa: DFA, state_order: list[str] | None = None
) -> pd.DataFrame:
    """Menyusun DataFrame tabel transisi DFA dengan penanda → dan *."""
    ordered = state_order if state_order is not None else sorted_states(dfa.states)
    symbols = sorted(dfa.alphabet)
    rows: list[dict[str, str]] = []
    for state in ordered:
        row: dict[str, str] = {
            "State": _format_state_marker(state, dfa.start_state, dfa.final_states)
        }
        for sym in symbols:
            row[sym] = dfa.transitions.get((state, sym), "-")
        rows.append(row)
    return pd.DataFrame(rows)


def _build_nfa_transition_df(
    nfa: NFA, state_order: list[str] | None = None
) -> pd.DataFrame:
    """Menyusun DataFrame tabel transisi NFA standar dengan notasi himpunan dan ∅."""
    ordered = state_order if state_order is not None else sorted_states(nfa.states)
    symbols = sorted(nfa.alphabet)
    rows: list[dict[str, str]] = []
    for state in ordered:
        row: dict[str, str] = {
            "State": _format_state_marker(state, nfa.start_state, nfa.final_states)
        }
        for sym in symbols:
            targets = nfa.transitions.get((state, sym), set())
            row[sym] = format_state_set(targets)
        rows.append(row)
    return pd.DataFrame(rows)


def _build_conversion_table_df(conversion: ConversionResult) -> pd.DataFrame:
    """Menyusun Tabel Pemetaan Alias & Transisi DFA hasil konversi sesuai FR-04."""
    symbols = sorted(conversion.dfa.alphabet)
    rows: list[dict[str, str]] = []
    for alias in conversion.state_order:
        subset = conversion.alias_to_subset[alias]
        is_final = alias in conversion.dfa.final_states
        row: dict[str, str] = {
            "State DFA": _format_state_marker(
                alias, conversion.dfa.start_state, conversion.dfa.final_states
            ),
            "Himpunan NFA": format_state_set(subset),
        }
        for sym in symbols:
            row[sym] = conversion.dfa.transitions[(alias, sym)]
        row["Final?"] = "Ya" if is_final else "Tidak"
        rows.append(row)
    return pd.DataFrame(rows)


def _render_graph_panel(
    dot,
    file_stem: str,
    key_prefix: str,
    card_key: str,
    title: str | None = None,
) -> None:
    """Merender diagram Graphviz di dalam kontainer kartu beserta tombol unduh DOT/PNG."""
    with st.container(key=card_key):
        if title:
            st.markdown(f"**{title}**")
        st.graphviz_chart(dot, width="stretch")

        has_binary = is_graphviz_binary_available()
        if has_binary:
            png_bytes = render_graph_png(dot)
            with st.container(horizontal=True, gap="small"):
                st.download_button(
                    label="Unduh Kode DOT (.dot)",
                    icon=":material/download:",
                    data=dot.source,
                    file_name=f"{file_stem}.dot",
                    mime="text/vnd.graphviz",
                    key=f"{key_prefix}_dl_dot",
                )
                if png_bytes is not None:
                    st.download_button(
                        label="Unduh PNG (.png)",
                        icon=":material/image:",
                        data=png_bytes,
                        file_name=f"{file_stem}.png",
                        mime="image/png",
                        key=f"{key_prefix}_dl_png",
                    )
        else:
            st.download_button(
                label="Unduh Kode DOT (.dot)",
                icon=":material/download:",
                data=dot.source,
                file_name=f"{file_stem}.dot",
                mime="text/vnd.graphviz",
                key=f"{key_prefix}_dl_dot",
            )
            st.caption(
                "Diagram dirender langsung di browser. Untuk ekspor gambar laporan, "
                "gunakan tangkapan layar atau tempelkan file .dot ke penampil Graphviz daring "
                "(binary Graphviz sistem tidak terpasang)."
            )


def _render_quick_test_buttons(
    sample_tests: tuple[PresetTestCase, ...], input_key: str, btn_prefix: str
) -> None:
    """Menampilkan tombol pintasan untuk mengisi string uji bawaan preset (responsif wrap)."""
    if not sample_tests:
        return
    st.caption("Contoh string uji dari materi perkuliahan (klik untuk mengisi otomatis):")
    with st.container(horizontal=True, wrap=True, gap="small"):
        for idx, tc in enumerate(sample_tests):
            label_str = format_string_display(tc.input_string)
            status_tag = "Diterima" if tc.expected_accepted else "Ditolak"
            st.button(
                f"{label_str} · {status_tag}",
                key=f"{btn_prefix}_sample_{idx}",
                help=tc.note,
                on_click=_set_session_value,
                args=(input_key, tc.input_string),
            )


def _init_manual_dfa_state(presets: dict[str, DFAPreset]) -> None:
    """Inisialisasi state editor manual DFA dengan contoh awal yang valid."""
    if "dfa_m_initialized" in st.session_state:
        return
    default_dfa = presets["DFA-1"].automaton
    ordered_q = sorted_states(default_dfa.states)
    st.session_state["dfa_m_states_str"] = ", ".join(ordered_q)
    st.session_state["dfa_m_alphabet_str"] = ", ".join(sorted(default_dfa.alphabet))
    st.session_state["dfa_m_start"] = default_dfa.start_state
    st.session_state["dfa_m_finals"] = sorted_states(default_dfa.final_states)
    st.session_state["dfa_m_trans_map"] = dict(default_dfa.transitions)
    st.session_state["dfa_m_version"] = 0
    st.session_state["dfa_m_initialized"] = True


def _load_preset_into_manual_dfa(preset: DFAPreset) -> None:
    """Callback memuat preset DFA ke editor manual agar mudah dimodifikasi."""
    dfa = preset.automaton
    ordered_q = sorted_states(dfa.states)
    st.session_state["dfa_m_states_str"] = ", ".join(ordered_q)
    st.session_state["dfa_m_alphabet_str"] = ", ".join(sorted(dfa.alphabet))
    st.session_state["dfa_m_start"] = dfa.start_state
    st.session_state["dfa_m_finals"] = sorted_states(dfa.final_states)
    st.session_state["dfa_m_trans_map"] = dict(dfa.transitions)
    st.session_state["dfa_m_version"] = st.session_state.get("dfa_m_version", 0) + 1


def _render_manual_dfa_editor(presets: dict[str, DFAPreset]) -> tuple[DFA | None, list[str]]:
    """Merender form Input Manual untuk DFA beserta validasi FR-01 dan FR-02."""
    _init_manual_dfa_state(presets)

    with st.expander("Salin Preset ke Form Manual (Opsional)", expanded=False):
        tpl_col1, tpl_col2 = st.columns([3, 1], vertical_alignment="bottom")
        chosen_key = tpl_col1.selectbox(
            "Pilih template preset DFA",
            options=list(presets.keys()),
            format_func=lambda k: presets[k].name,
            key="dfa_m_tpl_select",
        )
        tpl_col2.button(
            "Salin ke Form Manual",
            key="dfa_m_load_tpl_btn",
            on_click=_load_preset_into_manual_dfa,
            args=(presets[chosen_key],),
            width="stretch",
        )

    col_q, col_s = st.columns(2)
    states_raw = col_q.text_input(
        "Daftar State (Q), pisahkan dengan koma",
        key="dfa_m_states_str",
        placeholder="Contoh: q0, q1, q2",
    )
    alphabet_raw = col_s.text_input(
        "Daftar Alfabet (Σ), 1 karakter per simbol",
        key="dfa_m_alphabet_str",
        placeholder="Contoh: 0, 1",
    )

    states_list, state_errors = parse_states_input(states_raw)
    symbols_list, symbol_errors = parse_alphabet_input(alphabet_raw)
    parse_errors = state_errors + symbol_errors

    if parse_errors:
        return None, parse_errors

    if st.session_state.get("dfa_m_start") not in states_list:
        st.session_state["dfa_m_start"] = states_list[0]
    st.session_state["dfa_m_finals"] = [
        s for s in st.session_state.get("dfa_m_finals", []) if s in states_list
    ]

    col_start, col_final = st.columns(2)
    start_state = col_start.selectbox(
        "State Awal (q₀)",
        options=states_list,
        key="dfa_m_start",
    )
    final_states_list = col_final.multiselect(
        "Himpunan State Akhir (F)",
        options=states_list,
        key="dfa_m_finals",
    )

    st.markdown("**Editor Tabel Fungsi Transisi (δ : Q × Σ → Q)**")
    st.caption(
        "Isi tepat satu nama state dari Q pada setiap sel. "
        "Sel kosong atau bercabang (dipisahkan koma) akan ditolak oleh validasi deterministik."
    )

    sorted_syms = sorted(symbols_list)
    trans_map: dict[tuple[str, str], str] = st.session_state.get("dfa_m_trans_map", {})
    editor_rows: list[dict[str, str]] = []
    for q in states_list:
        row: dict[str, str] = {"State": q}
        for sym in sorted_syms:
            row[sym] = str(trans_map.get((q, sym), ""))
        editor_rows.append(row)

    editor_df = pd.DataFrame(editor_rows)
    version = st.session_state.get("dfa_m_version", 0)
    editor_key = f"dfa_m_editor_{version}_{'_'.join(states_list)}_{'_'.join(sorted_syms)}"

    column_config = {
        "State": st.column_config.TextColumn("State", disabled=True),
        **{sym: st.column_config.TextColumn(f"Simbol '{sym}'") for sym in sorted_syms},
    }
    edited_df = st.data_editor(
        editor_df,
        key=editor_key,
        width="stretch",
        hide_index=True,
        num_rows="fixed",
        column_config=column_config,
    )

    transitions: dict[tuple[str, str], str] = {}
    raw_targets: dict[tuple[str, str], list[str]] = {}
    new_trans_map = dict(trans_map)

    for _, row in edited_df.iterrows():
        src = str(row["State"])
        for sym in sorted_syms:
            raw_val = "" if pd.isna(row[sym]) else str(row[sym]).strip()
            new_trans_map[(src, sym)] = raw_val
            targets = parse_transition_targets(raw_val)
            raw_targets[(src, sym)] = targets
            transitions[(src, sym)] = raw_val

    st.session_state["dfa_m_trans_map"] = new_trans_map

    dfa = DFA(
        states=set(states_list),
        alphabet=set(sorted_syms),
        transitions=transitions,
        start_state=start_state,
        final_states=set(final_states_list),
    )
    errors = validate_dfa(dfa, raw_targets=raw_targets)
    if errors:
        return None, errors
    return dfa, []


def _init_manual_nfa_state(prefix: str, presets: dict[str, NFAPreset]) -> None:
    """Inisialisasi state editor manual NFA (dipakai mode Simulasi NFA dan Konversi)."""
    init_key = f"{prefix}_initialized"
    if init_key in st.session_state:
        return
    default_nfa = presets["NFA-1"].automaton
    ordered_q = sorted_states(default_nfa.states)
    st.session_state[f"{prefix}_states_str"] = ", ".join(ordered_q)
    st.session_state[f"{prefix}_alphabet_str"] = ", ".join(sorted(default_nfa.alphabet))
    st.session_state[f"{prefix}_start"] = default_nfa.start_state
    st.session_state[f"{prefix}_finals"] = sorted_states(default_nfa.final_states)
    st.session_state[f"{prefix}_trans_map"] = {
        k: ", ".join(sorted_states(v)) if v else "-"
        for k, v in default_nfa.transitions.items()
    }
    st.session_state[f"{prefix}_version"] = 0
    st.session_state[init_key] = True


def _load_preset_into_manual_nfa(prefix: str, preset: NFAPreset) -> None:
    """Callback memuat preset NFA ke editor manual."""
    nfa = preset.automaton
    ordered_q = sorted_states(nfa.states)
    st.session_state[f"{prefix}_states_str"] = ", ".join(ordered_q)
    st.session_state[f"{prefix}_alphabet_str"] = ", ".join(sorted(nfa.alphabet))
    st.session_state[f"{prefix}_start"] = nfa.start_state
    st.session_state[f"{prefix}_finals"] = sorted_states(nfa.final_states)
    st.session_state[f"{prefix}_trans_map"] = {
        k: ", ".join(sorted_states(v)) if v else "-"
        for k, v in nfa.transitions.items()
    }
    st.session_state[f"{prefix}_version"] = st.session_state.get(f"{prefix}_version", 0) + 1


def _render_manual_nfa_editor(
    prefix: str, presets: dict[str, NFAPreset]
) -> tuple[NFA | None, list[str]]:
    """Merender form Input Manual untuk NFA standar beserta validasi FR-01 dan FR-03."""
    _init_manual_nfa_state(prefix, presets)

    with st.expander("Salin Preset ke Form Manual (Opsional)", expanded=False):
        tpl_col1, tpl_col2 = st.columns([3, 1], vertical_alignment="bottom")
        chosen_key = tpl_col1.selectbox(
            "Pilih template preset NFA",
            options=list(presets.keys()),
            format_func=lambda k: presets[k].name,
            key=f"{prefix}_tpl_select",
        )
        tpl_col2.button(
            "Salin ke Form Manual",
            key=f"{prefix}_load_tpl_btn",
            on_click=_load_preset_into_manual_nfa,
            args=(prefix, presets[chosen_key]),
            width="stretch",
        )

    col_q, col_s = st.columns(2)
    states_raw = col_q.text_input(
        "Daftar State (Q), pisahkan dengan koma",
        key=f"{prefix}_states_str",
        placeholder="Contoh: q0, q1, q2",
    )
    alphabet_raw = col_s.text_input(
        "Daftar Alfabet (Σ), 1 karakter per simbol",
        key=f"{prefix}_alphabet_str",
        placeholder="Contoh: 0, 1",
    )

    states_list, state_errors = parse_states_input(states_raw)
    symbols_list, symbol_errors = parse_alphabet_input(alphabet_raw)
    parse_errors = state_errors + symbol_errors

    if parse_errors:
        return None, parse_errors

    start_key = f"{prefix}_start"
    finals_key = f"{prefix}_finals"
    if st.session_state.get(start_key) not in states_list:
        st.session_state[start_key] = states_list[0]
    st.session_state[finals_key] = [
        s for s in st.session_state.get(finals_key, []) if s in states_list
    ]

    col_start, col_final = st.columns(2)
    start_state = col_start.selectbox(
        "State Awal (q₀)",
        options=states_list,
        key=start_key,
    )
    final_states_list = col_final.multiselect(
        "Himpunan State Akhir (F)",
        options=states_list,
        key=finals_key,
    )

    st.markdown("**Editor Tabel Fungsi Transisi (δ : Q × Σ → P(Q))**")
    st.caption(
        "Pisahkan beberapa state tujuan dengan koma (contoh: q0, q1). "
        "Sel kosong atau '-' diinterpretasikan sebagai himpunan kosong (∅)."
    )

    sorted_syms = sorted(symbols_list)
    trans_map: dict[tuple[str, str], str] = st.session_state.get(f"{prefix}_trans_map", {})
    editor_rows: list[dict[str, str]] = []
    for q in states_list:
        row: dict[str, str] = {"State": q}
        for sym in sorted_syms:
            row[sym] = str(trans_map.get((q, sym), "-"))
        editor_rows.append(row)

    editor_df = pd.DataFrame(editor_rows)
    version = st.session_state.get(f"{prefix}_version", 0)
    editor_key = f"{prefix}_editor_{version}_{'_'.join(states_list)}_{'_'.join(sorted_syms)}"

    column_config = {
        "State": st.column_config.TextColumn("State", disabled=True),
        **{sym: st.column_config.TextColumn(f"Simbol '{sym}'") for sym in sorted_syms},
    }
    edited_df = st.data_editor(
        editor_df,
        key=editor_key,
        width="stretch",
        hide_index=True,
        num_rows="fixed",
        column_config=column_config,
    )

    transitions: dict[tuple[str, str], set[str]] = {}
    new_trans_map = dict(trans_map)
    for _, row in edited_df.iterrows():
        src = str(row["State"])
        for sym in sorted_syms:
            raw_val = "" if pd.isna(row[sym]) else str(row[sym]).strip()
            new_trans_map[(src, sym)] = raw_val
            transitions[(src, sym)] = set(parse_transition_targets(raw_val))

    st.session_state[f"{prefix}_trans_map"] = new_trans_map

    nfa = NFA(
        states=set(states_list),
        alphabet=set(sorted_syms),
        transitions=transitions,
        start_state=start_state,
        final_states=set(final_states_list),
    )
    errors = validate_nfa(nfa)
    if errors:
        return None, errors
    return nfa, []


def _render_validation_errors(errors: list[str]) -> None:
    """Menampilkan daftar galat validasi secara jelas tanpa membuat aplikasi crash."""
    bullet_lines = "\n".join(f"- {err}" for err in errors)
    st.error(f"Definisi mesin belum valid. Perbaiki poin berikut:\n{bullet_lines}")


def _render_dfa_mode(effective_theme: Literal["light", "dark"]) -> None:
    """Halaman Mode 1: Simulasi DFA (FR-02)."""
    render_page_header(
        "Simulasi Deterministic Finite Automata (DFA)",
        "Validasi fungsi transisi total (deterministik), visualisasi diagram state, "
        "dan penelusuran string langkah demi langkah termasuk string kosong ε.",
    )
    presets = get_dfa_presets()

    render_section_heading(
        1,
        "Definisi Mesin DFA",
        "Pilih studi kasus dari materi perkuliahan atau susun 5-tuple secara manual.",
    )
    source_mode = st.radio(
        "Sumber Data Mesin",
        options=["Gunakan Preset Materi Kuliah", "Input Manual"],
        horizontal=True,
        key="dfa_source_mode",
    )

    active_preset: DFAPreset | None = None
    if source_mode == "Gunakan Preset Materi Kuliah":
        preset_key = st.selectbox(
            "Pilih Preset DFA",
            options=list(presets.keys()),
            format_func=lambda k: presets[k].name,
            key="dfa_preset_select",
        )
        active_preset = presets[preset_key]
        st.caption(f"Referensi: {active_preset.reference}. {active_preset.description}")
        dfa: DFA | None = active_preset.automaton
        errors: list[str] = validate_dfa(dfa)
    else:
        dfa, errors = _render_manual_dfa_editor(presets)

    if errors or dfa is None:
        _render_validation_errors(errors)
        return

    render_five_tuple_strip(
        "DFA", dfa.states, dfa.alphabet, dfa.start_state, dfa.final_states
    )
    st.markdown("**Tabel Transisi DFA**")
    render_data_table(_build_dfa_transition_df(dfa))

    input_key = "dfa_test_string"
    preset_tracker_key = "dfa_last_preset_key"
    if active_preset is not None:
        if st.session_state.get(preset_tracker_key) != active_preset.key:
            st.session_state[input_key] = active_preset.sample_tests[0].input_string
            st.session_state[preset_tracker_key] = active_preset.key
    elif input_key not in st.session_state:
        st.session_state[input_key] = ""

    preview_result = simulate_dfa(dfa, st.session_state.get(input_key, ""))

    render_section_heading(
        2,
        "Visualisasi Diagram State",
        "Lingkaran ganda menandakan final state (F), dan jalur aktif disorot mengikuti string uji.",
    )
    highlight_dfa = st.checkbox(
        "Sorot lintasan string uji pada diagram",
        value=True,
        key="dfa_highlight_graph",
    )
    dot = build_dfa_graph(
        dfa,
        active_path=preview_result.path if highlight_dfa else None,
        accepted=preview_result.accepted if highlight_dfa else None,
        theme=effective_theme,
    )
    _render_graph_panel(
        dot,
        file_stem=(active_preset.key.lower() if active_preset else "dfa_manual"),
        key_prefix="dfa_graph",
        card_key="dfa_graph_card",
    )

    render_section_heading(
        3,
        "Pengujian String & Penelusuran Langkah",
        "Uji penerimaan string w menggunakan fungsi transisi diperluas δ*.",
    )
    if active_preset is not None:
        _render_quick_test_buttons(active_preset.sample_tests, input_key, "dfa")

    test_string = st.text_input(
        "Masukkan String Uji (w)",
        key=input_key,
        help="Biarkan kosong untuk menguji string kosong (ε).",
        placeholder="Kosongkan untuk menguji ε",
    )
    st.caption(
        f"String yang diuji: `{format_string_display(test_string)}` "
        f"(panjang = {len(test_string)}). Kolom kosong merepresentasikan string kosong ε."
    )

    result = simulate_dfa(dfa, test_string)

    render_status_callout(result.accepted, result.reason)
    render_state_path(
        result.path,
        dfa.final_states,
        accepted=result.accepted,
        invalid_symbol=result.invalid_symbol,
    )

    if result.trace:
        trace_df = pd.DataFrame(
            [
                {
                    "Langkah": step.step,
                    "State Saat Ini": step.current_state,
                    "Baca": step.symbol,
                    "Transisi": step.transition_expr,
                    "State Baru": step.next_state,
                }
                for step in result.trace
            ]
        )
        st.markdown("**Tabel Penelusuran Langkah (Step-by-Step Trace)**")
        render_data_table(trace_df)
    elif test_string == "":
        st.info(
            "Tidak ada transisi karakter karena string uji adalah string kosong (ε). "
            f"Evaluasi dilakukan langsung pada state awal '{dfa.start_state}'."
        )
    else:
        st.info(
            "Tidak ada transisi yang berhasil dijalankan karena karakter pertama "
            f"'{result.invalid_symbol}' berada di luar alfabet Σ."
        )


def _render_nfa_mode(effective_theme: Literal["light", "dark"]) -> None:
    """Halaman Mode 2: Simulasi NFA Standar (FR-03)."""
    render_page_header(
        "Simulasi Nondeterministic Finite Automata (NFA Standar)",
        "Pelacakan himpunan state aktif melalui operasi union pada setiap simbol input, "
        "lengkap dengan deteksi jalur buntu (∅) dan sorotan final state.",
    )
    presets = get_nfa_presets()

    render_section_heading(
        1,
        "Definisi Mesin NFA",
        "Pilih preset Bab 6-7 atau definisikan transisi bercabang dan himpunan kosong secara manual.",
    )
    source_mode = st.radio(
        "Sumber Data Mesin",
        options=["Gunakan Preset Materi Kuliah", "Input Manual"],
        horizontal=True,
        key="nfa_source_mode",
    )

    active_preset: NFAPreset | None = None
    if source_mode == "Gunakan Preset Materi Kuliah":
        preset_key = st.selectbox(
            "Pilih Preset NFA",
            options=list(presets.keys()),
            format_func=lambda k: presets[k].name,
            key="nfa_preset_select",
        )
        active_preset = presets[preset_key]
        st.caption(f"Referensi: {active_preset.reference}. {active_preset.description}")
        nfa: NFA | None = active_preset.automaton
        errors: list[str] = validate_nfa(nfa)
    else:
        nfa, errors = _render_manual_nfa_editor("nfa_m", presets)

    if errors or nfa is None:
        _render_validation_errors(errors)
        return

    render_five_tuple_strip(
        "NFA Standar", nfa.states, nfa.alphabet, nfa.start_state, nfa.final_states
    )
    st.markdown("**Tabel Transisi NFA**")
    render_data_table(_build_nfa_transition_df(nfa))

    input_key = "nfa_test_string"
    preset_tracker_key = "nfa_last_preset_key"
    if active_preset is not None:
        if st.session_state.get(preset_tracker_key) != active_preset.key:
            default_sample = next(
                (tc.input_string for tc in active_preset.sample_tests if tc.expected_accepted),
                active_preset.sample_tests[0].input_string,
            )
            st.session_state[input_key] = default_sample
            st.session_state[preset_tracker_key] = active_preset.key
    elif input_key not in st.session_state:
        st.session_state[input_key] = ""

    preview_result = simulate_nfa(nfa, st.session_state.get(input_key, ""))

    render_section_heading(
        2,
        "Visualisasi Diagram State",
        "State aktif terakhir dan final state yang tercapai disorot langsung pada diagram.",
    )
    highlight_nfa = st.checkbox(
        "Sorot himpunan state aktif akhir pada diagram",
        value=True,
        key="nfa_highlight_graph",
    )
    dot = build_nfa_graph(
        nfa,
        active_states=preview_result.final_active_states if highlight_nfa else None,
        matching_final_states=preview_result.matching_final_states if highlight_nfa else None,
        theme=effective_theme,
    )
    _render_graph_panel(
        dot,
        file_stem=(active_preset.key.lower() if active_preset else "nfa_manual"),
        key_prefix="nfa_graph",
        card_key="nfa_graph_card",
    )

    render_section_heading(
        3,
        "Pengujian String & Pelacakan Himpunan State Aktif",
        "String diterima jika minimal satu state pada himpunan aktif akhir termasuk anggota F.",
    )
    if active_preset is not None:
        _render_quick_test_buttons(active_preset.sample_tests, input_key, "nfa")

    test_string = st.text_input(
        "Masukkan String Uji (w)",
        key=input_key,
        help="Biarkan kosong untuk menguji string kosong (ε).",
        placeholder="Kosongkan untuk menguji ε",
    )
    st.caption(
        f"String yang diuji: `{format_string_display(test_string)}` "
        f"(panjang = {len(test_string)}). Kolom kosong merepresentasikan string kosong ε."
    )

    result = simulate_nfa(nfa, test_string)

    extra_note = None
    if result.accepted:
        extra_note = (
            f"Final state tercapai: {format_state_set(result.matching_final_states)} "
            f"dari himpunan aktif akhir {format_state_set(result.final_active_states)}."
        )
    render_status_callout(result.accepted, result.reason, extra_note=extra_note)

    if result.dead_end:
        st.warning(
            "Simulasi berhenti lebih awal karena memasuki jalur buntu (∅): "
            "tidak ada state aktif tersisa untuk melanjutkan pembacaan simbol."
        )

    if result.trace:
        trace_df = pd.DataFrame(
            [
                {
                    "Langkah": step.step,
                    "Himpunan State Saat Ini": format_state_set(step.current_states),
                    "Baca": step.symbol,
                    "Himpunan State Baru": (
                        "∅ (jalur buntu)"
                        if step.is_dead_end
                        else format_state_set(step.next_states)
                    ),
                }
                for step in result.trace
            ]
        )
        st.markdown("**Tabel Penelusuran Himpunan State Aktif (Step-by-Step Trace)**")
        render_data_table(trace_df, status_columns={"Himpunan State Baru"})
    elif test_string == "":
        st.info(
            "Tidak ada transisi karakter karena string uji adalah string kosong (ε). "
            f"Evaluasi langsung memeriksa {{{nfa.start_state}}} ∩ F."
        )
    else:
        st.info(
            "Tidak ada transisi yang dijalankan karena karakter pertama "
            f"'{result.invalid_symbol}' berada di luar alfabet Σ."
        )


def _render_converter_mode(effective_theme: Literal["light", "dark"]) -> None:
    """Halaman Mode 3: Konversi NFA ke DFA (Subset Construction) & Uji Ekuivalensi (FR-04)."""
    render_page_header(
        "Konversi NFA ke DFA (Subset Construction)",
        "Mengubah NFA standar menjadi DFA ekuivalen menggunakan penelusuran BFS, "
        "pemetaan alias alfabetis, penanganan Dead State ∅, dan verifikasi ekuivalensi.",
    )
    presets = get_nfa_presets()

    render_section_heading(
        1,
        "Definisi NFA Sumber",
        "Tentukan NFA yang akan dikonversi ke bentuk deterministik (DFA).",
    )
    source_mode = st.radio(
        "Sumber Data NFA",
        options=["Gunakan Preset Materi Kuliah", "Input Manual"],
        horizontal=True,
        key="conv_source_mode",
    )

    active_preset: NFAPreset | None = None
    if source_mode == "Gunakan Preset Materi Kuliah":
        preset_key = st.selectbox(
            "Pilih Preset NFA untuk Dikonversi",
            options=list(presets.keys()),
            format_func=lambda k: presets[k].name,
            key="conv_preset_select",
        )
        active_preset = presets[preset_key]
        st.caption(f"Referensi: {active_preset.reference}. {active_preset.description}")
        nfa: NFA | None = active_preset.automaton
        errors: list[str] = validate_nfa(nfa)
    else:
        nfa, errors = _render_manual_nfa_editor("conv_m", presets)

    if errors or nfa is None:
        _render_validation_errors(errors)
        return

    render_five_tuple_strip(
        "NFA Sumber", nfa.states, nfa.alphabet, nfa.start_state, nfa.final_states
    )
    st.markdown("**Tabel Transisi NFA Asli**")
    render_data_table(_build_nfa_transition_df(nfa))

    conversion = convert_nfa_to_dfa(nfa)

    single_key = "conv_single_test_string"
    preset_tracker_key = "conv_last_preset_key"
    if active_preset is not None:
        if st.session_state.get(preset_tracker_key) != active_preset.key:
            default_sample = next(
                (tc.input_string for tc in active_preset.sample_tests if tc.expected_accepted),
                active_preset.sample_tests[0].input_string,
            )
            st.session_state[single_key] = default_sample
            st.session_state[preset_tracker_key] = active_preset.key
    elif single_key not in st.session_state:
        st.session_state[single_key] = ""

    preview_eq = check_equivalence(nfa, conversion.dfa, st.session_state.get(single_key, ""))

    render_section_heading(
        2,
        "Hasil Konversi: Diagram Side-by-Side & Tabel Pemetaan DFA",
        "Bandingkan struktur NFA asli di sisi kiri dan DFA ekuivalen hasil Subset Construction di sisi kanan.",
    )

    ctrl_col1, ctrl_col2 = st.columns([2, 1], vertical_alignment="center")
    label_choice = ctrl_col1.radio(
        "Mode Label Node pada Diagram DFA",
        options=["Alias Singkat (A, B, C)", "Gabungan (A: {q0})"],
        horizontal=True,
        key="conv_label_mode",
    )
    highlight_conv = ctrl_col2.checkbox(
        "Sorot lintasan string uji pada diagram",
        value=True,
        key="conv_highlight_graph",
    )
    label_mode = "short" if label_choice.startswith("Alias") else "combined"

    col_left, col_right = st.columns(2)
    with col_left:
        nfa_dot = build_nfa_graph(
            nfa,
            active_states=preview_eq.nfa_result.final_active_states if highlight_conv else None,
            matching_final_states=(
                preview_eq.nfa_result.matching_final_states if highlight_conv else None
            ),
            theme=effective_theme,
        )
        _render_graph_panel(
            nfa_dot,
            file_stem=(f"{active_preset.key.lower()}_nfa" if active_preset else "manual_nfa"),
            key_prefix="conv_nfa_graph",
            card_key="conv_nfa_card",
            title="NFA Asli",
        )

    with col_right:
        dfa_labels = build_conversion_labels(conversion, label_mode=label_mode)
        dfa_dot = build_dfa_graph(
            conversion.dfa,
            state_order=conversion.state_order,
            custom_labels=dfa_labels,
            dead_state=conversion.dead_state_alias,
            active_path=preview_eq.dfa_result.path if highlight_conv else None,
            accepted=preview_eq.dfa_result.accepted if highlight_conv else None,
            theme=effective_theme,
        )
        _render_graph_panel(
            dfa_dot,
            file_stem=(
                f"{active_preset.key.lower()}_dfa_converted"
                if active_preset
                else "manual_dfa_converted"
            ),
            key_prefix="conv_dfa_graph",
            card_key="conv_dfa_card",
            title="DFA Hasil Konversi",
        )

    render_five_tuple_strip(
        "DFA Hasil Konversi",
        conversion.dfa.states,
        conversion.dfa.alphabet,
        conversion.dfa.start_state,
        conversion.dfa.final_states,
        state_order=conversion.state_order,
    )

    if conversion.has_dead_state:
        st.caption(
            f"Dead State terdeteksi pada alias `{conversion.dead_state_alias} = ∅` "
            "(memiliki transisi loop ke dirinya sendiri untuk seluruh simbol pada Σ)."
        )
    else:
        st.caption("Konversi selesai tanpa membutuhkan Dead State (∅).")

    st.markdown("**Tabel Pemetaan Alias & Transisi DFA Hasil Konversi**")
    render_data_table(_build_conversion_table_df(conversion), status_columns={"Final?"})

    if active_preset is not None:
        st.info(active_preset.slide_note)

    render_section_heading(
        3,
        "Uji Ekuivalensi (NFA Asli vs DFA Hasil Konversi)",
        "Pastikan kedua mesin selalu menghasilkan keputusan yang identik untuk string uji tunggal maupun batch.",
    )
    tab_single, tab_batch = st.tabs(["Uji String Tunggal", "Uji Ekuivalensi Batch"])

    with tab_single:
        if active_preset is not None:
            _render_quick_test_buttons(active_preset.sample_tests, single_key, "conv")

        test_string = st.text_input(
            "Masukkan String Uji (w)",
            key=single_key,
            help="Biarkan kosong untuk menguji string kosong (ε).",
            placeholder="Kosongkan untuk menguji ε",
        )
        st.caption(
            f"String yang diuji: `{format_string_display(test_string)}`. "
            "Kolom kosong merepresentasikan string kosong ε."
        )

        eq_row = check_equivalence(nfa, conversion.dfa, test_string)

        c1, c2, c3 = st.columns(3)
        c1.metric(
            "Hasil NFA Asli",
            "DITERIMA" if eq_row.nfa_accepted else "DITOLAK",
        )
        c2.metric(
            "Hasil DFA Konversi",
            "DITERIMA" if eq_row.dfa_accepted else "DITOLAK",
        )
        c3.metric(
            "Status Ekuivalen",
            "Cocok" if eq_row.is_equivalent else "Tidak Cocok",
        )

        if eq_row.is_equivalent:
            verdict = "DITERIMA (ACCEPTED)" if eq_row.dfa_accepted else "DITOLAK (REJECTED)"
            render_status_callout(
                eq_row.dfa_accepted,
                f"Kedua mesin ekuivalen (Cocok) dengan keputusan {verdict} "
                f"untuk string '{eq_row.display_string}'.",
            )
        else:
            render_status_callout(
                False,
                "Ketidakcocokan terdeteksi antara hasil NFA asli dan DFA hasil konversi.",
            )

        render_state_path(
            eq_row.dfa_result.path,
            conversion.dfa.final_states,
            accepted=eq_row.dfa_accepted,
            invalid_symbol=eq_row.dfa_result.invalid_symbol,
            label="Lintasan DFA Hasil Konversi",
        )

        trace_col1, trace_col2 = st.columns(2)
        with trace_col1:
            st.markdown("**Penelusuran NFA Asli**")
            if eq_row.nfa_result.trace:
                nfa_trace_df = pd.DataFrame(
                    [
                        {
                            "Langkah": step.step,
                            "Himpunan State Saat Ini": format_state_set(step.current_states),
                            "Baca": step.symbol,
                            "Himpunan State Baru": (
                                "∅ (jalur buntu)"
                                if step.is_dead_end
                                else format_state_set(step.next_states)
                            ),
                        }
                        for step in eq_row.nfa_result.trace
                    ]
                )
                render_data_table(nfa_trace_df, status_columns={"Himpunan State Baru"})
            else:
                st.info(eq_row.nfa_result.reason)

        with trace_col2:
            st.markdown("**Penelusuran DFA Hasil Konversi**")
            if eq_row.dfa_result.trace:
                dfa_trace_df = pd.DataFrame(
                    [
                        {
                            "Langkah": step.step,
                            "State Saat Ini": step.current_state,
                            "Baca": step.symbol,
                            "Transisi": step.transition_expr,
                            "State Baru": step.next_state,
                        }
                        for step in eq_row.dfa_result.trace
                    ]
                )
                render_data_table(dfa_trace_df)
            else:
                st.info(eq_row.dfa_result.reason)

    with tab_batch:
        context_signature = (
            f"preset:{active_preset.key}"
            if active_preset is not None
            else f"manual:{''.join(sorted(nfa.alphabet))}"
        )
        batch_key = "conv_batch_text"
        sig_key = "conv_batch_sig"

        if st.session_state.get(sig_key) != context_signature:
            if active_preset is not None:
                default_lines = [
                    format_string_display(tc.input_string)
                    for tc in active_preset.sample_tests
                ]
            else:
                syms = sorted(nfa.alphabet)
                first = syms[0]
                second = syms[1] if len(syms) > 1 else syms[0]
                default_lines = [first, first + second, second + first, "ε"]
            st.session_state[batch_key] = "\n".join(default_lines)
            st.session_state[sig_key] = context_signature

        raw_batch = st.text_area(
            "Daftar String Uji (satu string per baris)",
            key=batch_key,
            height=170,
        )
        st.caption(
            "Aturan input batch: tulis `ε` atau `eps` untuk mewakili string kosong; "
            "baris kosong akan diabaikan secara otomatis."
        )

        batch_strings = parse_batch_strings(raw_batch)
        if not batch_strings:
            st.info(
                "Daftar uji kosong. Masukkan minimal satu string uji pada kotak di atas "
                "untuk menjalankan uji ekuivalensi batch."
            )
        else:
            rows = check_equivalence_batch(nfa, conversion.dfa, batch_strings)
            matched_count = sum(1 for r in rows if r.is_equivalent)
            total_count = len(rows)

            if matched_count == total_count:
                st.success(
                    f"Seluruh {total_count} string uji ekuivalen "
                    f"({matched_count}/{total_count} cocok antara NFA asli dan DFA hasil konversi)."
                )
            else:
                st.error(
                    f"Ditemukan perbedaan: hanya {matched_count}/{total_count} string yang cocok."
                )

            batch_df = pd.DataFrame(
                [
                    {
                        "String Uji": r.display_string,
                        "Lintasan DFA": r.dfa_path.replace(" -> ", " → "),
                        "Hasil NFA": "Diterima" if r.nfa_accepted else "Ditolak",
                        "Hasil DFA": "Diterima" if r.dfa_accepted else "Ditolak",
                        "Status Ekuivalen": "Cocok" if r.is_equivalent else "Tidak",
                    }
                    for r in rows
                ]
            )
            render_data_table(
                batch_df,
                status_columns={"Hasil NFA", "Hasil DFA", "Status Ekuivalen"},
            )


def main() -> None:
    """Konfigurasi halaman Streamlit dan pemuatan layout web (Navbar, Main, Sidebar, Footer)."""
    st.set_page_config(
        page_title="Automata Lab · Simulator DFA, NFA & Konversi NFA ke DFA",
        layout="wide",
        initial_sidebar_state="expanded",
    )

    active_mode, effective_theme = load_layout_header()

    with st.container(key="tbo_main_content"):
        if active_mode == "Simulasi DFA":
            _render_dfa_mode(effective_theme)
        elif active_mode == "Simulasi NFA":
            _render_nfa_mode(effective_theme)
        else:
            _render_converter_mode(effective_theme)

    render_footer(active_mode)


if __name__ == "__main__":
    main()

"""Algoritma Subset Construction (Konversi NFA ke DFA) dan Uji Ekuivalensi (FR-04)."""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass

from core.dfa import DFASimulationResult, simulate_dfa
from core.models import DFA, NFA, format_string_display
from core.nfa import NFASimulationResult, simulate_nfa, validate_nfa


@dataclass
class ConversionResult:
    """Hasil konversi NFA ke DFA beserta pemetaan alias state dan status Dead State."""

    dfa: DFA
    state_order: list[str]
    alias_to_subset: dict[str, frozenset[str]]
    subset_to_alias: dict[frozenset[str], str]
    has_dead_state: bool
    dead_state_alias: str | None


@dataclass
class EquivalenceRow:
    """Satu baris perbandingan hasil uji string antara NFA asli dan DFA hasil konversi."""

    input_string: str
    display_string: str
    dfa_path: str
    nfa_accepted: bool
    dfa_accepted: bool
    is_equivalent: bool
    nfa_result: NFASimulationResult
    dfa_result: DFASimulationResult


def _generate_alias(index: int) -> str:
    """Menghasilkan nama alias state DFA secara berurutan: A..Z, lalu D0, D1, ..."""
    if index < 26:
        return chr(ord("A") + index)
    return f"D{index - 26}"


def convert_nfa_to_dfa(nfa: NFA) -> ConversionResult:
    """Mengonversi NFA standar menjadi DFA ekuivalen menggunakan Subset Construction (BFS).

    Langkah utama algoritma:
    1. Inisialisasi state awal DFA S0 = frozenset({q0}).
    2. Lakukan penelusuran Breadth-First Search (BFS) dengan antrean deque sehingga
       hanya reachable states (state yang dapat dijangkau) yang dibentuk.
    3. Untuk setiap state gabungan S dan setiap simbol c dalam sorted(Sigma), hitung
       T = frozenset(union(delta_NFA(s, c) untuk s in S)). Jika kosong, T = frozenset() (Dead State).
    4. Ketika Dead State (frozenset()) masuk antrean, langkah 3 secara otomatis membentuk
       transisi loop delta_DFA(∅, c) = ∅ untuk semua simbol c ∈ Σ sehingga DFA lengkap (total).
    5. Tetapkan final state DFA: F_DFA = {S ∈ Q_DFA | S ∩ F_NFA ≠ ∅}.
    6. Berikan alias alfabetis (A, B, C, ...) sesuai urutan pertama kali ditemukan oleh BFS.
    """
    validation_errors = validate_nfa(nfa)
    if validation_errors:
        raise ValueError("NFA tidak valid:\n- " + "\n- ".join(validation_errors))

    sorted_alphabet = sorted(nfa.alphabet)

    # Langkah 1 & 2: Inisialisasi state awal DFA dan struktur BFS
    start_subset: frozenset[str] = frozenset({nfa.start_state})
    queue: deque[frozenset[str]] = deque([start_subset])
    visited: set[frozenset[str]] = {start_subset}
    ordered_subsets: list[frozenset[str]] = [start_subset]
    subset_transitions: dict[tuple[frozenset[str], str], frozenset[str]] = {}

    # Langkah 3 & 4: Penelusuran BFS untuk membentuk semua reachable subset states.
    # Catatan Dead State: jika T == frozenset() muncul lalu masuk antrean, saat gilirannya
    # diproses iterasi "for state in current_subset" tidak berjalan, sehingga hasil union-nya
    # tetap frozenset() untuk setiap simbol c (loop delta_DFA(∅, c) = ∅ terbentuk otomatis).
    while queue:
        current_subset = queue.popleft()
        for symbol in sorted_alphabet:
            next_states: set[str] = set()
            for state in current_subset:
                next_states.update(nfa.transitions.get((state, symbol), set()))
            target_subset = frozenset(next_states)

            subset_transitions[(current_subset, symbol)] = target_subset
            if target_subset not in visited:
                visited.add(target_subset)
                ordered_subsets.append(target_subset)
                queue.append(target_subset)

    # Langkah 6: Pemetaan himpunan state ke nama alias alfabetis berdasarkan urutan penemuan BFS
    subset_to_alias: dict[frozenset[str], str] = {}
    alias_to_subset: dict[str, frozenset[str]] = {}
    state_order: list[str] = []

    for idx, subset in enumerate(ordered_subsets):
        alias = _generate_alias(idx)
        subset_to_alias[subset] = alias
        alias_to_subset[alias] = subset
        state_order.append(alias)

    # Langkah 5: Bentuk komponen 5-tuple DFA hasil konversi
    dfa_transitions: dict[tuple[str, str], str] = {
        (subset_to_alias[src], sym): subset_to_alias[dst]
        for (src, sym), dst in subset_transitions.items()
    }
    dfa_final_states: set[str] = {
        alias
        for alias, subset in alias_to_subset.items()
        if subset & nfa.final_states
    }

    dfa = DFA(
        states=set(state_order),
        alphabet=set(nfa.alphabet),
        transitions=dfa_transitions,
        start_state=subset_to_alias[start_subset],
        final_states=dfa_final_states,
    )

    empty_subset: frozenset[str] = frozenset()
    dead_state_alias = subset_to_alias.get(empty_subset)

    return ConversionResult(
        dfa=dfa,
        state_order=state_order,
        alias_to_subset=alias_to_subset,
        subset_to_alias=subset_to_alias,
        has_dead_state=dead_state_alias is not None,
        dead_state_alias=dead_state_alias,
    )


def check_equivalence(nfa: NFA, dfa: DFA, input_string: str) -> EquivalenceRow:
    """Membandingkan hasil penerimaan satu string uji pada NFA asli dan DFA hasil konversi."""
    nfa_res = simulate_nfa(nfa, input_string)
    dfa_res = simulate_dfa(dfa, input_string)

    path_str = " -> ".join(dfa_res.path)
    if dfa_res.invalid_symbol is not None:
        path_str = f"{path_str} (simbol '{dfa_res.invalid_symbol}' ∉ Σ)"

    return EquivalenceRow(
        input_string=input_string,
        display_string=format_string_display(input_string),
        dfa_path=path_str,
        nfa_accepted=nfa_res.accepted,
        dfa_accepted=dfa_res.accepted,
        is_equivalent=(nfa_res.accepted == dfa_res.accepted),
        nfa_result=nfa_res,
        dfa_result=dfa_res,
    )


def parse_batch_strings(raw_text: str) -> list[str]:
    """Mem-parsing daftar string uji batch (satu string per baris) sesuai aturan FR-04.

    - Token 'ε' atau 'eps' (case-insensitive) diterjemahkan menjadi string kosong ''.
    - Baris yang benar-benar kosong atau hanya spasi diabaikan.
    """
    result: list[str] = []
    for line in raw_text.splitlines():
        stripped = line.strip()
        if not stripped:
            continue
        if stripped == "ε" or stripped.lower() == "eps":
            result.append("")
        else:
            result.append(stripped)
    return result


def check_equivalence_batch(
    nfa: NFA, dfa: DFA, test_strings: list[str]
) -> list[EquivalenceRow]:
    """Menjalankan Uji Ekuivalensi untuk sekumpulan string uji sekaligus."""
    return [check_equivalence(nfa, dfa, text) for text in test_strings]

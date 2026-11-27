"""Preset studi kasus bawaan dari materi perkuliahan TBO Bab 4 dan Bab 6-7."""

from __future__ import annotations

from dataclasses import dataclass

from core.models import DFA, NFA


@dataclass(frozen=True)
class PresetTestCase:
    """Satu kasus uji bawaan untuk memverifikasi preset secara langsung di UI atau unit test."""

    input_string: str
    expected_accepted: bool
    note: str


@dataclass(frozen=True)
class DFAPreset:
    """Definisi lengkap preset DFA beserta metadata perkuliahan dan kasus uji."""

    key: str
    name: str
    reference: str
    description: str
    automaton: DFA
    sample_tests: tuple[PresetTestCase, ...]


@dataclass(frozen=True)
class NFAPreset:
    """Definisi lengkap preset NFA beserta metadata perkuliahan, catatan slide, dan kasus uji."""

    key: str
    name: str
    reference: str
    description: str
    automaton: NFA
    sample_tests: tuple[PresetTestCase, ...]
    slide_note: str


def get_dfa_presets() -> dict[str, DFAPreset]:
    """Mengembalikan seluruh preset DFA yang mengacu pada materi Bab 4 dan Bab 4-Lanjutan."""
    dfa_1 = DFA(
        states={"q0", "q1", "q2", "q3"},
        alphabet={"0", "1"},
        transitions={
            ("q0", "0"): "q1",
            ("q0", "1"): "q0",
            ("q1", "0"): "q2",
            ("q1", "1"): "q0",
            ("q2", "0"): "q2",
            ("q2", "1"): "q3",
            ("q3", "0"): "q3",
            ("q3", "1"): "q3",
        },
        start_state="q0",
        final_states={"q3"},
    )

    dfa_2 = DFA(
        states={"r0", "r1", "r2"},
        alphabet={"0", "1"},
        transitions={
            ("r0", "0"): "r0",
            ("r0", "1"): "r1",
            ("r1", "0"): "r2",
            ("r1", "1"): "r0",
            ("r2", "0"): "r1",
            ("r2", "1"): "r2",
        },
        start_state="r0",
        final_states={"r0"},
    )

    return {
        "DFA-1": DFAPreset(
            key="DFA-1",
            name="DFA-1: String Biner yang Mengandung '001'",
            reference="Bab 4-Lanjutan, Contoh 2",
            description=(
                "Menerima semua string biner atas alfabet {0, 1} yang memuat substring '001'."
            ),
            automaton=dfa_1,
            sample_tests=(
                PresetTestCase("111001", True, "Mengandung substring '001'"),
                PresetTestCase("0101", False, "Tidak mengandung '001'"),
                PresetTestCase("", False, "String kosong ε (q0 bukan final state)"),
            ),
        ),
        "DFA-2": DFAPreset(
            key="DFA-2",
            name="DFA-2: Bilangan Biner Habis Dibagi 3",
            reference="Bab 4",
            description=(
                "Menerima string biner yang nilai desimalnya habis dibagi 3 "
                "(state r0, r1, r2 merepresentasikan sisa pembagian 0, 1, 2)."
            ),
            automaton=dfa_2,
            sample_tests=(
                PresetTestCase("110", True, "6 desimal, habis dibagi 3"),
                PresetTestCase("101", False, "5 desimal, sisa 2"),
                PresetTestCase("", True, "String kosong ε diterima karena r0 ∈ F"),
            ),
        ),
    }


def get_nfa_presets() -> dict[str, NFAPreset]:
    """Mengembalikan seluruh preset NFA untuk simulasi NFA dan konversi NFA ke DFA (Bab 6-7)."""
    nfa_1 = NFA(
        states={"q0", "q1", "q2"},
        alphabet={"0", "1"},
        transitions={
            ("q0", "0"): {"q0", "q1"},
            ("q0", "1"): set(),
            ("q1", "0"): set(),
            ("q1", "1"): {"q1", "q2"},
            ("q2", "0"): {"q2"},
            ("q2", "1"): {"q2"},
        },
        start_state="q0",
        final_states={"q2"},
    )

    nfa_2 = NFA(
        states={"p0", "p1", "p2"},
        alphabet={"a", "b"},
        transitions={
            ("p0", "a"): {"p0", "p1"},
            ("p0", "b"): set(),
            ("p1", "a"): set(),
            ("p1", "b"): {"p2"},
            ("p2", "a"): {"p2"},
            ("p2", "b"): {"p2"},
        },
        start_state="p0",
        final_states={"p2"},
    )

    return {
        "NFA-1": NFAPreset(
            key="NFA-1",
            name="NFA-1: Contoh Utama Konversi NFA ke DFA",
            reference="Bab 6-7, Slide 7-13",
            description=(
                "Studi kasus utama konversi NFA ke DFA atas alfabet {0, 1} yang menghasilkan "
                "5 state DFA (termasuk 1 Dead State ∅)."
            ),
            automaton=nfa_1,
            sample_tests=(
                PresetTestCase("0", False, "Berakhir di {q0, q1}, bukan final"),
                PresetTestCase("01", True, "Mencapai q2 ∈ F"),
                PresetTestCase("011", True, "Tetap mencapai q2 ∈ F"),
                PresetTestCase("1", False, "Langsung jalur buntu ∅"),
                PresetTestCase("001", True, "Mencapai {q1, q2}, memuat q2 ∈ F"),
                PresetTestCase("", False, "String kosong ε (q0 bukan final)"),
            ),
            slide_note=(
                "Catatan padanan alias dengan slide kuliah (Bab 6-7): urutan BFS program "
                "memberi nama C = ∅ dan D = {q1, q2}, sedangkan slide menamai C = {q1, q2} "
                "dan D = ∅. Kedua DFA identik secara struktur (isomorfik) dan menerima bahasa yang sama."
            ),
        ),
        "NFA-2": NFAPreset(
            key="NFA-2",
            name="NFA-2: Latihan Mandiri Konversi NFA ke DFA",
            reference="Bab 6-7, Slide 15-16",
            description=(
                "Latihan mandiri konversi NFA ke DFA atas alfabet {a, b} yang menghasilkan "
                "4 state DFA (termasuk 1 Dead State ∅)."
            ),
            automaton=nfa_2,
            sample_tests=(
                PresetTestCase("ab", True, "Mencapai p2 ∈ F"),
                PresetTestCase("abb", True, "Tetap berada di p2 ∈ F"),
                PresetTestCase("ba", False, "Langsung jalur buntu ∅ pada simbol 'b'"),
                PresetTestCase("", False, "String kosong ε (p0 bukan final)"),
            ),
            slide_note=(
                "Catatan padanan alias dengan slide kuliah (Bab 6-7): urutan BFS program "
                "memberi nama C = ∅ dan D = {p2}, sedangkan slide menamai C = {p2} "
                "dan D = ∅. Kedua DFA identik secara struktur (isomorfik) dan menerima bahasa yang sama."
            ),
        ),
    }

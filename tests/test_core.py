"""Unit test untuk memverifikasi modul core dan seluruh preset studi kasus §7 PRD."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

# Pastikan root proyek berada di sys.path agar bisa dijalankan dengan pytest maupun python langsung
PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from core.converter import (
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
    parse_alphabet_input,
    parse_states_input,
    parse_transition_targets,
    validate_common_tuple,
)
from core.nfa import simulate_nfa, validate_nfa
from utils.presets import get_dfa_presets, get_nfa_presets
from utils.visualizer import build_conversion_labels, build_dfa_graph, build_nfa_graph


class TestValidationFR01(unittest.TestCase):
    """Pengujian aturan validasi 5-tuple sesuai FR-01."""

    def test_parse_states_valid_and_duplicates(self) -> None:
        states, errs = parse_states_input("q0, q1, q2")
        self.assertEqual(states, ["q0", "q1", "q2"])
        self.assertEqual(errs, [])

        _, dup_errs = parse_states_input("q0, q1, q0")
        self.assertTrue(any("duplikat" in e.lower() for e in dup_errs))

        _, empty_errs = parse_states_input("   ")
        self.assertTrue(any("tidak boleh kosong" in e.lower() for e in empty_errs))

    def test_parse_alphabet_rules(self) -> None:
        symbols, errs = parse_alphabet_input("0, 1")
        self.assertEqual(symbols, ["0", "1"])
        self.assertEqual(errs, [])

        # Simbol lebih dari 1 karakter harus ditolak
        _, multi_errs = parse_alphabet_input("0, 10, ab")
        self.assertEqual(len(multi_errs), 2)
        self.assertTrue(all("1 karakter" in e for e in multi_errs))

        # Simbol cadangan harus ditolak
        _, reserved_errs = parse_alphabet_input("0, ε, -")
        self.assertEqual(len(reserved_errs), 2)

        # Duplikat simbol harus ditolak
        _, dup_errs = parse_alphabet_input("a, b, a")
        self.assertTrue(any("duplikat" in e.lower() for e in dup_errs))

        # Spasi/kosong di antara koma harus ditolak
        _, space_errs = parse_alphabet_input("0,  , 1")
        self.assertTrue(len(space_errs) >= 1)

    def test_validate_common_tuple_checks(self) -> None:
        errs = validate_common_tuple(
            states={"q0", "q1"},
            alphabet={"0", "1"},
            start_state="q9",
            final_states={"q2"},
        )
        self.assertEqual(len(errs), 2)

        # Simbol multi-karakter atau karakter cadangan pada objek langsung
        errs_sym = validate_common_tuple(
            states={"q0"},
            alphabet={"10", "ε", " "},
            start_state="q0",
            final_states=set(),
        )
        self.assertEqual(len(errs_sym), 3)

    def test_parse_transition_targets(self) -> None:
        self.assertEqual(parse_transition_targets(""), [])
        self.assertEqual(parse_transition_targets("-"), [])
        self.assertEqual(parse_transition_targets("∅"), [])
        self.assertEqual(parse_transition_targets("q0, q1"), ["q0", "q1"])


class TestDFAFR02(unittest.TestCase):
    """Pengujian validasi deterministik dan simulasi DFA (FR-02 & Preset §7)."""

    def test_preset_dfa1_contains_001(self) -> None:
        preset = get_dfa_presets()["DFA-1"]
        dfa = preset.automaton
        self.assertEqual(validate_dfa(dfa), [])

        for tc in preset.sample_tests:
            res = simulate_dfa(dfa, tc.input_string)
            self.assertEqual(res.accepted, tc.expected_accepted, tc.note)

        # Verifikasi detail trace untuk "111001"
        res = simulate_dfa(dfa, "111001")
        self.assertEqual(res.path, ["q0", "q0", "q0", "q0", "q1", "q2", "q3"])
        self.assertEqual(len(res.trace), 6)
        self.assertEqual(res.trace[3].transition_expr, "delta(q0, 0)")
        self.assertEqual(res.trace[3].next_state, "q1")

    def test_preset_dfa2_divisible_by_3(self) -> None:
        preset = get_dfa_presets()["DFA-2"]
        dfa = preset.automaton
        self.assertEqual(validate_dfa(dfa), [])

        for tc in preset.sample_tests:
            res = simulate_dfa(dfa, tc.input_string)
            self.assertEqual(res.accepted, tc.expected_accepted, tc.note)

        # Verifikasi tambahan: 0 (0), 3 (11), 9 (1001) diterima; 2 (10), 4 (100) ditolak
        for binary, expected in [("0", True), ("11", True), ("1001", True), ("10", False), ("100", False)]:
            self.assertEqual(simulate_dfa(dfa, binary).accepted, expected)

    def test_dfa_out_of_alphabet_symbol(self) -> None:
        dfa = get_dfa_presets()["DFA-1"].automaton
        res = simulate_dfa(dfa, "0021")
        self.assertFalse(res.accepted)
        self.assertEqual(res.invalid_symbol, "2")
        self.assertEqual(len(res.trace), 2)

    def test_dfa_rejects_incomplete_or_branching_transitions(self) -> None:
        # Transisi kurang (tidak total)
        incomplete = DFA(
            states={"q0", "q1"},
            alphabet={"0", "1"},
            transitions={("q0", "0"): "q1", ("q1", "0"): "q0", ("q1", "1"): "q1"},
            start_state="q0",
            final_states={"q1"},
        )
        errs_inc = validate_dfa(incomplete)
        self.assertTrue(any("total" in e.lower() or "belum didefinisikan" in e.lower() for e in errs_inc))

        # Transisi bercabang
        branching = DFA(
            states={"q0", "q1"},
            alphabet={"0"},
            transitions={("q0", "0"): "q0, q1", ("q1", "0"): "q1"},
            start_state="q0",
            final_states={"q1"},
        )
        errs_branch = validate_dfa(branching)
        self.assertTrue(any("bercabang" in e.lower() for e in errs_branch))

        # Target di luar Q
        bad_target = DFA(
            states={"q0"},
            alphabet={"0"},
            transitions={("q0", "0"): "q99"},
            start_state="q0",
            final_states=set(),
        )
        errs_target = validate_dfa(bad_target)
        self.assertTrue(any("q99" in e for e in errs_target))


class TestNFAFR03(unittest.TestCase):
    """Pengujian simulasi NFA standar (FR-03 & Preset §7)."""

    def test_preset_nfa1_simulation(self) -> None:
        preset = get_nfa_presets()["NFA-1"]
        nfa = preset.automaton
        self.assertEqual(validate_nfa(nfa), [])

        for tc in preset.sample_tests:
            res = simulate_nfa(nfa, tc.input_string)
            self.assertEqual(res.accepted, tc.expected_accepted, tc.note)

        # Jalur buntu pada input "1"
        dead = simulate_nfa(nfa, "1")
        self.assertFalse(dead.accepted)
        self.assertTrue(dead.dead_end)
        self.assertEqual(dead.final_active_states, frozenset())

        # Sorotan state final yang cocok pada "01"
        ok = simulate_nfa(nfa, "01")
        self.assertTrue(ok.accepted)
        self.assertEqual(ok.final_active_states, frozenset({"q1", "q2"}))
        self.assertEqual(ok.matching_final_states, frozenset({"q2"}))

    def test_preset_nfa2_simulation(self) -> None:
        preset = get_nfa_presets()["NFA-2"]
        nfa = preset.automaton
        self.assertEqual(validate_nfa(nfa), [])

        for tc in preset.sample_tests:
            res = simulate_nfa(nfa, tc.input_string)
            self.assertEqual(res.accepted, tc.expected_accepted, tc.note)

        # Jalur buntu langsung pada karakter pertama "ba" harus berhenti di langkah 1
        dead = simulate_nfa(nfa, "ba")
        self.assertFalse(dead.accepted)
        self.assertTrue(dead.dead_end)
        self.assertEqual(len(dead.trace), 1)

    def test_nfa_empty_string_and_invalid_symbol(self) -> None:
        nfa_accepts_eps = NFA(
            states={"s0"},
            alphabet={"a"},
            transitions={("s0", "a"): {"s0"}},
            start_state="s0",
            final_states={"s0"},
        )
        res_eps = simulate_nfa(nfa_accepts_eps, "")
        self.assertTrue(res_eps.accepted)
        self.assertEqual(res_eps.matching_final_states, frozenset({"s0"}))

        res_inv = simulate_nfa(nfa_accepts_eps, "ab")
        self.assertFalse(res_inv.accepted)
        self.assertEqual(res_inv.invalid_symbol, "b")


class TestConverterFR04(unittest.TestCase):
    """Pengujian Subset Construction (BFS), pemetaan alias, Dead State, dan Uji Ekuivalensi."""

    def test_nfa1_conversion_matches_prd_table(self) -> None:
        preset = get_nfa_presets()["NFA-1"]
        conv = convert_nfa_to_dfa(preset.automaton)

        # Validasi bahwa DFA hasil konversi sah secara deterministik
        self.assertEqual(validate_dfa(conv.dfa), [])

        # Urutan BFS & pemetaan alias persis tabel §7 PRD v1.2
        self.assertEqual(conv.state_order, ["A", "B", "C", "D", "E"])
        self.assertEqual(
            conv.alias_to_subset,
            {
                "A": frozenset({"q0"}),
                "B": frozenset({"q0", "q1"}),
                "C": frozenset(),
                "D": frozenset({"q1", "q2"}),
                "E": frozenset({"q2"}),
            },
        )
        self.assertEqual(conv.dfa.start_state, "A")
        self.assertEqual(conv.dfa.final_states, {"D", "E"})
        self.assertTrue(conv.has_dead_state)
        self.assertEqual(conv.dead_state_alias, "C")

        expected_transitions = {
            ("A", "0"): "B",
            ("A", "1"): "C",
            ("B", "0"): "B",
            ("B", "1"): "D",
            ("C", "0"): "C",
            ("C", "1"): "C",
            ("D", "0"): "E",
            ("D", "1"): "D",
            ("E", "0"): "E",
            ("E", "1"): "E",
        }
        self.assertEqual(conv.dfa.transitions, expected_transitions)

        # Uji ekuivalensi seluruh kasus uji preset
        rows = check_equivalence_batch(
            preset.automaton,
            conv.dfa,
            [tc.input_string for tc in preset.sample_tests],
        )
        self.assertTrue(all(r.is_equivalent for r in rows))
        for row, tc in zip(rows, preset.sample_tests):
            self.assertEqual(row.nfa_accepted, tc.expected_accepted)
            self.assertEqual(row.dfa_accepted, tc.expected_accepted)

    def test_nfa2_conversion_matches_prd_table(self) -> None:
        preset = get_nfa_presets()["NFA-2"]
        conv = convert_nfa_to_dfa(preset.automaton)

        self.assertEqual(validate_dfa(conv.dfa), [])
        self.assertEqual(conv.state_order, ["A", "B", "C", "D"])
        self.assertEqual(
            conv.alias_to_subset,
            {
                "A": frozenset({"p0"}),
                "B": frozenset({"p0", "p1"}),
                "C": frozenset(),
                "D": frozenset({"p2"}),
            },
        )
        self.assertEqual(conv.dfa.start_state, "A")
        self.assertEqual(conv.dfa.final_states, {"D"})
        self.assertTrue(conv.has_dead_state)
        self.assertEqual(conv.dead_state_alias, "C")

        expected_transitions = {
            ("A", "a"): "B",
            ("A", "b"): "C",
            ("B", "a"): "B",
            ("B", "b"): "D",
            ("C", "a"): "C",
            ("C", "b"): "C",
            ("D", "a"): "D",
            ("D", "b"): "D",
        }
        self.assertEqual(conv.dfa.transitions, expected_transitions)

        # Uji ekuivalensi untuk semua string biner/ab panjang 0..4
        all_strings = [""]
        for length in range(1, 5):
            for mask in range(1 << length):
                s = "".join("a" if ((mask >> i) & 1) == 0 else "b" for i in range(length))
                all_strings.append(s)

        rows = check_equivalence_batch(preset.automaton, conv.dfa, all_strings)
        self.assertTrue(all(r.is_equivalent for r in rows))

    def test_parse_batch_strings_rules(self) -> None:
        raw = "\n01\n   \nε\neps\nEPS\n001\n\n"
        parsed = parse_batch_strings(raw)
        self.assertEqual(parsed, ["01", "", "", "", "001"])

    def test_single_equivalence_path_format(self) -> None:
        nfa = get_nfa_presets()["NFA-1"].automaton
        conv = convert_nfa_to_dfa(nfa)
        row = check_equivalence(nfa, conv.dfa, "01")
        self.assertEqual(row.dfa_path, "A -> B -> D")
        self.assertTrue(row.nfa_accepted)
        self.assertTrue(row.dfa_accepted)
        self.assertTrue(row.is_equivalent)

    def test_conversion_without_dead_state(self) -> None:
        # NFA yang semua transisinya non-kosong tidak memunculkan Dead State
        nfa = NFA(
            states={"q0", "q1"},
            alphabet={"0", "1"},
            transitions={
                ("q0", "0"): {"q0", "q1"},
                ("q0", "1"): {"q0"},
                ("q1", "0"): {"q1"},
                ("q1", "1"): {"q0"},
            },
            start_state="q0",
            final_states={"q1"},
        )
        conv = convert_nfa_to_dfa(nfa)
        self.assertFalse(conv.has_dead_state)
        self.assertIsNone(conv.dead_state_alias)
        self.assertEqual(validate_dfa(conv.dfa), [])

    def test_alias_naming_beyond_26_states(self) -> None:
        # NFA dengan 5 state (bisa menghasilkan 2^5 = 32 subset) -> menguji alias D0..D5
        # Mesin standar: menerima string dengan '1' di posisi ke-5 dari belakang
        nfa = NFA(
            states={"q0", "q1", "q2", "q3", "q4", "q5"},
            alphabet={"0", "1"},
            transitions={
                ("q0", "0"): {"q0"},
                ("q0", "1"): {"q0", "q1"},
                ("q1", "0"): {"q2"},
                ("q1", "1"): {"q2"},
                ("q2", "0"): {"q3"},
                ("q2", "1"): {"q3"},
                ("q3", "0"): {"q4"},
                ("q3", "1"): {"q4"},
                ("q4", "0"): {"q5"},
                ("q4", "1"): {"q5"},
            },
            start_state="q0",
            final_states={"q5"},
        )
        conv = convert_nfa_to_dfa(nfa)
        self.assertEqual(len(conv.state_order), 32)
        self.assertEqual(conv.state_order[0], "A")
        self.assertEqual(conv.state_order[25], "Z")
        self.assertEqual(conv.state_order[26], "D0")
        self.assertEqual(conv.state_order[31], "D5")
        self.assertEqual(validate_dfa(conv.dfa), [])

    def test_format_state_set_empty(self) -> None:
        self.assertEqual(format_state_set(set()), "∅")
        self.assertEqual(format_state_set(frozenset({"q1", "q0"})), "{q0, q1}")


class TestVisualizerFR05(unittest.TestCase):
    """Pengujian generator diagram Graphviz DOT (FR-05)."""

    def test_dfa_graph_conventions_and_parallel_edge_merge(self) -> None:
        dfa = get_dfa_presets()["DFA-1"].automaton
        dot = build_dfa_graph(dfa)
        source = dot.source

        self.assertIn("rankdir=LR", source)
        self.assertIn("shape=none", source)
        self.assertIn("shape=doublecircle", source)
        self.assertIn("shape=circle", source)
        # Transisi paralel q3 -> q3 pada simbol 0 dan 1 digabung menjadi "0, 1"
        self.assertIn("0, 1", source)

    def test_nfa_and_conversion_graph_labels(self) -> None:
        nfa = get_nfa_presets()["NFA-1"].automaton
        nfa_dot = build_nfa_graph(nfa)
        self.assertIn("rankdir=LR", nfa_dot.source)
        self.assertIn("0, 1", nfa_dot.source)  # q2 -> q2 pada 0 dan 1

        conv = convert_nfa_to_dfa(nfa)
        labels_short = build_conversion_labels(conv, "short")
        labels_combined = build_conversion_labels(conv, "combined")
        self.assertEqual(labels_short["C"], "C")
        self.assertEqual(labels_combined["C"], r"C:\n∅")
        self.assertEqual(labels_combined["B"], r"B:\n{q0, q1}")

        dfa_dot = build_dfa_graph(
            conv.dfa,
            state_order=conv.state_order,
            custom_labels=labels_combined,
            dead_state=conv.dead_state_alias,
        )
        self.assertIn(r'label="B:\n{q0, q1}"', dfa_dot.source)

    def test_graph_active_path_and_state_highlighting(self) -> None:
        dfa = get_dfa_presets()["DFA-1"].automaton
        res_dfa = simulate_dfa(dfa, "111001")
        dot_dfa = build_dfa_graph(dfa, active_path=res_dfa.path, accepted=res_dfa.accepted)
        self.assertIn("#15803D", dot_dfa.source)
        self.assertIn("#0F4C5C", dot_dfa.source)

        nfa = get_nfa_presets()["NFA-1"].automaton
        res_nfa = simulate_nfa(nfa, "01")
        dot_nfa = build_nfa_graph(
            nfa,
            active_states=res_nfa.final_active_states,
            matching_final_states=res_nfa.matching_final_states,
        )
        self.assertIn("#15803D", dot_nfa.source)
        self.assertIn("#0F4C5C", dot_nfa.source)

        # Verifikasi palet dark mode untuk DFA & NFA
        dot_dfa_dark = build_dfa_graph(
            dfa, active_path=res_dfa.path, accepted=res_dfa.accepted, theme="dark"
        )
        self.assertIn("#2DD4BF", dot_dfa_dark.source)
        self.assertIn("#4ADE80", dot_dfa_dark.source)

        dot_nfa_dark = build_nfa_graph(
            nfa,
            active_states=res_nfa.final_active_states,
            matching_final_states=res_nfa.matching_final_states,
            theme="dark",
        )
        self.assertIn("#2DD4BF", dot_nfa_dark.source)
        self.assertIn("#4ADE80", dot_nfa_dark.source)


if __name__ == "__main__":
    unittest.main()

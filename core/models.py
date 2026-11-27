"""Struktur data dan validasi umum 5-tuple otomata M = (Q, Sigma, delta, q0, F)."""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Iterable

# Karakter cadangan yang dilarang menjadi simbol alfabet Sigma (FR-01)
RESERVED_SYMBOLS: frozenset[str] = frozenset({"ε", "-", ",", " "})

# Nama state terlarang agar tidak bentrok dengan notasi himpunan kosong atau pemisah
RESERVED_STATE_NAMES: frozenset[str] = frozenset({"-", "∅", "ε"})


@dataclass
class DFA:
    """Representasi formal Deterministic Finite Automata: M = (Q, Sigma, delta, q0, F).

    Fungsi transisi DFA bersifat total dan deterministik:
    delta : Q x Sigma -> Q
    """

    states: set[str]
    alphabet: set[str]
    transitions: dict[tuple[str, str], str]
    start_state: str
    final_states: set[str] = field(default_factory=set)


@dataclass
class NFA:
    """Representasi formal Nondeterministic Finite Automata standar: M = (Q, Sigma, delta, q0, F).

    Fungsi transisi NFA memetakan setiap pasangan (state, simbol) ke himpunan bagian dari Q:
    delta : Q x Sigma -> P(Q)
    """

    states: set[str]
    alphabet: set[str]
    transitions: dict[tuple[str, str], set[str]]
    start_state: str
    final_states: set[str] = field(default_factory=set)


def natural_sort_key(text: str) -> list[int | str]:
    """Menghasilkan kunci pengurutan alami agar q2 muncul sebelum q10."""
    parts = re.split(r"(\d+)", text)
    return [int(part) if part.isdigit() else part.lower() for part in parts]


def sorted_states(states: Iterable[str]) -> list[str]:
    """Mengurutkan daftar nama state secara konsisten dan mudah dibaca."""
    return sorted(states, key=natural_sort_key)


def format_state_set(states: set[str] | frozenset[str]) -> str:
    """Memformat himpunan state ke notasi matematika TBO, misalnya '{q0, q1}' atau '∅'."""
    if not states:
        return "∅"
    return "{" + ", ".join(sorted_states(states)) + "}"


def format_symbol_set(alphabet: set[str] | frozenset[str]) -> str:
    """Memformat himpunan alfabet Sigma ke notasi matematika, misalnya '{0, 1}'."""
    if not alphabet:
        return "∅"
    return "{" + ", ".join(sorted(alphabet)) + "}"


def format_string_display(input_string: str) -> str:
    """Menampilkan string kosong sebagai simbol epsilon 'ε' untuk keterbacaan UI."""
    return "ε" if input_string == "" else input_string


def parse_states_input(raw: str) -> tuple[list[str], list[str]]:
    """Mem-parsing input teks daftar state Q yang dipisahkan koma beserta validasi duplikat.

    Mengembalikan tuple (daftar_state_berurutan, daftar_pesan_kesalahan).
    """
    errors: list[str] = []
    if not raw or not raw.strip():
        return [], ["Himpunan state Q tidak boleh kosong."]

    parsed: list[str] = []
    seen: set[str] = set()

    for token in raw.split(","):
        state = token.strip()
        if not state:
            errors.append("Terdapat nama state kosong di antara tanda koma pada input Q.")
            continue
        if any(ch.isspace() for ch in state):
            errors.append(f"Nama state '{state}' tidak boleh mengandung spasi.")
            continue
        if state in RESERVED_STATE_NAMES:
            errors.append(f"Nama state '{state}' merupakan simbol cadangan dan tidak dapat digunakan.")
            continue
        if state in seen:
            errors.append(f"Nama state '{state}' duplikat. Setiap state pada Q harus unik.")
            continue
        seen.add(state)
        parsed.append(state)

    if not parsed and not errors:
        errors.append("Himpunan state Q tidak boleh kosong.")

    return parsed, errors


def parse_alphabet_input(raw: str) -> tuple[list[str], list[str]]:
    """Mem-parsing input teks alfabet Sigma yang dipisahkan koma beserta validasi FR-01.

    Aturan validasi:
    - Tidak boleh kosong dan tidak boleh duplikat.
    - Setiap simbol wajib tepat 1 karakter.
    - Tidak boleh berupa karakter cadangan (ε, -, ,, spasi).
    """
    errors: list[str] = []
    if not raw or not raw.strip():
        return [], ["Alfabet input Σ tidak boleh kosong."]

    parsed: list[str] = []
    seen: set[str] = set()

    for token in raw.split(","):
        symbol = token.strip()
        if not symbol:
            errors.append("Simbol alfabet tidak boleh kosong atau berupa spasi.")
            continue
        if len(symbol) != 1:
            errors.append(
                f"Simbol '{symbol}' tidak valid: setiap simbol pada Σ wajib tepat 1 karakter."
            )
            continue
        if symbol in RESERVED_SYMBOLS or symbol.isspace():
            errors.append(
                f"Simbol '{symbol}' merupakan karakter cadangan (ε, -, ,, spasi) dan tidak boleh dipakai dalam Σ."
            )
            continue
        if symbol in seen:
            errors.append(f"Simbol '{symbol}' duplikat. Setiap simbol pada Σ harus unik.")
            continue
        seen.add(symbol)
        parsed.append(symbol)

    if not parsed and not errors:
        errors.append("Alfabet input Σ tidak boleh kosong.")

    return parsed, errors


def parse_transition_targets(cell_value: str | None) -> list[str]:
    """Mem-parsing isi sel tabel transisi menjadi daftar nama state tujuan.

    Sel kosong, '-', atau '∅' diinterpretasikan sebagai himpunan kosong [].
    """
    if cell_value is None:
        return []
    text = str(cell_value).strip()
    if not text or text in {"-", "∅"}:
        return []
    return [part.strip() for part in text.split(",") if part.strip()]


def validate_common_tuple(
    states: set[str],
    alphabet: set[str],
    start_state: str,
    final_states: set[str],
) -> list[str]:
    """Memvalidasi aturan umum 4 komponen dasar (Q, Sigma, q0, F) untuk DFA dan NFA.

    Mengembalikan daftar pesan kesalahan berbahasa Indonesia (kosong jika valid).
    """
    errors: list[str] = []

    if not states:
        errors.append("Himpunan state Q tidak boleh kosong.")
    else:
        for state in sorted_states(states):
            if not state or not state.strip():
                errors.append("Terdapat nama state kosong di dalam Q.")
            elif "," in state or any(ch.isspace() for ch in state):
                errors.append(f"Nama state '{state}' tidak boleh mengandung koma atau spasi.")
            elif state in RESERVED_STATE_NAMES:
                errors.append(f"Nama state '{state}' merupakan simbol cadangan.")

    if not alphabet:
        errors.append("Alfabet input Σ tidak boleh kosong.")
    else:
        for symbol in sorted(alphabet):
            if len(symbol) != 1:
                errors.append(
                    f"Simbol '{symbol}' pada Σ wajib tepat 1 karakter."
                )
            elif symbol in RESERVED_SYMBOLS or symbol.isspace():
                errors.append(
                    f"Simbol '{symbol}' merupakan karakter cadangan dan tidak boleh dipakai dalam Σ."
                )

    if not start_state:
        errors.append("State awal q0 belum dipilih.")
    elif states and start_state not in states:
        errors.append(f"State awal '{start_state}' harus merupakan anggota himpunan state Q.")

    invalid_finals = final_states - states
    if invalid_finals:
        errors.append(
            f"Final state {format_state_set(invalid_finals)} tidak termasuk dalam himpunan state Q."
        )

    return errors

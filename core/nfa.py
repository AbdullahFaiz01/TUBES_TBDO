"""Validasi dan simulasi string untuk NFA standar tanpa transisi epsilon (FR-03)."""

from __future__ import annotations

from dataclasses import dataclass

from core.models import (
    NFA,
    format_state_set,
    format_symbol_set,
    sorted_states,
    validate_common_tuple,
)


@dataclass
class NFAStep:
    """Satu langkah evolusi himpunan state aktif pada simulasi NFA."""

    step: int
    current_states: frozenset[str]
    symbol: str
    next_states: frozenset[str]
    is_dead_end: bool


@dataclass
class NFASimulationResult:
    """Hasil lengkap simulasi string w pada sebuah NFA standar."""

    input_string: str
    accepted: bool
    reason: str
    final_active_states: frozenset[str]
    matching_final_states: frozenset[str]
    trace: list[NFAStep]
    dead_end: bool = False
    invalid_symbol: str | None = None


def validate_nfa(nfa: NFA) -> list[str]:
    """Memvalidasi 5-tuple NFA standar.

    Pada NFA, transisi delta(q, c) boleh kosong (∅) atau memiliki lebih dari satu state tujuan,
    namun seluruh state asal, simbol, dan state tujuan harus terdefinisi pada Q dan Sigma.
    """
    errors = validate_common_tuple(
        nfa.states, nfa.alphabet, nfa.start_state, nfa.final_states
    )

    for (state, symbol), targets in nfa.transitions.items():
        if nfa.states and state not in nfa.states:
            errors.append(
                f"State asal '{state}' pada transisi δ({state}, {symbol}) tidak ada di Q."
            )
        if nfa.alphabet and symbol not in nfa.alphabet:
            errors.append(
                f"Simbol '{symbol}' pada transisi δ({state}, {symbol}) tidak ada di Σ."
            )
        invalid_targets = set(targets) - nfa.states
        if invalid_targets and nfa.states:
            errors.append(
                f"State tujuan {format_state_set(invalid_targets)} pada δ({state}, {symbol}) "
                "tidak termasuk dalam himpunan state Q."
            )

    return errors


def simulate_nfa(nfa: NFA, input_string: str) -> NFASimulationResult:
    """Mensimulasikan pemrosesan string w pada NFA dengan pelacakan himpunan state aktif.

    Pada setiap simbol c, himpunan state aktif berikutnya dihitung melalui operasi union:
        S_next = union(delta(s, c) untuk setiap s dalam S_active)
    """
    validation_errors = validate_nfa(nfa)
    if validation_errors:
        raise ValueError("NFA tidak valid:\n- " + "\n- ".join(validation_errors))

    # Inisialisasi himpunan state aktif hanya berisi state awal {q0}
    active_states: set[str] = {nfa.start_state}
    trace: list[NFAStep] = []

    # Kasus khusus string kosong (epsilon): cek langsung apakah {q0} ∩ F != ∅
    if input_string == "":
        matched = frozenset(active_states & nfa.final_states)
        accepted = bool(matched)
        if accepted:
            reason = (
                f"String kosong (ε) diterima karena {{{nfa.start_state}}} ∩ F = "
                f"{format_state_set(matched)} ≠ ∅."
            )
        else:
            reason = (
                f"String kosong (ε) ditolak karena {{{nfa.start_state}}} ∩ F = ∅ "
                f"(F = {format_state_set(nfa.final_states)})."
            )
        return NFASimulationResult(
            input_string=input_string,
            accepted=accepted,
            reason=reason,
            final_active_states=frozenset(active_states),
            matching_final_states=matched,
            trace=trace,
        )

    for step_idx, symbol in enumerate(input_string, start=1):
        if symbol not in nfa.alphabet:
            reason = (
                f"Ditolak pada langkah {step_idx}: simbol '{symbol}' tidak berada dalam "
                f"alfabet Σ = {format_symbol_set(nfa.alphabet)}."
            )
            return NFASimulationResult(
                input_string=input_string,
                accepted=False,
                reason=reason,
                final_active_states=frozenset(active_states),
                matching_final_states=frozenset(),
                trace=trace,
                invalid_symbol=symbol,
            )

        # Operasi gabungan (set union) seluruh transisi dari setiap state yang sedang aktif
        next_states: set[str] = set()
        for state in active_states:
            next_states.update(nfa.transitions.get((state, symbol), set()))

        is_dead_end = len(next_states) == 0
        trace.append(
            NFAStep(
                step=step_idx,
                current_states=frozenset(active_states),
                symbol=symbol,
                next_states=frozenset(next_states),
                is_dead_end=is_dead_end,
            )
        )
        active_states = next_states

        # Jika tidak ada transisi yang bisa diambil, jalur buntu (∅) dan simulasi berhenti
        if is_dead_end:
            reason = (
                f"Ditolak pada langkah {step_idx} (saat membaca '{symbol}'): "
                "himpunan state aktif menjadi kosong (∅ / jalur buntu), "
                "sehingga tidak ada jalur yang dapat dilanjutkan."
            )
            return NFASimulationResult(
                input_string=input_string,
                accepted=False,
                reason=reason,
                final_active_states=frozenset(),
                matching_final_states=frozenset(),
                trace=trace,
                dead_end=True,
            )

    # Keputusan NFA: diterima jika dan hanya jika minimal satu state aktif termasuk anggota F
    matched = frozenset(active_states & nfa.final_states)
    accepted = bool(matched)
    if accepted:
        matched_list = ", ".join(sorted_states(matched))
        reason = (
            f"Diterima karena S_active ∩ F = {format_state_set(matched)} ≠ ∅ "
            f"(state final yang tercapai: {matched_list})."
        )
    else:
        reason = (
            f"Ditolak karena tidak ada state aktif pada {format_state_set(active_states)} "
            f"yang termasuk final state F = {format_state_set(nfa.final_states)}."
        )

    return NFASimulationResult(
        input_string=input_string,
        accepted=accepted,
        reason=reason,
        final_active_states=frozenset(active_states),
        matching_final_states=matched,
        trace=trace,
    )

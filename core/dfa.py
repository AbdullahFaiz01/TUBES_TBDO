"""Validasi sifat deterministik dan simulasi string untuk DFA (FR-02)."""

from __future__ import annotations

from dataclasses import dataclass

from core.models import (
    DFA,
    format_state_set,
    format_symbol_set,
    sorted_states,
    validate_common_tuple,
)


@dataclass
class DFAStep:
    """Satu langkah penelusuran simulasi DFA untuk tabel trace (Bab 4)."""

    step: int
    current_state: str
    symbol: str
    transition_expr: str
    next_state: str


@dataclass
class DFASimulationResult:
    """Hasil lengkap simulasi string w pada sebuah DFA."""

    input_string: str
    accepted: bool
    reason: str
    path: list[str]
    trace: list[DFAStep]
    final_state: str | None
    invalid_symbol: str | None = None


def validate_dfa(
    dfa: DFA,
    raw_targets: dict[tuple[str, str], list[str]] | None = None,
) -> list[str]:
    """Memvalidasi bahwa mesin memenuhi definisi DFA yang sah (fungsi transisi total dan tunggal).

    Parameter:
        dfa: Objek DFA yang akan diperiksa.
        raw_targets: Opsional, pemetaan (state, simbol) -> daftar target mentah dari input UI
            untuk mendeteksi transisi bercabang (lebih dari satu state tujuan).

    Mengembalikan daftar pesan kesalahan (kosong jika DFA valid).
    """
    errors = validate_common_tuple(
        dfa.states, dfa.alphabet, dfa.start_state, dfa.final_states
    )

    # Pastikan seluruh kunci transisi merujuk pada Q dan Sigma yang sah
    for state, symbol in dfa.transitions:
        if dfa.states and state not in dfa.states:
            errors.append(
                f"State asal '{state}' pada transisi δ({state}, {symbol}) tidak ada di Q."
            )
        if dfa.alphabet and symbol not in dfa.alphabet:
            errors.append(
                f"Simbol '{symbol}' pada transisi δ({state}, {symbol}) tidak ada di Σ."
            )

    if not dfa.states or not dfa.alphabet:
        return errors

    # Periksa sifat fungsi total dan deterministik: setiap (q, c) wajib punya tepat 1 tujuan
    for state in sorted_states(dfa.states):
        for symbol in sorted(dfa.alphabet):
            key = (state, symbol)

            # Deteksi percabangan jika data mentah dari tabel UI disediakan
            if raw_targets is not None and key in raw_targets:
                targets = raw_targets[key]
                if len(targets) > 1:
                    errors.append(
                        f"Transisi δ({state}, {symbol}) bercabang ke {targets}. "
                        "Mesin bukan DFA yang valid karena setiap pasangan (state, simbol) "
                        "harus memiliki tepat satu state tujuan."
                    )
                    continue

            if key not in dfa.transitions:
                errors.append(
                    f"Transisi δ({state}, {symbol}) belum didefinisikan (kosong). "
                    "Mesin bukan DFA yang valid karena fungsi transisi harus total."
                )
                continue

            target = dfa.transitions[key]
            if isinstance(target, (set, list, tuple)):
                errors.append(
                    f"Transisi δ({state}, {symbol}) memiliki lebih dari satu tujuan ({target}). "
                    "Mesin bukan DFA yang valid."
                )
                continue

            target_text = str(target).strip()
            if not target_text or target_text in {"-", "∅"}:
                errors.append(
                    f"Transisi δ({state}, {symbol}) kosong. "
                    "Mesin bukan DFA yang valid karena fungsi transisi harus total."
                )
                continue

            if "," in target_text:
                errors.append(
                    f"Transisi δ({state}, {symbol}) = '{target_text}' bercabang. "
                    "Mesin bukan DFA yang valid karena hanya boleh menuju tepat satu state."
                )
                continue

            if target_text not in dfa.states:
                errors.append(
                    f"State tujuan '{target_text}' pada δ({state}, {symbol}) "
                    "tidak termasuk dalam himpunan state Q."
                )

    return errors


def simulate_dfa(dfa: DFA, input_string: str) -> DFASimulationResult:
    """Mensimulasikan pemrosesan string w pada DFA menggunakan fungsi transisi diperluas delta*.

    Mendukung string kosong (ε), deteksi simbol di luar alfabet Σ, dan mencatat
    setiap langkah perpindahan state untuk ditampilkan sebagai tabel trace.
    """
    validation_errors = validate_dfa(dfa)
    if validation_errors:
        raise ValueError("DFA tidak valid:\n- " + "\n- ".join(validation_errors))

    current_state = dfa.start_state
    path: list[str] = [current_state]
    trace: list[DFAStep] = []

    # Kasus khusus string kosong (epsilon): tidak membaca simbol, langsung cek q0 ∈ F
    if input_string == "":
        accepted = current_state in dfa.final_states
        if accepted:
            reason = (
                f"String kosong (ε) diterima karena state awal '{current_state}' "
                f"merupakan anggota final state F = {format_state_set(dfa.final_states)}."
            )
        else:
            reason = (
                f"String kosong (ε) ditolak karena state awal '{current_state}' "
                f"bukan anggota final state F = {format_state_set(dfa.final_states)}."
            )
        return DFASimulationResult(
            input_string=input_string,
            accepted=accepted,
            reason=reason,
            path=path,
            trace=trace,
            final_state=current_state,
        )

    # Iterasi membaca karakter demi karakter: current = delta(current, c)
    for step_idx, symbol in enumerate(input_string, start=1):
        if symbol not in dfa.alphabet:
            reason = (
                f"Ditolak pada langkah {step_idx}: simbol '{symbol}' tidak berada dalam "
                f"alfabet Σ = {format_symbol_set(dfa.alphabet)}."
            )
            return DFASimulationResult(
                input_string=input_string,
                accepted=False,
                reason=reason,
                path=path,
                trace=trace,
                final_state=current_state,
                invalid_symbol=symbol,
            )

        next_state = dfa.transitions[(current_state, symbol)]
        trace.append(
            DFAStep(
                step=step_idx,
                current_state=current_state,
                symbol=symbol,
                transition_expr=f"delta({current_state}, {symbol})",
                next_state=next_state,
            )
        )
        current_state = next_state
        path.append(current_state)

    # Keputusan akhir berdasarkan keanggotaan state terakhir pada himpunan final state F
    accepted = current_state in dfa.final_states
    if accepted:
        reason = (
            f"Diterima karena state akhir '{current_state}' merupakan anggota "
            f"final state F = {format_state_set(dfa.final_states)}."
        )
    else:
        reason = (
            f"Ditolak karena state akhir '{current_state}' bukan anggota "
            f"final state F = {format_state_set(dfa.final_states)}."
        )

    return DFASimulationResult(
        input_string=input_string,
        accepted=accepted,
        reason=reason,
        path=path,
        trace=trace,
        final_state=current_state,
    )

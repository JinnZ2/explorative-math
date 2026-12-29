"""EXPERIMENTAL / NOT USABLE: Physical refinement types and BFS finite energy-ledger checker.

EXPERIMENTAL / NOT USABLE NOTICE
Status: EXPERIMENTAL / NOT USABLE until the sky-season test holds (see
`experiments/blood_shapes/sky_season.py` and
`docs/outside/blood_shapes_2026-12-29.md`).
Nothing here is a claim that the Blood programming language works or is safe.
This module borrows three structural shapes from Blood's documentation into
phone-sized, stdlib-only Python:
  1. Refinement types with a strict constructor and a non-throwing .check()
     constructor, extended here to carry physical quantity, SI unit, source
     citation, and physical bound.
  2. Explicit no-default inputs: bath temperature T in Kelvin MUST be stated
     explicitly and > 0, never assumed (never defaulted to 300 K).
  3. Built-in BFS finite model checking over a finite state machine that
     returns PROVED / BOUNDED / VIOLATED and the exact shortest counterexample
     action sequence when an invariant breaks.

LANDAUER BOUND SCOPE (READ BEFORE USING)
The Landauer erasure floor (k_B * T * ln(2) joules per bit erased, with
k_B = 1.380649e-23 J/K exact in SI 2019) is a thermodynamic lower bound for
LOGICALLY IRREVERSIBLE BIT ERASURE ONLY (Landauer 1961, IBM J. Res. Dev.
5(3):183-191).

Where the Landauer bound DOES NOT APPLY:
  - Logically reversible computation (e.g., Toffoli/Fredkin gates, uncomputing
    ancillas without overwriting unknown state).
  - Non-erasing state reads or copying into already-initialized blank storage.
  - Macroscopic switching overhead (CMOS CV^2, wire capacitance, leakage,
    cooling plant): real hardware typically dissipates many orders of magnitude
    more than k_B * T * ln(2); passing the floor is necessary for irreversible
    erasure, never sufficient for engineering feasibility.
  - Non-equilibrium transients or isolated subsystems where a single thermal
    bath temperature T in Kelvin is ill-defined.

License: CC0 1.0 Universal (co-authored: JinnZ2 + Perplexity).
"""

from __future__ import annotations

import math
from collections import deque
from dataclasses import dataclass
from typing import Callable, Optional, Sequence, Tuple

# SI 2019 exact defining constant (BIPM SI Brochure, 9th ed., 2019).
BOLTZMANN_K_J_PER_K: float = 1.380649e-23
LN_2: float = math.log(2.0)

SI_2019_KB_SOURCE: str = (
    "BIPM SI Brochure, 9th ed. (2019): exact k_B = 1.380649e-23 J/K"
)
LANDAUER_1961_SOURCE: str = (
    "Landauer (1961), IBM J. Res. Dev. 5(3):183-191; "
    "E_erase >= N * k_B * T * ln(2)"
)

LANDAUER_SCOPE_NOTE: str = (
    "Scope: Landauer bound k_B * T * ln(2) per bit is a thermodynamic floor "
    "for logically irreversible bit erasure only. It does NOT apply to: "
    "(1) logically reversible computation, "
    "(2) non-erasing state reads, "
    "(3) macroscopic switching overhead (which sits orders of magnitude above "
    "this floor), or "
    "(4) non-equilibrium transients where bath temperature T is ill-defined."
)


class RefinementError(ValueError):
    """Raised when a physical refinement predicate or metadata check fails."""


class TemperatureRequiredError(RefinementError):
    """Raised when bath temperature T (in Kelvin) is omitted or invalid."""


def _validate_finite_real(value: object, name: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise RefinementError(f"{name} must be a finite real number, got {value!r}")
    out = float(value)
    if not math.isfinite(out):
        raise RefinementError(f"{name} must be finite, got {value!r}")
    return out


def _validate_temperature_k(temperature_k: Optional[float]) -> float:
    if temperature_k is None:
        raise TemperatureRequiredError(
            "temperature_k (K) must be explicitly stated (> 0); never assumed"
        )
    if isinstance(temperature_k, bool) or not isinstance(temperature_k, (int, float)):
        raise TemperatureRequiredError(
            f"temperature_k (K) must be a finite real > 0, got {temperature_k!r}"
        )
    temp = float(temperature_k)
    if not math.isfinite(temp) or temp <= 0.0:
        raise TemperatureRequiredError(
            f"temperature_k (K) must be finite and > 0, got {temperature_k!r}"
        )
    return temp


def _validate_bits_erased(bits_erased: object) -> int:
    if isinstance(bits_erased, bool) or not isinstance(bits_erased, int):
        raise RefinementError(
            f"bits_erased must be a non-negative int, got {bits_erased!r}"
        )
    if bits_erased < 0:
        raise RefinementError(
            f"bits_erased must be >= 0, got {bits_erased!r}"
        )
    return bits_erased


@dataclass(frozen=True)
class EnergyJoules:
    """Physical refinement type for energy in SI joules (J).

    Carries:
      - value: finite float in joules, satisfying min_joules <= value
        (and value <= max_joules when max_joules is given).
      - quantity: must be "energy".
      - unit: must be "J" (no silent unit conversion).
      - source: non-empty provenance / citation string.
      - bound: human-readable statement of the physical bound enforced.
    """

    value: float
    source: str
    bound: str = "energy >= 0 J"
    quantity: str = "energy"
    unit: str = "J"
    min_joules: float = 0.0
    max_joules: Optional[float] = None

    def __post_init__(self) -> None:
        val = _validate_finite_real(self.value, "value")
        min_j = _validate_finite_real(self.min_joules, "min_joules")
        max_j: Optional[float] = None
        if self.max_joules is not None:
            max_j = _validate_finite_real(self.max_joules, "max_joules")
            if max_j < min_j:
                raise RefinementError(
                    f"max_joules ({max_j}) cannot be less than min_joules ({min_j})"
                )

        if self.quantity != "energy":
            raise RefinementError(
                f"quantity must be 'energy', got {self.quantity!r}"
            )
        if self.unit != "J":
            raise RefinementError(
                f"unit must be SI 'J' (no silent conversion), got {self.unit!r}"
            )
        if not isinstance(self.source, str) or not self.source.strip():
            raise RefinementError("source citation must be a non-empty string")
        if not isinstance(self.bound, str) or not self.bound.strip():
            raise RefinementError("bound description must be a non-empty string")

        if val < min_j:
            raise RefinementError(
                f"energy {val!r} J violates lower bound {min_j!r} J ({self.bound})"
            )
        if max_j is not None and val > max_j:
            raise RefinementError(
                f"energy {val!r} J violates upper bound {max_j!r} J ({self.bound})"
            )

        object.__setattr__(self, "value", val)
        object.__setattr__(self, "min_joules", min_j)
        object.__setattr__(self, "max_joules", max_j)

    @classmethod
    def check(
        cls,
        value: object,
        *,
        source: str,
        bound: str = "energy >= 0 J",
        quantity: str = "energy",
        unit: str = "J",
        min_joules: float = 0.0,
        max_joules: Optional[float] = None,
    ) -> Optional["EnergyJoules"]:
        """Non-throwing refinement check (borrows Blood's T.check(x) -> Option)."""
        try:
            return cls(
                value=value,  # type: ignore[arg-type]
                source=source,
                bound=bound,
                quantity=quantity,
                unit=unit,
                min_joules=min_joules,
                max_joules=max_joules,
            )
        except RefinementError:
            return None


def landauer_floor_joules(
    bits_erased: int,
    temperature_k: Optional[float],
) -> float:
    """Return the Landauer erasure floor N * k_B * T * ln(2) in joules.

    Requires an explicit bath temperature_k > 0 in Kelvin (never assumed).
    Applies ONLY to logically irreversible bit erasure in contact with a
    well-defined thermal bath at temperature T.
    """
    n_bits = _validate_bits_erased(bits_erased)
    temp = _validate_temperature_k(temperature_k)
    return n_bits * BOLTZMANN_K_J_PER_K * temp * LN_2


@dataclass(frozen=True)
class LandauerVerdict:
    """Structured verdict for a Landauer erasure-floor check."""

    status: str  # "PASS" | "FAIL" | "NOT_APPLICABLE"
    dissipated_j: float
    floor_j: Optional[float]
    bits_erased: int
    temperature_k: Optional[float]
    reason: str
    scope_note: str = LANDAUER_SCOPE_NOTE
    source: str = f"{SI_2019_KB_SOURCE}; {LANDAUER_1961_SOURCE}"


def check_landauer_erasure(
    dissipated_energy: EnergyJoules,
    *,
    bits_erased: int,
    temperature_k: Optional[float],
    reversible: bool = False,
    rel_tol: float = 0.0,
) -> LandauerVerdict:
    """Check whether dissipated_energy meets the Landauer floor for bit erasure.

    - If reversible=True or bits_erased == 0, returns status='NOT_APPLICABLE'
      because the Landauer floor applies only to logically irreversible bit
      erasure.
    - Otherwise, temperature_k MUST be explicitly provided and > 0 (raises
      TemperatureRequiredError if omitted or invalid).
    - rel_tol defaults to 0.0 (exact comparison); callers testing float
      arithmetic boundaries may pass a small non-negative relative tolerance.
    """
    if not isinstance(dissipated_energy, EnergyJoules):
        raise RefinementError(
            "dissipated_energy must be an EnergyJoules instance"
        )
    n_bits = _validate_bits_erased(bits_erased)
    tol = _validate_finite_real(rel_tol, "rel_tol")
    if tol < 0.0:
        raise RefinementError(f"rel_tol must be >= 0, got {rel_tol!r}")

    if reversible:
        temp_checked = (
            _validate_temperature_k(temperature_k)
            if temperature_k is not None
            else None
        )
        return LandauerVerdict(
            status="NOT_APPLICABLE",
            dissipated_j=dissipated_energy.value,
            floor_j=None,
            bits_erased=n_bits,
            temperature_k=temp_checked,
            reason=(
                "Reversible step declared: Landauer floor applies only to "
                "logically irreversible bit erasure."
            ),
        )

    if n_bits == 0:
        temp_checked = (
            _validate_temperature_k(temperature_k)
            if temperature_k is not None
            else None
        )
        return LandauerVerdict(
            status="NOT_APPLICABLE",
            dissipated_j=dissipated_energy.value,
            floor_j=0.0 if temp_checked is not None else None,
            bits_erased=0,
            temperature_k=temp_checked,
            reason=(
                "Zero bits erased (non-erasing step/read): Landauer floor "
                "applies only to logically irreversible bit erasure."
            ),
        )

    temp = _validate_temperature_k(temperature_k)
    floor_j = landauer_floor_joules(n_bits, temp)
    threshold = floor_j * (1.0 - tol)

    if dissipated_energy.value >= threshold:
        return LandauerVerdict(
            status="PASS",
            dissipated_j=dissipated_energy.value,
            floor_j=floor_j,
            bits_erased=n_bits,
            temperature_k=temp,
            reason=(
                f"dissipated {dissipated_energy.value:.6e} J >= "
                f"Landauer floor {floor_j:.6e} J for {n_bits} bit(s) at {temp} K"
            ),
        )

    return LandauerVerdict(
        status="FAIL",
        dissipated_j=dissipated_energy.value,
        floor_j=floor_j,
        bits_erased=n_bits,
        temperature_k=temp,
        reason=(
            f"dissipated {dissipated_energy.value:.6e} J < "
            f"Landauer floor {floor_j:.6e} J for {n_bits} bit(s) at {temp} K"
        ),
    )


# ---------------------------------------------------------------------------
# Tiny BFS finite model checker over a quantized energy-ledger state machine
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class EnergyLedgerState:
    """Finite, hashable state of a quantized energy ledger.

    Energies are stored as integer multiples of quantum_j so states are exact
    and hashable with no floating-point drift.
    """

    stored_quanta: int
    dissipated_quanta: int
    bits_held: int
    bits_erased_total: int = 0

    def total_quanta(self) -> int:
        return self.stored_quanta + self.dissipated_quanta


@dataclass(frozen=True)
class LedgerAction:
    """Named transition on an EnergyLedgerState.

    apply(state) returns either:
      - None if the action is disabled in that state, or
      - (next_state, bits_erased_in_step, dissipated_delta_quanta, reversible)
    """

    name: str
    apply: Callable[
        [EnergyLedgerState],
        Optional[Tuple[EnergyLedgerState, int, int, bool]],
    ]


@dataclass(frozen=True)
class TraceStep:
    """One transition in a counterexample trace."""

    action_name: str
    before: EnergyLedgerState
    after: EnergyLedgerState
    bits_erased: int
    dissipated_delta_j: float
    reversible: bool


@dataclass(frozen=True)
class ModelCheckResult:
    """Result of BFS finite model checking (borrows Blood pkg/verify Proof).

    verdict is strictly one of:
      - "PROVED": every reachable state/edge satisfied conservation and the
        Landauer erasure floor within the complete finite state space.
      - "BOUNDED": exploration hit max_states or max_depth without finding a
        violation (NEVER a proof).
      - "VIOLATED": a violation was found; counterexample holds a shortest
        action sequence from initial_state to the violating step.
    """

    verdict: str  # "PROVED" | "BOUNDED" | "VIOLATED"
    states_explored: int
    edges_explored: int
    max_depth_reached: int
    temperature_k: float
    quantum_j: float
    violation_kind: Optional[str] = None
    violation_detail: Optional[str] = None
    counterexample: Optional[Tuple[TraceStep, ...]] = None
    stop_reason: Optional[str] = None
    scope_note: str = LANDAUER_SCOPE_NOTE


def _check_state_conservation(
    state: EnergyLedgerState,
    expected_total_quanta: int,
    quantum_j: float,
) -> Optional[Tuple[str, str]]:
    if state.stored_quanta < 0 or state.dissipated_quanta < 0:
        return (
            "NEGATIVE_ENERGY",
            f"negative energy quanta in state {state} "
            f"(stored={state.stored_quanta * quantum_j:.6e} J, "
            f"dissipated={state.dissipated_quanta * quantum_j:.6e} J)",
        )
    if state.total_quanta() != expected_total_quanta:
        got_j = state.total_quanta() * quantum_j
        want_j = expected_total_quanta * quantum_j
        return (
            "CONSERVATION_VIOLATION",
            f"energy conservation broken: stored+dissipated={state.total_quanta()} "
            f"quanta ({got_j:.6e} J) != initial {expected_total_quanta} quanta "
            f"({want_j:.6e} J)",
        )
    return None


def check_energy_ledger_bfs(
    initial_state: EnergyLedgerState,
    actions: Sequence[LedgerAction],
    *,
    quantum_j: float,
    temperature_k: Optional[float],
    max_states: int = 4096,
    max_depth: int = 64,
    source: str = "energy_ledger_model",
) -> ModelCheckResult:
    """Breadth-first finite model checker for energy conservation and Landauer floor.

    Searches reachable states in BFS order so the first violation discovered
    yields a guaranteed shortest action sequence (minimum number of steps).

    Requires explicit temperature_k > 0 and quantum_j > 0.
    """
    temp = _validate_temperature_k(temperature_k)
    q_j = _validate_finite_real(quantum_j, "quantum_j")
    if q_j <= 0.0:
        raise RefinementError(f"quantum_j must be > 0, got {quantum_j!r}")
    if isinstance(max_states, bool) or not isinstance(max_states, int) or max_states < 1:
        raise RefinementError(f"max_states must be an int >= 1, got {max_states!r}")
    if isinstance(max_depth, bool) or not isinstance(max_depth, int) or max_depth < 0:
        raise RefinementError(f"max_depth must be an int >= 0, got {max_depth!r}")

    expected_total = initial_state.total_quanta()

    # Check initial state itself before exploring edges.
    init_err = _check_state_conservation(initial_state, expected_total, q_j)
    if init_err is not None:
        return ModelCheckResult(
            verdict="VIOLATED",
            states_explored=1,
            edges_explored=0,
            max_depth_reached=0,
            temperature_k=temp,
            quantum_j=q_j,
            violation_kind=init_err[0],
            violation_detail=init_err[1],
            counterexample=(),
        )

    visited = {initial_state}
    queue: deque[Tuple[EnergyLedgerState, Tuple[TraceStep, ...]]] = deque(
        [(initial_state, ())]
    )
    edges_explored = 0
    max_depth_reached = 0
    bounded_reason: Optional[str] = None

    while queue:
        state, trace = queue.popleft()
        depth = len(trace)
        if depth > max_depth_reached:
            max_depth_reached = depth
        if depth >= max_depth:
            # Check whether any enabled action exists at this depth; if so, we
            # stopped early due to max_depth.
            for action in actions:
                if action.apply(state) is not None:
                    bounded_reason = "MAX_DEPTH"
                    break
            continue

        for action in actions:
            transition = action.apply(state)
            if transition is None:
                continue
            next_state, bits_erased, dissipated_delta_q, reversible = transition
            edges_explored += 1
            delta_j = dissipated_delta_q * q_j
            step = TraceStep(
                action_name=action.name,
                before=state,
                after=next_state,
                bits_erased=bits_erased,
                dissipated_delta_j=delta_j,
                reversible=reversible,
            )
            next_trace = trace + (step,)

            # 1. Conservation and non-negativity check on resulting state.
            cons_err = _check_state_conservation(next_state, expected_total, q_j)
            if cons_err is not None:
                return ModelCheckResult(
                    verdict="VIOLATED",
                    states_explored=len(visited),
                    edges_explored=edges_explored,
                    max_depth_reached=max(max_depth_reached, len(next_trace)),
                    temperature_k=temp,
                    quantum_j=q_j,
                    violation_kind=cons_err[0],
                    violation_detail=cons_err[1],
                    counterexample=next_trace,
                )

            # 2. Step dissipation must be non-negative and match state delta.
            if dissipated_delta_q < 0:
                return ModelCheckResult(
                    verdict="VIOLATED",
                    states_explored=len(visited),
                    edges_explored=edges_explored,
                    max_depth_reached=max(max_depth_reached, len(next_trace)),
                    temperature_k=temp,
                    quantum_j=q_j,
                    violation_kind="NEGATIVE_ENERGY",
                    violation_detail=(
                        f"negative step dissipation {delta_j:.6e} J in action "
                        f"{action.name!r}"
                    ),
                    counterexample=next_trace,
                )

            actual_delta_q = next_state.dissipated_quanta - state.dissipated_quanta
            if actual_delta_q != dissipated_delta_q:
                return ModelCheckResult(
                    verdict="VIOLATED",
                    states_explored=len(visited),
                    edges_explored=edges_explored,
                    max_depth_reached=max(max_depth_reached, len(next_trace)),
                    temperature_k=temp,
                    quantum_j=q_j,
                    violation_kind="CONSERVATION_VIOLATION",
                    violation_detail=(
                        f"action {action.name!r} claimed dissipation delta "
                        f"{dissipated_delta_q} quanta but state changed by "
                        f"{actual_delta_q} quanta"
                    ),
                    counterexample=next_trace,
                )

            # 3. Landauer erasure floor check for irreversible bit erasure.
            step_energy = EnergyJoules(
                value=delta_j,
                source=source,
                bound="step dissipated energy >= 0 J",
            )
            landauer = check_landauer_erasure(
                step_energy,
                bits_erased=bits_erased,
                temperature_k=temp,
                reversible=reversible,
            )
            if landauer.status == "FAIL":
                return ModelCheckResult(
                    verdict="VIOLATED",
                    states_explored=len(visited),
                    edges_explored=edges_explored,
                    max_depth_reached=max(max_depth_reached, len(next_trace)),
                    temperature_k=temp,
                    quantum_j=q_j,
                    violation_kind="LANDAUER_FLOOR_VIOLATION",
                    violation_detail=landauer.reason,
                    counterexample=next_trace,
                )

            if next_state not in visited:
                if len(visited) >= max_states:
                    bounded_reason = "MAX_STATES"
                    continue
                visited.add(next_state)
                queue.append((next_state, next_trace))

    if bounded_reason is not None:
        return ModelCheckResult(
            verdict="BOUNDED",
            states_explored=len(visited),
            edges_explored=edges_explored,
            max_depth_reached=max_depth_reached,
            temperature_k=temp,
            quantum_j=q_j,
            stop_reason=bounded_reason,
        )

    return ModelCheckResult(
        verdict="PROVED",
        states_explored=len(visited),
        edges_explored=edges_explored,
        max_depth_reached=max_depth_reached,
        temperature_k=temp,
        quantum_j=q_j,
    )


def format_model_check_report(title: str, result: ModelCheckResult) -> str:
    """Render a phone-friendly plain-text report (no markdown tables)."""
    lines = [
        f"EXPERIMENTAL REPORT: {title}",
        f"verdict: {result.verdict}",
        f"temperature_k: {result.temperature_k} K (explicit)",
        f"quantum_j: {result.quantum_j:.6e} J",
        f"states_explored: {result.states_explored}",
        f"edges_explored: {result.edges_explored}",
        f"max_depth_reached: {result.max_depth_reached}",
    ]
    if result.stop_reason is not None:
        lines.append(f"stop_reason: {result.stop_reason} (bounded, never a proof)")
    if result.violation_kind is not None:
        lines.append(f"violation_kind: {result.violation_kind}")
        lines.append(f"violation_detail: {result.violation_detail}")
    if result.counterexample is not None:
        lines.append(f"shortest_counterexample_steps: {len(result.counterexample)}")
        for idx, step in enumerate(result.counterexample, start=1):
            lines.append(
                f"  step {idx}: {step.action_name} | "
                f"bits_erased={step.bits_erased} | "
                f"dissipated={step.dissipated_delta_j:.6e} J | "
                f"stored_q={step.before.stored_quanta}->{step.after.stored_quanta} | "
                f"diss_q={step.before.dissipated_quanta}->{step.after.dissipated_quanta}"
            )
    lines.append(result.scope_note)
    return "\n".join(lines)


def _demo() -> None:
    """Run a small plain-text demonstration (phone-sized output)."""
    temp_k = 300.0
    # 1 quantum = 1.0e-21 J; at 300 K, 1-bit Landauer floor is ~2.8707e-21 J.
    quantum_j = 1.0e-21
    init = EnergyLedgerState(stored_quanta=9, dissipated_quanta=0, bits_held=3)

    def rev_toggle(s: EnergyLedgerState):
        return (s, 0, 0, True)

    def erase_safe(s: EnergyLedgerState):
        if s.bits_held < 1 or s.stored_quanta < 3:
            return None
        nxt = EnergyLedgerState(
            stored_quanta=s.stored_quanta - 3,
            dissipated_quanta=s.dissipated_quanta + 3,
            bits_held=s.bits_held - 1,
            bits_erased_total=s.bits_erased_total + 1,
        )
        return (nxt, 1, 3, False)

    def erase_under_floor(s: EnergyLedgerState):
        if s.bits_held < 1 or s.stored_quanta < 2:
            return None
        nxt = EnergyLedgerState(
            stored_quanta=s.stored_quanta - 2,
            dissipated_quanta=s.dissipated_quanta + 2,
            bits_held=s.bits_held - 1,
            bits_erased_total=s.bits_erased_total + 1,
        )
        return (nxt, 1, 2, False)

    safe_res = check_energy_ledger_bfs(
        init,
        [LedgerAction("reversible_step", rev_toggle), LedgerAction("erase_3q", erase_safe)],
        quantum_j=quantum_j,
        temperature_k=temp_k,
    )
    bad_res = check_energy_ledger_bfs(
        init,
        [
            LedgerAction("reversible_step", rev_toggle),
            LedgerAction("erase_3q", erase_safe),
            LedgerAction("erase_2q_bug", erase_under_floor),
        ],
        quantum_j=quantum_j,
        temperature_k=temp_k,
    )
    print(format_model_check_report("Safe ledger at 300 K", safe_res))
    print("---")
    print(format_model_check_report("Under-floor erasure at 300 K", bad_res))


if __name__ == "__main__":
    _demo()

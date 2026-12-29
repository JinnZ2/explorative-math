"""EXPERIMENTAL / NOT USABLE: Unit tests for physical_refinement.py (stdlib unittest).

Status: EXPERIMENTAL / NOT USABLE until the sky-season test holds.
Tests physical refinement checks, explicit-T enforcement, Landauer erasure
floor pass/fail/non-applicability, and BFS shortest-counterexample discovery.

License: CC0 1.0 Universal (co-authored: JinnZ2 + Perplexity).
"""

from __future__ import annotations

import math
import unittest

from experiments.blood_shapes.physical_refinement import (
    BOLTZMANN_K_J_PER_K,
    LANDAUER_SCOPE_NOTE,
    LN_2,
    EnergyJoules,
    EnergyLedgerState,
    LedgerAction,
    RefinementError,
    TemperatureRequiredError,
    check_energy_ledger_bfs,
    check_landauer_erasure,
    format_model_check_report,
    landauer_floor_joules,
)


class TestEnergyJoulesRefinement(unittest.TestCase):
    def test_accepts_valid_joules(self) -> None:
        e = EnergyJoules(value=3.0e-21, source="test fixture")
        self.assertEqual(e.unit, "J")
        self.assertEqual(e.quantity, "energy")
        self.assertAlmostEqual(e.value, 3.0e-21)

    def test_rejects_non_joule_units(self) -> None:
        for bad_unit in ("kJ", "eV", "cal", "erg", "", "j"):
            with self.assertRaises(RefinementError):
                EnergyJoules(value=1.0, source="test", unit=bad_unit)
            self.assertIsNone(
                EnergyJoules.check(1.0, source="test", unit=bad_unit)
            )

    def test_rejects_wrong_quantity(self) -> None:
        with self.assertRaises(RefinementError):
            EnergyJoules(value=1.0, source="test", quantity="power")
        self.assertIsNone(
            EnergyJoules.check(1.0, source="test", quantity="power")
        )

    def test_rejects_missing_source(self) -> None:
        for bad_src in ("", "   "):
            with self.assertRaises(RefinementError):
                EnergyJoules(value=1.0, source=bad_src)
            self.assertIsNone(EnergyJoules.check(1.0, source=bad_src))

    def test_rejects_negative_nonfinite_and_bool(self) -> None:
        for bad_val in (-1e-30, float("nan"), float("inf"), float("-inf"), True, False):
            with self.assertRaises(RefinementError):
                EnergyJoules(value=bad_val, source="test")  # type: ignore[arg-type]
            self.assertIsNone(EnergyJoules.check(bad_val, source="test"))

    def test_check_returns_instance_when_valid(self) -> None:
        e = EnergyJoules.check(0.0, source="zero baseline", max_joules=10.0)
        self.assertIsNotNone(e)
        assert e is not None
        self.assertEqual(e.value, 0.0)
        self.assertIsNone(
            EnergyJoules.check(11.0, source="over cap", max_joules=10.0)
        )


class TestExplicitTemperatureAndLandauerFloor(unittest.TestCase):
    def test_boltzmann_constant_is_si_2019_exact(self) -> None:
        self.assertEqual(BOLTZMANN_K_J_PER_K, 1.380649e-23)

    def test_temperature_must_be_explicit_and_positive(self) -> None:
        for bad_t in (None, 0.0, -300.0, float("nan"), float("inf"), True, False):
            with self.assertRaises(TemperatureRequiredError):
                landauer_floor_joules(1, bad_t)  # type: ignore[arg-type]

    def test_check_landauer_erasure_requires_explicit_temperature(self) -> None:
        e = EnergyJoules(value=1.0e-18, source="test")
        with self.assertRaises(TemperatureRequiredError):
            check_landauer_erasure(e, bits_erased=1, temperature_k=None)
        with self.assertRaises(TemperatureRequiredError):
            check_landauer_erasure(e, bits_erased=1, temperature_k=0.0)

    def test_landauer_floor_value_at_300k(self) -> None:
        floor = landauer_floor_joules(1, 300.0)
        expected = 1.380649e-23 * 300.0 * math.log(2.0)
        self.assertAlmostEqual(floor, expected, places=35)
        self.assertAlmostEqual(landauer_floor_joules(4, 300.0), 4.0 * expected, places=35)

    def test_landauer_pass_and_fail(self) -> None:
        floor_300 = landauer_floor_joules(1, 300.0)
        e_exact = EnergyJoules(value=floor_300, source="exact floor")
        e_above = EnergyJoules(value=floor_300 * 1.1, source="above floor")
        e_below = EnergyJoules(value=floor_300 * 0.99, source="below floor")

        v_exact = check_landauer_erasure(e_exact, bits_erased=1, temperature_k=300.0)
        v_above = check_landauer_erasure(e_above, bits_erased=1, temperature_k=300.0)
        v_below = check_landauer_erasure(e_below, bits_erased=1, temperature_k=300.0)

        self.assertEqual(v_exact.status, "PASS")
        self.assertEqual(v_above.status, "PASS")
        self.assertEqual(v_below.status, "FAIL")
        self.assertIn("irreversible bit erasure only", v_below.scope_note)
        self.assertIn("reversible computation", v_below.scope_note)

    def test_non_applicability_for_reversible_and_zero_bits(self) -> None:
        e_zero = EnergyJoules(value=0.0, source="reversible step")
        v_rev = check_landauer_erasure(
            e_zero, bits_erased=2, temperature_k=300.0, reversible=True
        )
        v_zero = check_landauer_erasure(
            e_zero, bits_erased=0, temperature_k=None, reversible=False
        )
        self.assertEqual(v_rev.status, "NOT_APPLICABLE")
        self.assertEqual(v_zero.status, "NOT_APPLICABLE")


class TestEnergyLedgerBFSModelChecker(unittest.TestCase):
    def test_safe_model_is_proved(self) -> None:
        # 1 quantum = 1e-21 J; 3 quanta = 3e-21 J > 2.8707e-21 J at 300 K.
        init = EnergyLedgerState(stored_quanta=6, dissipated_quanta=0, bits_held=2)

        def rev(s: EnergyLedgerState):
            return (s, 0, 0, True)

        def erase_ok(s: EnergyLedgerState):
            if s.bits_held < 1 or s.stored_quanta < 3:
                return None
            return (
                EnergyLedgerState(
                    stored_quanta=s.stored_quanta - 3,
                    dissipated_quanta=s.dissipated_quanta + 3,
                    bits_held=s.bits_held - 1,
                    bits_erased_total=s.bits_erased_total + 1,
                ),
                1,
                3,
                False,
            )

        res = check_energy_ledger_bfs(
            init,
            [LedgerAction("rev", rev), LedgerAction("erase_ok", erase_ok)],
            quantum_j=1.0e-21,
            temperature_k=300.0,
        )
        self.assertEqual(res.verdict, "PROVED")
        self.assertEqual(res.states_explored, 3)  # bits_held = 2, 1, 0
        self.assertIsNone(res.counterexample)
        self.assertIsNone(res.violation_kind)

    def test_bounded_verdict_when_depth_limit_hit(self) -> None:
        init = EnergyLedgerState(stored_quanta=9, dissipated_quanta=0, bits_held=3)

        def erase_ok(s: EnergyLedgerState):
            if s.bits_held < 1 or s.stored_quanta < 3:
                return None
            return (
                EnergyLedgerState(
                    stored_quanta=s.stored_quanta - 3,
                    dissipated_quanta=s.dissipated_quanta + 3,
                    bits_held=s.bits_held - 1,
                    bits_erased_total=s.bits_erased_total + 1,
                ),
                1,
                3,
                False,
            )

        res = check_energy_ledger_bfs(
            init,
            [LedgerAction("erase_ok", erase_ok)],
            quantum_j=1.0e-21,
            temperature_k=300.0,
            max_depth=1,
        )
        self.assertEqual(res.verdict, "BOUNDED")
        self.assertEqual(res.stop_reason, "MAX_DEPTH")

    def test_finds_shortest_landauer_counterexample(self) -> None:
        # Two ways to reach a Landauer violation:
        #   Short path (2 steps): warm_erase_ok (bits 3->2) then cheap_erase_when_2_bits (2q < 2.87q)
        #   Long path (3+ steps): noop / other transitions before violating.
        init = EnergyLedgerState(stored_quanta=10, dissipated_quanta=0, bits_held=3)

        def erase_safe(s: EnergyLedgerState):
            if s.bits_held < 1 or s.stored_quanta < 3:
                return None
            return (
                EnergyLedgerState(
                    stored_quanta=s.stored_quanta - 3,
                    dissipated_quanta=s.dissipated_quanta + 3,
                    bits_held=s.bits_held - 1,
                    bits_erased_total=s.bits_erased_total + 1,
                ),
                1,
                3,
                False,
            )

        def cheap_erase_at_two_bits(s: EnergyLedgerState):
            # Triggered only once bits_held == 2, so shortest failing path has length 2.
            if s.bits_held != 2 or s.stored_quanta < 2:
                return None
            return (
                EnergyLedgerState(
                    stored_quanta=s.stored_quanta - 2,
                    dissipated_quanta=s.dissipated_quanta + 2,
                    bits_held=s.bits_held - 1,
                    bits_erased_total=s.bits_erased_total + 1,
                ),
                1,
                2,
                False,
            )

        res = check_energy_ledger_bfs(
            init,
            [
                LedgerAction("erase_safe", erase_safe),
                LedgerAction("cheap_erase_at_two_bits", cheap_erase_at_two_bits),
            ],
            quantum_j=1.0e-21,
            temperature_k=300.0,
        )
        self.assertEqual(res.verdict, "VIOLATED")
        self.assertEqual(res.violation_kind, "LANDAUER_FLOOR_VIOLATION")
        self.assertIsNotNone(res.counterexample)
        assert res.counterexample is not None
        self.assertEqual(len(res.counterexample), 2)
        self.assertEqual(
            [step.action_name for step in res.counterexample],
            ["erase_safe", "cheap_erase_at_two_bits"],
        )

    def test_finds_shortest_conservation_counterexample(self) -> None:
        init = EnergyLedgerState(stored_quanta=6, dissipated_quanta=0, bits_held=2)

        def erase_safe(s: EnergyLedgerState):
            if s.bits_held < 1 or s.stored_quanta < 3:
                return None
            return (
                EnergyLedgerState(
                    stored_quanta=s.stored_quanta - 3,
                    dissipated_quanta=s.dissipated_quanta + 3,
                    bits_held=s.bits_held - 1,
                    bits_erased_total=s.bits_erased_total + 1,
                ),
                1,
                3,
                False,
            )

        def free_energy_bug(s: EnergyLedgerState):
            # Creates 1 quantum from nothing -> breaks stored + dissipated == 6.
            return (
                EnergyLedgerState(
                    stored_quanta=s.stored_quanta + 1,
                    dissipated_quanta=s.dissipated_quanta,
                    bits_held=s.bits_held,
                    bits_erased_total=s.bits_erased_total,
                ),
                0,
                0,
                True,
            )

        res = check_energy_ledger_bfs(
            init,
            [
                LedgerAction("erase_safe", erase_safe),
                LedgerAction("free_energy_bug", free_energy_bug),
            ],
            quantum_j=1.0e-21,
            temperature_k=300.0,
        )
        self.assertEqual(res.verdict, "VIOLATED")
        self.assertEqual(res.violation_kind, "CONSERVATION_VIOLATION")
        assert res.counterexample is not None
        self.assertEqual(len(res.counterexample), 1)
        self.assertEqual(res.counterexample[0].action_name, "free_energy_bug")

    def test_model_checker_rejects_missing_temperature(self) -> None:
        init = EnergyLedgerState(stored_quanta=3, dissipated_quanta=0, bits_held=1)
        with self.assertRaises(TemperatureRequiredError):
            check_energy_ledger_bfs(
                init,
                [],
                quantum_j=1.0e-21,
                temperature_k=None,
            )

    def test_report_formatting_is_plain_text_with_scope_note(self) -> None:
        init = EnergyLedgerState(stored_quanta=3, dissipated_quanta=0, bits_held=1)
        res = check_energy_ledger_bfs(
            init,
            [],
            quantum_j=1.0e-21,
            temperature_k=300.0,
        )
        report = format_model_check_report("Empty actions", res)
        self.assertIn("EXPERIMENTAL REPORT:", report)
        self.assertIn("verdict: PROVED", report)
        self.assertIn(LANDAUER_SCOPE_NOTE, report)
        # No markdown tables in phone-friendly output.
        self.assertNotIn("| --- |", report)


if __name__ == "__main__":
    unittest.main()

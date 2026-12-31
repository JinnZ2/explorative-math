"""EXPERIMENTAL / NOT USABLE: Unit tests for sky_season.py (stdlib unittest).

Status: EXPERIMENTAL / NOT USABLE until the sky-season test holds.
Tests where a Blood-style static 1..12 month refinement breaks on real-world
calendars and verifies the observation-anchored runtime/dependent witness.

License: CC0 1.0 Universal (co-authored: JinnZ2 + Perplexity).
"""

from __future__ import annotations

import unittest

from experiments.blood_shapes.physical_refinement import RefinementError
from experiments.blood_shapes.sky_season import (
    ObservedSkyPeriod,
    SkyObservation,
    StaticRangeMonth,
    format_sky_season_report,
    run_sky_season_battery,
)


class TestStaticRangeMonthBreaksOnSkySeasons(unittest.TestCase):
    def test_static_range_accepts_only_1_to_12(self) -> None:
        for m in range(1, 13):
            self.assertEqual(StaticRangeMonth(m).month_index, m)
            self.assertIsNotNone(StaticRangeMonth.check(m))

    def test_static_range_breaks_on_13_18_19_and_non_int(self) -> None:
        for bad in (0, 13, 18, 19, -1, True):
            with self.assertRaises(RefinementError):
                StaticRangeMonth(bad)  # type: ignore[arg-type]
            self.assertIsNone(StaticRangeMonth.check(bad))

    def test_full_sky_season_battery_breaks_static_and_passes_witness(self) -> None:
        results = run_sky_season_battery()
        self.assertEqual(len(results), 5)
        for r in results:
            self.assertFalse(
                r.static_1_12_holds,
                f"Expected static 1..12 to break on {r.case_name}",
            )
            self.assertIsNotNone(r.static_failure)
            self.assertTrue(r.witness_holds)
            assert r.witness_duration_s is not None
            self.assertGreater(r.witness_duration_s, 0.0)


class TestObservedSkyPeriodWitness(unittest.TestCase):
    def _obs(self, t_s: float, frame: str = "TAI") -> SkyObservation:
        return SkyObservation(
            event="new_moon_crescent_sighted",
            elapsed_si_seconds=t_s,
            reference_frame=frame,
            observer_or_instrument="horizon observer",
            source="field log 2026-12-29",
        )

    def test_unnumbered_observed_moon_holds_without_fixed_range(self) -> None:
        # Month existence & length come solely from two dated observations.
        period = ObservedSkyPeriod(
            calendar_system="Observation-anchored lunar count",
            label="Unnumbered observed moon",
            start_witness=self._obs(0.0),
            end_witness=self._obs(29.53 * 86400.0),
            ordinal_in_cycle=None,
            intercalary=True,
        )
        self.assertIsNone(period.ordinal_in_cycle)
        self.assertAlmostEqual(period.duration_si_seconds, 29.53 * 86400.0)

    def test_rejects_mismatched_reference_frames(self) -> None:
        with self.assertRaises(RefinementError):
            ObservedSkyPeriod(
                calendar_system="test",
                label="mismatched frames",
                start_witness=self._obs(0.0, frame="TAI"),
                end_witness=self._obs(1000.0, frame="UTC"),
            )

    def test_rejects_non_increasing_observation_times(self) -> None:
        with self.assertRaises(RefinementError):
            ObservedSkyPeriod(
                calendar_system="test",
                label="reversed",
                start_witness=self._obs(1000.0),
                end_witness=self._obs(1000.0),
            )
        self.assertIsNone(
            ObservedSkyPeriod.check(
                calendar_system="test",
                label="reversed",
                start_witness=self._obs(2000.0),
                end_witness=self._obs(1000.0),
            )
        )

    def test_rejects_missing_observation_metadata(self) -> None:
        with self.assertRaises(RefinementError):
            SkyObservation(
                event="",
                elapsed_si_seconds=0.0,
                reference_frame="TAI",
                observer_or_instrument="obs",
                source="log",
            )
        with self.assertRaises(RefinementError):
            SkyObservation(
                event="new_moon",
                elapsed_si_seconds=float("nan"),
                reference_frame="TAI",
                observer_or_instrument="obs",
                source="log",
            )

    def test_plain_text_report_has_not_usable_notice_and_no_tables(self) -> None:
        report = format_sky_season_report(run_sky_season_battery())
        self.assertIn("EXPERIMENTAL / NOT USABLE", report)
        self.assertNotIn("| --- |", report)


if __name__ == "__main__":
    unittest.main()

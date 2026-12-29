"""EXPERIMENTAL / NOT USABLE: The Sky-Season Test for Blood-style static refinements.

EXPERIMENTAL / NOT USABLE NOTICE
Status: EXPERIMENTAL / NOT USABLE until the sky-season test holds.
Nothing here is a claim that Blood works or is safe. This module tests
directly in code whether a Blood-style static range refinement type — such as
Blood's own `pub type std.time.Month = u8 where self >= 1 && self <= 12`
(anomalyco/blood std/time.blood:6) — can hold calendars whose month count,
intercalation, or existence/length is governed by sky observations rather than
a fixed 1..12 integer range.

Result demonstrated by this module:
  - A static range refinement `1 <= month <= 12` BREAKS on:
      1. Ethiopian and Coptic calendars (13th month Pagume / Pi Kogi Enavot,
         5 or 6 days).
      2. Hebrew, Chinese, and Hindu (Adhik Maas) lunisolar calendars
         (intercalary 13th month in leap years; Hindu calendars can also drop
         a month as Kshaya Maas).
      3. Maya Haab' (18 months of 20 days plus 5 nameless Wayeb' days = 19
         named periods).
      4. Northern Indigenous observation-anchored moon counts (e.g., Ojibwe /
         Anishinaabe giizisoo-mazina'igan, where a moon's start, name, and
         existence — including a 13th moon — follow observed lunar phases and
         seasonal/phenological events rather than a fixed 1..12 grid).
  - By contrast, an observation-anchored runtime/dependent witness
    (`ObservedSkyPeriod`) does not assume a fixed count or fixed length: a
    period exists and has its duration because two dated observation records
    (start witness and end witness, with explicit observer/instrument, source,
    and SI elapsed seconds) establish it.

License: CC0 1.0 Universal (co-authored: JinnZ2 + Perplexity).
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Optional, Sequence, Tuple

from .physical_refinement import RefinementError


@dataclass(frozen=True)
class StaticRangeMonth:
    """Mimics Blood's static refinement `type Month = u8 where self >= 1 && self <= 12`.

    In Blood's stdlib (`std/time.blood:6`), `std.time.Month` is a compile-time
    / constructor-checked range over `u8` restricted to `1..=12`.
    """

    month_index: int

    def __post_init__(self) -> None:
        if isinstance(self.month_index, bool) or not isinstance(self.month_index, int):
            raise RefinementError(
                f"StaticRangeMonth requires int in 1..12, got {self.month_index!r}"
            )
        if not (1 <= self.month_index <= 12):
            raise RefinementError(
                f"StaticRangeMonth(1..12) REJECTED month_index={self.month_index}: "
                "outside fixed 1..12 range"
            )

    @classmethod
    def check(cls, month_index: object) -> Optional["StaticRangeMonth"]:
        """Non-throwing check (borrows Blood's Month.check(n) -> Option)."""
        try:
            return cls(month_index=month_index)  # type: ignore[arg-type]
        except RefinementError:
            return None


@dataclass(frozen=True)
class SkyObservation:
    """A dated sky or seasonal observation record anchoring a period boundary.

    Carries:
      - event: what was observed (e.g., 'new_moon_first_crescent',
        'full_moon_emergence', 'maple_sap_flow', 'solar_sankranti_absent').
      - elapsed_si_seconds: monotonic SI seconds from a declared local or
        physical reference epoch (finite float; never assumes 86,400 s/day).
      - reference_frame: explicit clock/frame name (e.g., 'TAI', 'local_proper_time',
        'observer_site_horizon').
      - observer_or_instrument: who/what recorded the observation.
      - source: non-empty citation or log pointer.
    """

    event: str
    elapsed_si_seconds: float
    reference_frame: str
    observer_or_instrument: str
    source: str

    def __post_init__(self) -> None:
        for field_name, val in (
            ("event", self.event),
            ("reference_frame", self.reference_frame),
            ("observer_or_instrument", self.observer_or_instrument),
            ("source", self.source),
        ):
            if not isinstance(val, str) or not val.strip():
                raise RefinementError(f"{field_name} must be a non-empty string")
        if (
            isinstance(self.elapsed_si_seconds, bool)
            or not isinstance(self.elapsed_si_seconds, (int, float))
            or not math.isfinite(float(self.elapsed_si_seconds))
        ):
            raise RefinementError(
                f"elapsed_si_seconds must be a finite real number, "
                f"got {self.elapsed_si_seconds!r}"
            )
        object.__setattr__(self, "elapsed_si_seconds", float(self.elapsed_si_seconds))


@dataclass(frozen=True)
class ObservedSkyPeriod:
    """Observation-anchored runtime/dependent witness for a moon or season period.

    Unlike `StaticRangeMonth (1..12)`:
      - Does NOT fix how many periods occur in a year (12, 13, 19, or variable).
      - Does NOT fix period length in days or assume an 86,400-second Earth day.
      - Existence and duration are witnessed by two concrete SkyObservation
        records in the same declared reference_frame with end > start.
    """

    calendar_system: str
    label: str
    start_witness: SkyObservation
    end_witness: SkyObservation
    ordinal_in_cycle: Optional[int] = None
    intercalary: bool = False

    def __post_init__(self) -> None:
        if not isinstance(self.calendar_system, str) or not self.calendar_system.strip():
            raise RefinementError("calendar_system must be a non-empty string")
        if not isinstance(self.label, str) or not self.label.strip():
            raise RefinementError("label must be a non-empty string")
        if not isinstance(self.start_witness, SkyObservation):
            raise RefinementError("start_witness must be a SkyObservation")
        if not isinstance(self.end_witness, SkyObservation):
            raise RefinementError("end_witness must be a SkyObservation")
        if self.start_witness.reference_frame != self.end_witness.reference_frame:
            raise RefinementError(
                "start_witness and end_witness must share the same reference_frame: "
                f"{self.start_witness.reference_frame!r} != "
                f"{self.end_witness.reference_frame!r}"
            )
        if self.end_witness.elapsed_si_seconds <= self.start_witness.elapsed_si_seconds:
            raise RefinementError(
                "end_witness must strictly follow start_witness in SI seconds: "
                f"{self.end_witness.elapsed_si_seconds} <= "
                f"{self.start_witness.elapsed_si_seconds}"
            )
        if self.ordinal_in_cycle is not None:
            if (
                isinstance(self.ordinal_in_cycle, bool)
                or not isinstance(self.ordinal_in_cycle, int)
                or self.ordinal_in_cycle < 1
            ):
                raise RefinementError(
                    f"ordinal_in_cycle must be a positive int or None, "
                    f"got {self.ordinal_in_cycle!r}"
                )

    @property
    def duration_si_seconds(self) -> float:
        return self.end_witness.elapsed_si_seconds - self.start_witness.elapsed_si_seconds

    @classmethod
    def check(
        cls,
        *,
        calendar_system: str,
        label: str,
        start_witness: SkyObservation,
        end_witness: SkyObservation,
        ordinal_in_cycle: Optional[int] = None,
        intercalary: bool = False,
    ) -> Optional["ObservedSkyPeriod"]:
        try:
            return cls(
                calendar_system=calendar_system,
                label=label,
                start_witness=start_witness,
                end_witness=end_witness,
                ordinal_in_cycle=ordinal_in_cycle,
                intercalary=intercalary,
            )
        except RefinementError:
            return None


@dataclass(frozen=True)
class SkySeasonCaseResult:
    """Comparison of StaticRangeMonth(1..12) vs ObservedSkyPeriod on one case."""

    case_name: str
    calendar_system: str
    ordinal: Optional[int]
    static_1_12_holds: bool
    static_failure: Optional[str]
    witness_holds: bool
    witness_duration_s: Optional[float]


def run_sky_season_battery() -> Tuple[SkySeasonCaseResult, ...]:
    """Run the Sky-Season Test across five real-world calendar structures."""
    day_s = 86400.0
    cases: Sequence[Tuple[str, ObservedSkyPeriod]] = (
        (
            "Ethiopian_Coptic_13th_month_Pagume",
            ObservedSkyPeriod(
                calendar_system="Ethiopian / Coptic",
                label="Pagume / Pi Kogi Enavot (5-day common-year 13th month)",
                ordinal_in_cycle=13,
                intercalary=False,
                start_witness=SkyObservation(
                    event="end_of_12th_30day_month_Nehase",
                    elapsed_si_seconds=360.0 * day_s,
                    reference_frame="TAI_approximate_earth_solar_year",
                    observer_or_instrument="Alexandrian / Ge'ez solar cycle",
                    source="https://en.wikipedia.org/wiki/Ethiopian_calendar",
                ),
                end_witness=SkyObservation(
                    event="Enkutatash_Meskerem_1_new_year",
                    elapsed_si_seconds=365.0 * day_s,
                    reference_frame="TAI_approximate_earth_solar_year",
                    observer_or_instrument="Alexandrian / Ge'ez solar cycle",
                    source="https://en.wikipedia.org/wiki/Ethiopian_calendar",
                ),
            ),
        ),
        (
            "Hebrew_Chinese_Hindu_intercalary_13th_month",
            ObservedSkyPeriod(
                calendar_system="Lunisolar (Hebrew Adar I / Chinese run yue / Hindu Adhik Maas)",
                label="Intercalary 13th lunar month (no solar term / sankranti)",
                ordinal_in_cycle=13,
                intercalary=True,
                start_witness=SkyObservation(
                    event="new_moon_conjunction_no_principal_solar_term",
                    elapsed_si_seconds=0.0,
                    reference_frame="TAI_synodic_lunation",
                    observer_or_instrument="ephemeris / lunar phase observation",
                    source="http://cldr.unicode.org/development/development-process/design-proposals/chinese-and-other-calendar-support-intercalary-months-year-cycles",
                ),
                end_witness=SkyObservation(
                    event="next_new_moon_conjunction",
                    elapsed_si_seconds=29.530588 * day_s,
                    reference_frame="TAI_synodic_lunation",
                    observer_or_instrument="ephemeris / lunar phase observation",
                    source="http://cldr.unicode.org/development/development-process/design-proposals/chinese-and-other-calendar-support-intercalary-months-year-cycles",
                ),
            ),
        ),
        (
            "Maya_Haab_18th_month_Kumku",
            ObservedSkyPeriod(
                calendar_system="Maya Haab'",
                label="Kumk'u (18th 20-day uinal)",
                ordinal_in_cycle=18,
                intercalary=False,
                start_witness=SkyObservation(
                    event="0_Kumku_start",
                    elapsed_si_seconds=340.0 * day_s,
                    reference_frame="TAI_approximate_earth_solar_year",
                    observer_or_instrument="Maya Haab' 365-day count",
                    source="https://maya.nmai.si.edu/calendar/calendar-system",
                ),
                end_witness=SkyObservation(
                    event="0_Wayeb_start",
                    elapsed_si_seconds=360.0 * day_s,
                    reference_frame="TAI_approximate_earth_solar_year",
                    observer_or_instrument="Maya Haab' 365-day count",
                    source="https://maya.nmai.si.edu/calendar/calendar-system",
                ),
            ),
        ),
        (
            "Maya_Haab_19th_period_Wayeb",
            ObservedSkyPeriod(
                calendar_system="Maya Haab'",
                label="Wayeb' (5 nameless closing days)",
                ordinal_in_cycle=19,
                intercalary=False,
                start_witness=SkyObservation(
                    event="0_Wayeb_start",
                    elapsed_si_seconds=360.0 * day_s,
                    reference_frame="TAI_approximate_earth_solar_year",
                    observer_or_instrument="Maya Haab' 365-day count",
                    source="https://maya.nmai.si.edu/calendar/calendar-system",
                ),
                end_witness=SkyObservation(
                    event="0_Pop_next_Haab",
                    elapsed_si_seconds=365.0 * day_s,
                    reference_frame="TAI_approximate_earth_solar_year",
                    observer_or_instrument="Maya Haab' 365-day count",
                    source="https://maya.nmai.si.edu/calendar/calendar-system",
                ),
            ),
        ),
        (
            "Northern_Indigenous_observed_13th_moon",
            ObservedSkyPeriod(
                calendar_system="Ojibwe / Anishinaabe (giizisoo-mazina'igan)",
                label="Bookwaagame-giizis / observed 13th moon (phenology-anchored)",
                ordinal_in_cycle=13,
                intercalary=True,
                start_witness=SkyObservation(
                    event="observed_moon_emergence_and_snowcrust_thaw",
                    elapsed_si_seconds=0.0,
                    reference_frame="local_observer_horizon_SI_s",
                    observer_or_instrument="local sky & phenology observer",
                    source="https://home.nps.gov/apis/learn/historyculture/ojibwemowin-moons.htm",
                ),
                end_witness=SkyObservation(
                    event="next_observed_moon_and_sap_boiling_onset",
                    elapsed_si_seconds=29.53 * day_s,
                    reference_frame="local_observer_horizon_SI_s",
                    observer_or_instrument="local sky & phenology observer",
                    source="https://ojibwe.net/projects/months-moons/",
                ),
            ),
        ),
    )

    results = []
    for name, period in cases:
        static_ok = False
        static_err: Optional[str] = None
        if period.ordinal_in_cycle is None:
            static_err = (
                "StaticRangeMonth(1..12) requires a fixed integer ordinal; "
                "observation-only period has no fixed integer slot"
            )
        else:
            try:
                StaticRangeMonth(period.ordinal_in_cycle)
                static_ok = True
            except RefinementError as exc:
                static_err = str(exc)

        results.append(
            SkySeasonCaseResult(
                case_name=name,
                calendar_system=period.calendar_system,
                ordinal=period.ordinal_in_cycle,
                static_1_12_holds=static_ok,
                static_failure=static_err,
                witness_holds=True,
                witness_duration_s=period.duration_si_seconds,
            )
        )
    return tuple(results)


def format_sky_season_report(results: Sequence[SkySeasonCaseResult]) -> str:
    """Render a phone-friendly plain-text report (no markdown tables)."""
    lines = [
        "EXPERIMENTAL / NOT USABLE REPORT: Sky-Season Test",
        "Static Blood shape tested: type Month = u8 where self >= 1 && self <= 12",
        "Contrast shape tested: ObservedSkyPeriod (observation-anchored witness)",
    ]
    for item in results:
        lines.append(f"case: {item.case_name}")
        lines.append(f"  calendar: {item.calendar_system}")
        lines.append(f"  ordinal_in_cycle: {item.ordinal}")
        lines.append(f"  static_1_12_holds: {item.static_1_12_holds}")
        if item.static_failure is not None:
            lines.append(f"  static_failure: {item.static_failure}")
        lines.append(f"  witness_holds: {item.witness_holds}")
        lines.append(f"  witness_duration_si_s: {item.witness_duration_s:.1f}")
    return "\n".join(lines)


if __name__ == "__main__":
    print(format_sky_season_report(run_sky_season_battery()))

"""EXPERIMENTAL / NOT USABLE: Blood-shapes exploration prototype (stdlib only).

Status: EXPERIMENTAL / NOT USABLE until the sky-season test holds.
Nothing in this package is a claim that the Blood programming language works
or is safe; it borrows structural shapes (refinement types with .check(),
explicit no-default inputs, and BFS finite model checking with shortest
counterexample traces) into phone-sized Python stdlib code, and tests them
against the Sky-Season Test.

License: CC0 1.0 Universal (co-authored: JinnZ2 + Perplexity).
"""

from .physical_refinement import (
    BOLTZMANN_K_J_PER_K,
    LANDAUER_SCOPE_NOTE,
    LN_2,
    EnergyJoules,
    EnergyLedgerState,
    LandauerVerdict,
    LedgerAction,
    ModelCheckResult,
    RefinementError,
    TemperatureRequiredError,
    TraceStep,
    check_energy_ledger_bfs,
    check_landauer_erasure,
    format_model_check_report,
    landauer_floor_joules,
)
from .physical_symbol import (
    EARTH_SEA_LEVEL_45DEG,
    FROZEN_EARTH_STANDARD_G,
    GRAVITATIONAL_CONSTANT_G,
    MARS_SURFACE,
    MOON_SURFACE,
    SURFACE_GRAVITY_G,
    Environment,
    FrozenValue,
    PhysicalSymbol,
    ScopeMismatchError,
    format_gravity_demo,
)
from .sky_season import (
    ObservedSkyPeriod,
    SkyObservation,
    SkySeasonCaseResult,
    StaticRangeMonth,
    format_sky_season_report,
    run_sky_season_battery,
)

__all__ = [
    "BOLTZMANN_K_J_PER_K",
    "LANDAUER_SCOPE_NOTE",
    "LN_2",
    "EnergyJoules",
    "EnergyLedgerState",
    "LandauerVerdict",
    "LedgerAction",
    "ModelCheckResult",
    "EARTH_SEA_LEVEL_45DEG",
    "FROZEN_EARTH_STANDARD_G",
    "GRAVITATIONAL_CONSTANT_G",
    "MARS_SURFACE",
    "MOON_SURFACE",
    "SURFACE_GRAVITY_G",
    "Environment",
    "FrozenValue",
    "PhysicalSymbol",
    "ScopeMismatchError",
    "format_gravity_demo",
    "ObservedSkyPeriod",
    "RefinementError",
    "SkyObservation",
    "SkySeasonCaseResult",
    "StaticRangeMonth",
    "TemperatureRequiredError",
    "TraceStep",
    "check_energy_ledger_bfs",
    "check_landauer_erasure",
    "format_model_check_report",
    "format_sky_season_report",
    "landauer_floor_joules",
    "run_sky_season_battery",
]

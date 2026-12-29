"""
EXPERIMENTAL / NOT USABLE NOTICE
Status: EXPERIMENTAL / NOT USABLE until the sky-season test holds.
(The owner, voice, 2026-12-29: "we need to wait for it to be able to hold up
to the sky seasons".)
No Blood code is installed or vendored here. Stdlib Python only.
License: CC0 1.0 Universal (co-authored: JinnZ2 + Perplexity).

Named physical symbols and scope-checked frozen states.

A physical quantity is represented as a named programming symbol wrapping a
governing differential or field equation over explicit environment inputs,
never as a bare baked-in Earth constant. A fixed number is permitted only as
a FrozenValue carrying explicit where/when metadata and a scope predicate;
reading a FrozenValue outside its frozen scope fails loudly by raising
ScopeMismatchError.
"""

from __future__ import annotations

from dataclasses import dataclass
import math
from typing import Callable, Tuple


# CODATA 2018 / 2022 Newtonian constant of gravitation (m^3 kg^-1 s^-2),
# relative standard uncertainty 2.2e-5.
GRAVITATIONAL_CONSTANT_G: float = 6.67430e-11
GRAVITATIONAL_CONSTANT_SOURCE: str = "CODATA 2018/2022 (6.67430(15)e-11 m^3 kg^-1 s^-2)"

# CGPM 1901 conventional standard gravity at Earth sea level, 45 deg latitude.
EARTH_STANDARD_GRAVITY_M_PER_S2: float = 9.80665


class ScopeMismatchError(ValueError):
    """Raised loudly when a FrozenValue is read outside its frozen scope."""


@dataclass(frozen=True)
class Environment:
    """Explicit physical environment parameters for resolving a PhysicalSymbol."""

    body: str
    body_mass_kg: float
    body_radius_m: float
    altitude_m: float = 0.0
    latitude_deg: float | None = None

    def __post_init__(self) -> None:
        if not self.body or not self.body.strip():
            raise ValueError("body must be a non-empty string")
        if not math.isfinite(self.body_mass_kg) or self.body_mass_kg <= 0.0:
            raise ValueError(f"body_mass_kg must be finite and > 0, got {self.body_mass_kg!r}")
        if not math.isfinite(self.body_radius_m) or self.body_radius_m <= 0.0:
            raise ValueError(f"body_radius_m must be finite and > 0, got {self.body_radius_m!r}")
        if not math.isfinite(self.altitude_m) or (self.body_radius_m + self.altitude_m) <= 0.0:
            raise ValueError(
                f"body_radius_m + altitude_m must be finite and > 0, got "
                f"{self.body_radius_m!r} + {self.altitude_m!r}"
            )
        if self.latitude_deg is not None:
            if not math.isfinite(self.latitude_deg) or not (-90.0 <= self.latitude_deg <= 90.0):
                raise ValueError(f"latitude_deg must be in [-90, 90], got {self.latitude_deg!r}")


@dataclass(frozen=True)
class PhysicalSymbol:
    """
    A named programming symbol representing a physical quantity resolved from
    its governing relation and environment inputs, rather than a bare constant.
    """

    name: str
    quantity: str
    si_unit: str
    governing_relation: str
    required_inputs: Tuple[str, ...]
    sensitivity: str
    resolver: Callable[[Environment], float]

    def resolve(self, env: Environment) -> float:
        value = self.resolver(env)
        if not math.isfinite(value):
            raise ValueError(f"Symbol {self.name!r} resolved to non-finite value {value!r}")
        return value


@dataclass(frozen=True)
class FrozenValue:
    """
    A fixed numeric snapshot of a PhysicalSymbol, valid ONLY inside an
    explicitly declared frozen scope. Reading outside that scope fails loudly.
    """

    symbol: PhysicalSymbol
    value: float
    frozen_where: str
    frozen_when: str
    scope_predicate: Callable[[Environment], bool]
    scope_description: str

    def __post_init__(self) -> None:
        if not math.isfinite(self.value):
            raise ValueError(f"FrozenValue.value must be finite, got {self.value!r}")
        if not self.frozen_where.strip() or not self.frozen_when.strip():
            raise ValueError("FrozenValue requires non-empty frozen_where and frozen_when")

    def read(self, env: Environment) -> float:
        if not self.scope_predicate(env):
            raise ScopeMismatchError(
                f"FrozenValue for symbol '{self.symbol.name}' ({self.value} {self.symbol.si_unit}, "
                f"frozen at {self.frozen_where}, {self.frozen_when}) cannot be read in environment "
                f"(body={env.body!r}, altitude_m={env.altitude_m}, latitude_deg={env.latitude_deg!r}). "
                f"Valid scope: {self.scope_description}. "
                f"Use {self.symbol.name}.resolve(env) instead."
            )
        return self.value


def _resolve_surface_gravity(env: Environment) -> float:
    r = env.body_radius_m + env.altitude_m
    return GRAVITATIONAL_CONSTANT_G * env.body_mass_kg / (r * r)


SURFACE_GRAVITY_G = PhysicalSymbol(
    name="g",
    quantity="local gravitational acceleration",
    si_unit="m/s^2",
    governing_relation="g(r) = |nabla Phi| = G * M / (R + h)^2, from nabla^2 Phi = 4 * pi * G * rho",
    required_inputs=("body_mass_kg", "body_radius_m", "altitude_m"),
    sensitivity="dg/dh = -2 * G * M / (R + h)^3 = -2 * g / (R + h); dg/dM = G / (R + h)^2",
    resolver=_resolve_surface_gravity,
)


def _earth_sea_level_45deg_scope(env: Environment) -> bool:
    if env.body.strip().lower() != "earth":
        return False
    if abs(env.altitude_m) > 500.0:
        return False
    if env.latitude_deg is None or abs(abs(env.latitude_deg) - 45.0) > 1.0:
        return False
    return True


FROZEN_EARTH_STANDARD_G = FrozenValue(
    symbol=SURFACE_GRAVITY_G,
    value=EARTH_STANDARD_GRAVITY_M_PER_S2,
    frozen_where="Earth sea level, 45 deg latitude",
    frozen_when="CGPM 1901 standard gravity definition",
    scope_predicate=_earth_sea_level_45deg_scope,
    scope_description="body='Earth', |altitude_m| <= 500 m, |abs(latitude_deg) - 45| <= 1 deg",
)


# Reference planetary environments (NASA Planetary Fact Sheet mean parameters).
EARTH_SEA_LEVEL_45DEG = Environment(
    body="Earth",
    body_mass_kg=5.9722e24,
    body_radius_m=6.378137e6,  # WGS-84 equatorial radius -> g ~ 9.798 m/s^2
    altitude_m=0.0,
    latitude_deg=45.0,
)

MOON_SURFACE = Environment(
    body="Moon",
    body_mass_kg=7.342e22,
    body_radius_m=1.7374e6,
    altitude_m=0.0,
    latitude_deg=0.0,
)

MARS_SURFACE = Environment(
    body="Mars",
    body_mass_kg=6.4171e23,
    body_radius_m=3.3895e6,
    altitude_m=0.0,
    latitude_deg=0.0,
)


def format_gravity_demo() -> str:
    lines = [
        "EXPERIMENTAL / NOT USABLE — PhysicalSymbol & FrozenValue Demo (g)",
        f"Symbol: {SURFACE_GRAVITY_G.name} ({SURFACE_GRAVITY_G.quantity}, {SURFACE_GRAVITY_G.si_unit})",
        f"Governing relation: {SURFACE_GRAVITY_G.governing_relation}",
        f"Constant source: {GRAVITATIONAL_CONSTANT_SOURCE}",
        f"Required inputs: {', '.join(SURFACE_GRAVITY_G.required_inputs)}",
        f"Sensitivity: {SURFACE_GRAVITY_G.sensitivity}",
        "",
    ]
    for env in (EARTH_SEA_LEVEL_45DEG, MOON_SURFACE, MARS_SURFACE):
        resolved = SURFACE_GRAVITY_G.resolve(env)
        try:
            frozen = FROZEN_EARTH_STANDARD_G.read(env)
            frozen_status = f"ALLOWED ({frozen:.5f} m/s^2)"
        except ScopeMismatchError as exc:
            frozen_status = f"FAILED LOUDLY ({type(exc).__name__})"
        lines.append(
            f"- {env.body}: resolved g = {resolved:.4f} m/s^2 | frozen Earth g: {frozen_status}"
        )
    return "\n".join(lines)


if __name__ == "__main__":
    print(format_gravity_demo())

"""
EXPERIMENTAL / NOT USABLE NOTICE
Status: EXPERIMENTAL / NOT USABLE until the sky-season test holds.
No Blood code is installed or vendored here. Stdlib Python only.
License: CC0 1.0 Universal (co-authored: JinnZ2 + Perplexity).

Unit tests for PhysicalSymbol and FrozenValue (surface gravity g).
"""

from __future__ import annotations

import unittest

from experiments.blood_shapes.physical_symbol import (
    EARTH_SEA_LEVEL_45DEG,
    EARTH_STANDARD_GRAVITY_M_PER_S2,
    FROZEN_EARTH_STANDARD_G,
    MARS_SURFACE,
    MOON_SURFACE,
    SURFACE_GRAVITY_G,
    Environment,
    ScopeMismatchError,
    format_gravity_demo,
)


class TestPhysicalSymbolGravity(unittest.TestCase):
    def test_resolves_earth_moon_mars_from_environment_inputs(self) -> None:
        g_earth = SURFACE_GRAVITY_G.resolve(EARTH_SEA_LEVEL_45DEG)
        g_moon = SURFACE_GRAVITY_G.resolve(MOON_SURFACE)
        g_mars = SURFACE_GRAVITY_G.resolve(MARS_SURFACE)

        self.assertAlmostEqual(g_earth, 9.80, delta=0.05)
        self.assertAlmostEqual(g_moon, 1.62, delta=0.02)
        self.assertAlmostEqual(g_mars, 3.72, delta=0.03)

    def test_altitude_sensitivity_decreases_gravity(self) -> None:
        g_surface = SURFACE_GRAVITY_G.resolve(EARTH_SEA_LEVEL_45DEG)
        leo = Environment(
            body="Earth",
            body_mass_kg=EARTH_SEA_LEVEL_45DEG.body_mass_kg,
            body_radius_m=EARTH_SEA_LEVEL_45DEG.body_radius_m,
            altitude_m=400_000.0,
            latitude_deg=45.0,
        )
        g_leo = SURFACE_GRAVITY_G.resolve(leo)
        self.assertLess(g_leo, g_surface)
        self.assertAlmostEqual(g_leo, 8.68, delta=0.08)

    def test_frozen_earth_value_succeeds_in_matching_scope(self) -> None:
        val = FROZEN_EARTH_STANDARD_G.read(EARTH_SEA_LEVEL_45DEG)
        self.assertEqual(val, EARTH_STANDARD_GRAVITY_M_PER_S2)

    def test_frozen_earth_value_fails_loudly_on_mars_and_moon(self) -> None:
        with self.assertRaises(ScopeMismatchError):
            FROZEN_EARTH_STANDARD_G.read(MARS_SURFACE)
        with self.assertRaises(ScopeMismatchError):
            FROZEN_EARTH_STANDARD_G.read(MOON_SURFACE)

    def test_frozen_earth_value_fails_loudly_at_high_altitude_or_wrong_latitude(self) -> None:
        everest = Environment(
            body="Earth",
            body_mass_kg=EARTH_SEA_LEVEL_45DEG.body_mass_kg,
            body_radius_m=EARTH_SEA_LEVEL_45DEG.body_radius_m,
            altitude_m=8848.0,
            latitude_deg=45.0,
        )
        equator = Environment(
            body="Earth",
            body_mass_kg=EARTH_SEA_LEVEL_45DEG.body_mass_kg,
            body_radius_m=EARTH_SEA_LEVEL_45DEG.body_radius_m,
            altitude_m=0.0,
            latitude_deg=0.0,
        )
        with self.assertRaises(ScopeMismatchError):
            FROZEN_EARTH_STANDARD_G.read(everest)
        with self.assertRaises(ScopeMismatchError):
            FROZEN_EARTH_STANDARD_G.read(equator)

    def test_environment_rejects_nonpositive_mass_or_radius(self) -> None:
        with self.assertRaises(ValueError):
            Environment(body="Invalid", body_mass_kg=0.0, body_radius_m=1.0)
        with self.assertRaises(ValueError):
            Environment(body="Invalid", body_mass_kg=1.0, body_radius_m=-5.0)

    def test_demo_output_contains_experimental_banner_and_bodies(self) -> None:
        out = format_gravity_demo()
        self.assertIn("EXPERIMENTAL / NOT USABLE", out)
        self.assertIn("Earth", out)
        self.assertIn("Moon", out)
        self.assertIn("Mars", out)
        self.assertIn("FAILED LOUDLY", out)


if __name__ == "__main__":
    unittest.main()

"""Tests for the monotile runs: exact/monotile.py, exact/biprism.py, toolkit/tilings.py and the
experiments monotile_battery, monotile_lift, monotile_physics. CC0. Co-authored."""
import json
import unittest
from fractions import Fraction

import _path  # noqa: F401
import monotile_lift as L
import monotile_physics as P
from exact import biprism, monotile as M
from toolkit import tilings as T

ROOT = _path.ROOT


def run(name):
    return json.loads((ROOT / "runs" / f"{name}.json").read_text())


class TestTiles(unittest.TestCase):
    def test_hat_counts_and_certificate(self):
        for lv, n, r in ((0, 4, 1), (1, 25, 3), (2, 169, 22)):
            h = M.address_hats(M.hat_patch(lv))
            self.assertEqual((len(h), sum(t["flip"] for t in h)), (n, r))
            c = M.patch_certificate([M.ccw(t) for t in h])
            self.assertTrue(c["tiles_without_gap_or_overlap"])
            self.assertEqual(c["euler_V_minus_E_plus_F"], 1)

    def test_spectre_counts_and_one_hand(self):
        for lv, n in ((1, 9), (2, 71), (3, 559)):
            s = M.spectre_patch(lv)
            self.assertEqual(len(s), n)
            self.assertEqual(len({t["flip"] for t in s}), 1)
            self.assertTrue(M.patch_certificate([M.ccw(t) for t in s])["tiles_without_gap_or_overlap"])

    def test_certificate_refuses_a_shifted_tile(self):
        polys = [M.ccw(t) for t in M.spectre_patch(1)]
        polys[4] = [M.a_add(p, (1, 0, 0, 0)) for p in polys[4]]
        self.assertFalse(M.patch_certificate(polys)["tiles_without_gap_or_overlap"])

    def test_same_tile_repeats_when_the_mirror_is_allowed(self):
        c = T.periodic_spectre_cell()
        self.assertIsNotNone(c)
        self.assertNotEqual(c["t1"], c["t2"])


class TestLift(unittest.TestCase):
    def test_hidden_place_stays_bounded(self):
        def spread(n, c):
            h = M.address_hats(M.hat_patch(n))
            z = [L.star(p, c) for t in h for p in t["addr"]]
            g = sum(z) / len(z)
            return max(abs(q - g) for q in z)
        good, bad = L.cw_hat(1), L.cw_hat(-1)
        self.assertLess(spread(3, good) / spread(2, good), 1.2)
        self.assertGreater(spread(3, bad) / spread(2, bad), 1.8)


class TestBiprism(unittest.TestCase):
    def test_fills_space_and_swapped_turn_does_not(self):
        self.assertEqual(biprism.euler()[3], 2)
        self.assertEqual([biprism.common_index(m) for m in range(4)], [1, 5, 25, 125])
        pts = [(Fraction(i * 7 + 1, 11), Fraction(i * 5 + 2, 13), Fraction(i % 17 + 1, 19) * 4 - 2) for i in range(40)]
        self.assertTrue(all(biprism.cover(p, range(-3, 5)) in (1, None) for p in pts))
        self.assertTrue(any(biprism.cover(p, range(-3, 5), biprism.SWAPPED) not in (1, None) for p in pts))


class TestPhysics(unittest.TestCase):
    def test_zero_states_match_the_published_counts(self):
        # arXiv:2307.11054: 8 zero states with no field, 22 with half a flux quantum a tile (169 hats)
        h = M.address_hats(M.hat_patch(2))
        f = T.from_addresses("x", h, 1.0, T.S3)
        r = P.zero_states(f.polys, f.pos)
        self.assertTrue(r["every_tile_has_odd_sign"])
        self.assertEqual((r["no_field"], r["half_flux"]), ([8], [22]))

    def test_nullity_small(self):
        square = {0: {1: 1, 3: 1}, 1: {0: 1, 2: 1}, 2: {1: 1, 3: 1}, 3: {2: 1, 0: 1}}
        self.assertEqual(P.nullity(square, P.PRIMES[0]), 2)
        square[0][1] = square[1][0] = -1
        self.assertEqual(P.nullity(square, P.PRIMES[0]), 0)

    def test_one_contradiction_per_odd_tile(self):
        m = P.m2(True)
        for nm in ("hat", "spectre"):
            r = m[nm]
            self.assertEqual(r["contradictions_found_while_joining"], r["inner_special_tiles"])
            self.assertEqual(r["contradicting_and_special"], r["inner_special_tiles"])
            self.assertGreater(r["inner_special_tiles"], 5)
        self.assertEqual(m["spectre_shape_periodic"]["contradictions_found_while_joining"], 0)

    def test_kite_grid(self):
        cells = P.pieces()
        self.assertEqual({k: len(v) for k, v in cells.items()}, {"hat": 8, "hexagon": 6, "rhombus": 6, "chevron": 12})
        for k in range(6):
            for d in P.kite_neighbours((2, -1, k)):
                self.assertIn((2, -1, k), P.kite_neighbours(d))
        self.assertEqual(len(P.orientations(cells["hat"])), 12)
        c = (1, 2, 3)
        for _ in range(6):
            c = P.turn60(c)
        self.assertEqual((c, P.flip(P.flip(c))), ((1, 2, 3), (1, 2, 3)))

    def test_hexagons_settle_with_no_gap(self):
        self.assertEqual(P.pour(P.pieces()["hexagon"], 8, 40, False, 0)["fill"], 1.0)

    def test_lean_of_an_even_sheet_is_zero(self):
        self.assertLess(P.lean([[3, 1, 0], [1, 3, 0], [0, 0, 1]])["worst_lean"], 1e-12)
        self.assertGreater(P.lean([[3, 1, .5], [1, 2, 0], [.5, 0, 1]])["worst_lean"], 0.1)


class TestRecords(unittest.TestCase):
    def test_predictions_name_every_family_and_every_row_is_filled(self):
        pre = json.loads((ROOT / "docs/prereg/prereg_monotile_2026-12-29.json").read_text())
        names = {f"F{i:02d}" for i in range(1, 21)} | {f"P{i:02d}" for i in range(1, 13)}
        self.assertEqual(set(pre["families"]) | set(pre["principles"]), names)
        v = run("monotile_battery_seed0")["outputs"]["verdicts"]
        for floor, row in v.items():
            self.assertEqual(set(row) & names, names, floor)
            self.assertTrue(all(x["verdict"] in ("HOLDS", "BREAKS", "NOT_APPLICABLE", "NOT_RUN") for x in row.values()))

    def test_runs_leave_the_human_slot_empty(self):
        for n in ("battery", "lift", "bridge", "physics"):
            self.assertIsNone(run(f"monotile_{n}_seed0")["human_interest"])


if __name__ == "__main__":
    unittest.main()

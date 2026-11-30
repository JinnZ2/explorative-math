"""Tests for experiments/rounding_bound.py. CC0. Co-authored (JinnZ2, Perplexity)."""
import unittest

import _path  # noqa: F401
import rounding_bound as RB
import wythoff_residual as W


class Sweep(unittest.TestCase):
    def setUp(self):
        self.roots = W.simple_roots(W.GROUPS["B4"])
        self.p = W.solve(self.roots, [0.5, 0, 0, 0])

    def test_safe_window(self):
        for d in (1, 6, 9):
            self.assertEqual(RB.orbit_at(self.p, self.roots, d), 16)

    def test_d0_merges(self):
        # +-0.5 both round to 0: the lower edge of the law needs d >= 1
        self.assertLess(RB.orbit_at(self.p, self.roots, 0), 16)

    def test_drift_is_float_scale(self):
        pts, s, _ = RB.orbit_with_drift(self.p, self.roots)
        self.assertEqual(len(pts), 16)
        self.assertLess(s, 1e-12)

    def test_inventory(self):
        inv = RB.inventory()
        self.assertTrue(inv)
        self.assertTrue(all({"file", "line", "text"} <= set(x) for x in inv))


if __name__ == "__main__":
    unittest.main()

"""Tests for experiments/field_inverse_tools.py. CC0. Co-authored."""
import math
import unittest

import _path  # noqa: F401
import field_inverse_tools as T
from field import hexsheet as H


class Tools(unittest.TestCase):
    def test_fit_recovers_exact_synthetic(self):
        v = [x / 4.0 for x in range(-20, 21)]
        y = [0.02 * 1.0 * math.tanh(x / 1.0) for x in v]
        a, r = T._fit_s(v, y, 1.0)
        self.assertAlmostEqual(a, 0.02, places=9)
        self.assertLess(r, 1e-12)

    def test_noise_gives_no_rule(self):
        sh = H.cells(T.RADIUS)
        f = H.gradient_field(sh, 0.5)
        n = sum(1 for k in range(10) if T.rule_readout(sh, f, T.noise_pos(sh, k))["verdict"] == "NO_RULE")
        self.assertGreaterEqual(n, 9)

    def test_ideal_sheet_has_zero_table(self):
        sh = H.cells(3)
        f = H.uniform_field(sh, 0.0)
        pos = {c: H.ideal_xy(c) for c in sh}
        t = T.difference_table(sh, f, pos)
        self.assertEqual(t["max_abs_displacement"], 0.0)
        self.assertLess(t["max_abs_size_response_interior"], 1e-12)


if __name__ == "__main__":
    unittest.main()

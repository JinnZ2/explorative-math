"""Tests for experiments/alternation.py. CC0. Co-authored (JinnZ2, Perplexity)."""
import unittest

import _path  # noqa: F401
import alternation as AX


class Defined(unittest.TestCase):
    def test_rule(self):
        self.assertTrue(AX.defined("B4", {0}))          # even branch at the ring
        self.assertFalse(AX.defined("A4", {0}))         # odd branch joins ringed, unringed
        self.assertTrue(AX.defined("A4", {0, 1, 2, 3}))


class Solve(unittest.TestCase):
    def test_snub_24_cell_from_F4(self):
        f = AX.solve_form("F4", {0, 1})
        self.assertLess(f["residual"], 1e-9)
        pts, _, clash = AX.even_orbit(f["p"], f["roots"], {0, 1})
        self.assertEqual(len(pts), 96)
        self.assertFalse(clash)

    def test_demitesseract_is_16_cell(self):
        f = AX.solve_form("B4", {0})
        pts, _, _ = AX.even_orbit(f["p"], f["roots"], {0})
        self.assertEqual(len(pts), 8)

    def test_A4_omnisnub_misses_equal_edges(self):
        self.assertGreater(AX.solve_form("A4", {0, 1, 2, 3})["residual"], 0.01)


if __name__ == "__main__":
    unittest.main()

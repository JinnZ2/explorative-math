"""Tests for experiments/cell_reading.py. CC0. Co-authored (JinnZ2, Perplexity)."""
import unittest

import _path  # noqa: F401
import cell_reading as CR
import wythoff_residual as W
from toolkit import cells


class Classes(unittest.TestCase):
    def test_cls(self):
        base = {"uniform_reading": False, "closed": True, "one_profile": True,
                "edge_lengths": [1.0]}
        self.assertEqual(CR.cls(dict(base, uniform_reading=True)), "uniform")
        self.assertEqual(CR.cls(base), "equal edges, one profile")
        self.assertEqual(CR.cls(dict(base, edge_lengths=[0.618, 1.0])), "neither")

    def test_disjoint_ksets(self):
        sets = [{1, 2}, {3}, {2, 4}, {5}]
        self.assertEqual(CR.disjoint_ksets(sets, 2), [(0, 1), (0, 3), (1, 2), (1, 3), (2, 3)])


class Control(unittest.TestCase):
    def test_24_cell_reads_24_octahedra(self):
        r = cells.read(W.wythoff("F4", {0}))
        self.assertTrue(r["uniform_reading"])
        self.assertEqual(r["cells"], 24)
        self.assertEqual(r["cell_kinds"][0]["vertices"], 6)
        self.assertEqual(r["euler"], 0)


if __name__ == "__main__":
    unittest.main()

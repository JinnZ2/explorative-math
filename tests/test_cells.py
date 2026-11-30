"""Tests for toolkit/cells.py. CC0. Co-authored (JinnZ2, Perplexity)."""
import itertools
import unittest

import _path  # noqa: F401
from toolkit import cells


def tesseract():
    return [list(v) for v in itertools.product((0.5, -0.5), repeat=4)]


def cell16():
    out = []
    for i in range(4):
        for s in (1.0, -1.0):
            v = [0.0] * 4
            v[i] = s
            out.append(v)
    return out


class Read(unittest.TestCase):
    def test_tesseract(self):
        r = cells.read(tesseract())
        self.assertEqual((r["cells"], r["faces"], r["edges"]), (8, 24, 32))
        self.assertTrue(r["closed"])
        self.assertEqual(r["euler"], 0)
        self.assertTrue(r["uniform_reading"])

    def test_16_cell(self):
        r = cells.read(cell16())
        self.assertEqual((r["cells"], r["faces"], r["edges"]), (16, 32, 24))
        self.assertTrue(r["uniform_reading"])
        self.assertEqual(r["cell_kinds"][0]["vertices"], 4)

    def test_attempts_listed(self):
        r = cells.read(cell16(), widen_to=3)
        self.assertEqual(r["attempts"][0]["shells"], 2)

    def test_one_profile_breaks_on_a_moved_point(self):
        pts = tesseract()
        pts[0] = [0.6, 0.5, 0.5, 0.4]
        self.assertFalse(cells.one_profile(pts))


if __name__ == "__main__":
    unittest.main()

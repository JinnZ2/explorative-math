"""Tests for experiments/wythoff_rank5.py. CC0. Co-authored (JinnZ2, Perplexity)."""
import math
import unittest

import _path  # noqa: F401
import wythoff_rank5 as R


class Roots(unittest.TestCase):
    def test_gram(self):
        for g, cox in R.GROUPS5.items():
            r = R.roots_n(cox, 5)
            for i in range(5):
                for j in range(5):
                    want = 1.0 if i == j else -math.cos(math.pi / cox.get((min(i, j), max(i, j)), 2))
                    self.assertAlmostEqual(sum(a * b for a, b in zip(r[i], r[j])), want, places=12)


class Orbits(unittest.TestCase):
    def count(self, g, rings):
        roots = R.roots_n(R.GROUPS5[g], 5)
        return len(R.orbit(R.solve(roots, [0.5 if i in rings else 0 for i in range(5)]), roots))

    def test_regular(self):
        self.assertEqual(self.count("A5", {0}), 6)
        self.assertEqual(self.count("B5", {0}), 32)
        self.assertEqual(self.count("B5", {4}), 10)
        self.assertEqual(self.count("D5", {3}), 16)

    def test_prism_doubles(self):
        self.assertEqual(len(R.prism([[0, 0, 0, 0], [1, 0, 0, 0]])), 4)

    def test_alternation_rule(self):
        self.assertTrue(R.alt_defined(R.GROUPS5["B5"], 5, {0}))
        self.assertFalse(R.alt_defined(R.GROUPS5["A5"], 5, {0}))


class SmallRun(unittest.TestCase):
    def test_K1(self):
        out = R.run(small=True)
        self.assertEqual(out["expectations"]["K1"]["verdict"], "holds")
        self.assertEqual(out["per_group_new"], {"A5": 19, "B5": 31, "D5": 8})


if __name__ == "__main__":
    unittest.main()

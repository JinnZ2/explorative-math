"""Tests for experiments/wythoff_residual.py. CC0. Co-authored (JinnZ2, Perplexity)."""
import math
import unittest

import _path  # noqa: F401
import emlib
import wythoff_residual as W


class Roots(unittest.TestCase):
    def test_unit_roots_and_gram(self):
        for name, cox in W.GROUPS.items():
            r = W.simple_roots(cox)
            for i in range(4):
                self.assertAlmostEqual(W.dot(r[i], r[i]), 1.0, places=12)
                for j in range(i + 1, 4):
                    m = cox.get((i, j), 2)
                    self.assertAlmostEqual(W.dot(r[i], r[j]), -math.cos(math.pi / m),
                                           places=12, msg=name)


class Wythoff(unittest.TestCase):
    def test_regular_counts(self):
        self.assertEqual(len(W.wythoff("A4", {0})), 5)
        self.assertEqual(len(W.wythoff("B4", {0})), 16)    # tesseract (ring at the 4 end)
        self.assertEqual(len(W.wythoff("B4", {3})), 8)     # 16-cell
        self.assertEqual(len(W.wythoff("F4", {0})), 24)

    def test_unit_edges(self):
        for g in ("A4", "B4", "F4"):
            for rings in ({0}, {1}, {0, 3}, {0, 1, 2, 3}):
                self.assertAlmostEqual(W.shortest(W.wythoff(g, rings)), 1.0, places=9)

    def test_orbit_sizes_divide_group_order(self):
        for g in ("A4", "B4", "D4", "F4"):
            for rings in ({0}, {1, 2}, {0, 1, 2, 3}):
                self.assertEqual(W.ORDER[g] % len(W.wythoff(g, rings)), 0)


class Cell600(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.v = W.cell600()

    def test_vertices(self):
        self.assertEqual(len(self.v), 120)
        for p in self.v:
            self.assertAlmostEqual(W.dot(p, p), 1.0, places=12)
        self.assertAlmostEqual(W.shortest(self.v), 1 / W.PHI, places=12)

    def test_families(self):
        nt, nconj, cells = W.inscribed_24_cells(self.v)
        self.assertEqual((nt, nconj, len(cells)), (24, 5, 25))
        for c in cells:
            self.assertEqual(W.signature([self.v[i] for i in c]), W.signature(W.P24))
        rings, pairs = W.decagons(self.v)
        self.assertEqual((len(rings), len(pairs)), (72, 36))
        self.assertTrue(all(len(r) == 10 for r in rings))

    def test_diminished(self):
        _, _, cells = W.inscribed_24_cells(self.v)
        rings, pairs = W.decagons(self.v)
        snub = W.minus(self.v, set(cells[0]))
        a, b = pairs[0]
        gap = W.minus(self.v, set(rings[a]) | set(rings[b]))
        self.assertEqual((len(snub), len(gap)), (96, 100))
        self.assertEqual(W.profile_count(snub)[0], 1)
        self.assertEqual(W.profile_count(gap)[0], 1)


class Run(unittest.TestCase):
    def test_small_run_writes_a_valid_record(self):
        out = W.run(small=True)
        self.assertEqual(set(out["expectations"]), set(W.EXPECTATIONS))
        for k in ("E1", "E2"):
            self.assertEqual(out["expectations"][k]["verdict"], "not interpretable atm")
        fails = {k for k, c in out["expectations"].items() if c["verdict"] == "fails"}
        self.assertEqual(fails, {n["from"] for n in out["next_starting_points"]})
        emlib.check_run({"params": {}, "outputs": out, "angles": None, "human_interest": None,
                         "ai_interest": W.AI_INTEREST, "compressibility": None,
                         "nature_match": None, "divergence_note": None})

    def test_logged_runs_keep_their_mismatches(self):
        rec = emlib.load_run(emlib.RUNS / "wythoff_residual_seed0.json")
        self.assertIsNone(rec["human_interest"])
        got = {n["from"] for n in rec["outputs"]["next_starting_points"]}
        self.assertEqual(got, {"E1", "E9", "E11"})
        rec6 = emlib.load_run(emlib.RUNS / "wythoff_residual_key6_seed0.json")
        self.assertEqual({n["from"] for n in rec6["outputs"]["next_starting_points"]},
                         {"E1", "E9"})


if __name__ == "__main__":
    unittest.main()

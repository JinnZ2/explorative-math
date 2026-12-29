"""Tests for experiments/abc_cut_project.py. CC0. Co-authored (JinnZ2, Claude)."""
import math
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "experiments"))
import abc_cut_project as acp  # noqa: E402


class TestControl(unittest.TestCase):
    def test_fibonacci_two_gaps_ratio_tau(self):
        pts = acp.fibonacci_model_set(500)
        gl = acp.gap_lengths(pts)
        self.assertEqual(len(gl), 2)
        self.assertAlmostEqual(gl[1]["length"] / gl[0]["length"], acp.TAU, places=9)

    def test_fibonacci_density(self):
        pts = acp.fibonacci_model_set(2000)
        self.assertLess(abs(len(pts) / 2000 - acp.TAU / math.sqrt(5)), 0.01)


class TestSmooth(unittest.TestCase):
    def test_every_smooth_number_once(self):
        pts = acp.smooth_integers(math.log(1000))
        ns = sorted(n for n, _ in pts)
        brute = [n for n in range(1, 1001)
                 if all(p in acp.SMOOTH_PRIMES for p in self._primes(n))]
        self.assertEqual(ns, brute)

    @staticmethod
    def _primes(n):
        out, p = [], 2
        while p * p <= n:
            while n % p == 0:
                out.append(p)
                n //= p
            p += 1
        if n > 1:
            out.append(n)
        return out

    def test_exponents_rebuild_n(self):
        for n, (a, b, c, d) in acp.smooth_integers(10):
            self.assertEqual(n, 2 ** a * 3 ** b * 5 ** c * 7 ** d)

    def test_log_gap_exact(self):
        self.assertAlmostEqual(acp.log_gap(4374, 4375), math.log(4375 / 4374), places=15)


class TestAbcLine(unittest.TestCase):
    def test_matches_bd_count(self):
        out = acp.part_C({"abc_T": (1000, 10000)})
        self.assertEqual(out["rows"][-1]["q_above_1"], 78)
        self.assertEqual(out["P4"], "HOLDS")

    def test_shadow_sum_and_radical(self):
        spf = acp.spf_sieve(100)
        a, b, c, r, ps = acp.shadow(2, spf)
        self.assertEqual((a, b, c, r), (1, 8, 9, 6))
        a, b, c, r, ps = acp.shadow(49, spf)
        self.assertEqual((a, b, c), (24 ** 2, 49, 25 ** 2))
        self.assertEqual(r, 2 * 3 * 5 * 7)


class TestTouchPoint(unittest.TestCase):
    def test_pair_4374_4375(self):
        t = acp.abc_of_pair(4374, 4375)
        self.assertEqual((t["a"], t["b"], t["c"], t["rad"]), (4374, 1, 4375, 210))
        self.assertTrue(t["q_above_1"])

    def test_small_run_verdicts(self):
        out = acp.run(acp.SMALL)
        self.assertEqual(out["A_control"]["P1"], "HOLDS")
        self.assertEqual(out["B_smooth"]["P2"], "HOLDS")
        self.assertEqual(out["B_smooth"]["P3"], "HOLDS")
        self.assertTrue(out["D_explore_touch_point"]["windows_below_cut_all_q_above_1"])


class TestSevenD(unittest.TestCase):
    def test_consecutive_17_smooth_pairs(self):
        ns, _ = acp.sorted_smooth(math.log(400000), acp.PRIMES_7D)
        pairs = [(a, b) for a, b in zip(ns, ns[1:]) if b - a == 1]
        self.assertEqual(len(pairs), 108)            # OEIS A002071, 7th term
        self.assertEqual(pairs[-1], (336140, 336141))  # OEIS A002072, 7th term

    def test_consecutive_7_smooth_pairs(self):
        ns, _ = acp.sorted_smooth(math.log(10000))
        pairs = [(a, b) for a, b in zip(ns, ns[1:]) if b - a == 1]
        self.assertEqual(len(pairs), 23)             # OEIS A002071, 4th term
        self.assertEqual(pairs[-1], (4374, 4375))    # OEIS A002072, 4th term

    def test_new_top_triple(self):
        t = acp.abc_of_pair(5 ** 11 * 13 ** 2, 2 ** 8 * 3 ** 8 * 17 ** 3)
        self.assertEqual(t["b"], 283)
        self.assertEqual(t["rad"], 2 * 3 * 5 * 13 * 17 * 283)
        self.assertGreater(t["q"], 1.58)

    def test_lattice_share(self):
        e = acp.lattice_share(10000, (acp.SMOOTH_PRIMES, acp.PRIMES_7D))
        self.assertEqual(e["q_above_1"], 78)
        self.assertEqual(e["held_by_lattice"]["4"]["t"], [2, 8, 49])
        self.assertEqual(e["held_by_lattice"]["7"]["count"], 7)

    def test_small_7d_verdicts(self):
        out = acp.run7(acp.SMALL)
        self.assertEqual(out["predictions"]["Q1"], "HOLDS")
        self.assertEqual(out["predictions"]["Q2"], "HOLDS")
        self.assertTrue(out["D_touch_point_7d"]["windows_below_cut_all_q_above_1"])


if __name__ == "__main__":
    unittest.main()

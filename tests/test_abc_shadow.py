"""Tests for experiments/abc_shadow.py. CC0. Co-authored."""
import math
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "experiments"))
import abc_shadow as X  # noqa: E402

OUT = X.run(0, small=True)
SPF = X.spf_sieve(5000)


class TestPolynomial(unittest.TestCase):
    def test_mason_stothers_equality(self):
        P = OUT["P"]
        self.assertTrue(P["a_plus_b_equals_c"])
        self.assertTrue(P["gcd_ab_is_1"] and P["gcd_bc_is_1"] and P["gcd_ac_is_1"])
        self.assertEqual((P["deg_rad_abc"], P["max_deg"], P["mason_stothers_slack"]), (3, 2, 0))
        self.assertEqual(P["rad_abc"], ["0", "-4", "0", "4"])      # 4t^3 - 4t = 4(t-1)t(t+1)
        self.assertTrue(P["lift_holds"])


class TestLine(unittest.TestCase):
    def test_small_cases(self):
        p = X.read_point(2, 1, SPF)
        self.assertEqual((p["x"], p["z"], p["y"], p["rad"]), (1, 8, 3, 6))
        p = X.read_point(8, 1, SPF)
        self.assertEqual((p["x"], p["z"], p["y"], p["rad"], p["g"]), (7, 32, 9, 42, 1))
        p = X.read_point(3, 1, SPF)                    # odd t: g = 4, 1 + 3 = 4
        self.assertEqual((p["g"], p["x"], p["z"], p["y"]), (4, 1, 3, 2))
        self.assertFalse(X.read_point(4, 1, SPF)["flags"][0])   # 9 + 16 = 25, rad 30

    def test_gcd_by_parity(self):
        for t in range(2, 400):
            self.assertEqual(X.read_point(t, 1, SPF)["g"], 4 if t % 2 else 1)

    def test_criterion_and_flags_exact(self):
        L = OUT["L"]
        self.assertEqual(L["criterion_or_coprimality_failures"], [])
        self.assertEqual(L["unreduced_rad_differs_from_reduced"], [])
        for r in L["rows"]:
            t, rad, q, above = r[0], r[5], r[6], r[7]
            y = r[4]
            self.assertEqual(above, y * y > rad)
            if abs(q - 1) > 1e-12:
                self.assertEqual(above, q > 1)

    def test_powers_of_8(self):
        self.assertTrue(all(d["rad_upper_bound_below_c"] and d["nine_divides_t_minus_1_or_t_plus_1"]
                            for d in OUT["L8"]))
        hits = {h["t"] for h in OUT["L"]["hits"]}
        self.assertTrue({8, 64, 512} <= hits)


class TestSurface(unittest.TestCase):
    def test_checks_pass(self):
        S = OUT["S"]
        self.assertEqual(S["criterion_or_coprimality_failures"], [])
        self.assertEqual(S["stern_brocot_walk_failures"], [])
        self.assertEqual(S["berggren_failures"], [])

    def test_stern_brocot(self):
        sb = X.stern_brocot(5, 3)
        self.assertEqual(sb["cf"], [1, 1, 2])
        self.assertEqual(sb["word"], "RLR")
        self.assertEqual(X.stern_brocot_walk("RLR"), (5, 3))
        self.assertEqual(X.stern_brocot(7, 1)["word"], "RRRRRR")

    def test_berggren(self):
        self.assertEqual(X.rowmul((3, 4, 5), X.HALL["U"]), (5, 12, 13))
        self.assertEqual(X.rowmul((3, 4, 5), X.HALL["A"]), (21, 20, 29))
        self.assertEqual(X.rowmul((3, 4, 5), X.HALL["D"]), (15, 8, 17))
        bp = X.berggren_path(7, 24, 25)
        self.assertEqual(bp["word"], "UU")
        self.assertEqual(X.berggren_rebuild(bp["word"]), (7, 24, 25))
        self.assertEqual(X.berggren_path(3, 4, 5)["length"], 0)


class TestOutside(unittest.TestCase):
    def test_counts_match_carried_table(self):
        E = OUT["E"]
        for dec, row in E["carried_R9"].items():
            if dec in E["counts_by_c_below"]:
                self.assertEqual(list(E["counts_by_c_below"][dec].values()), row)

    def test_line_membership_both_squares(self):
        # both addends square: the line's x^2 may be the larger one (GPT, WO-ABCREVIEW1 E1)
        E = X.enum_part(10000, X.spf_sieve(10001))
        on = {(d["a"], d["b"], d["c"]): d["on_line"] for d in E["triples"]}
        for tri in ((49, 576, 625), (81, 1600, 1681), (256, 3969, 4225)):
            self.assertTrue(on[tri], tri)
        self.assertEqual((E["n_found"], E["n_on_surface"], E["n_on_line"]), (120, 44, 10))

    def test_family(self):
        self.assertTrue(all(f["c_gt_rad"] for f in OUT["F"]))
        self.assertEqual([f["n"] for f in OUT["F"] if f["on_line"]], [1])


class TestPictures(unittest.TestCase):
    def test_png(self):
        I = OUT["I"]
        for name, data in I["files"].items():
            self.assertTrue(data.startswith(b"\x89PNG\r\n\x1a\n"))
            w, h = X.png_read_size(data)
            self.assertEqual((w, h), (I["sizes"][name]["w"], I["sizes"][name]["h"]))

    def test_tree_nodes_are_surface_points(self):
        lv = X.tree_nodes(5)
        self.assertEqual([len(x) for x in lv], [1, 2, 4, 8, 16, 32])
        for level in lv:
            vals = [n["u"] / n["v"] for n in level]
            self.assertEqual(vals, sorted(vals))
            for n in level:
                self.assertEqual(math.gcd(n["u"], n["v"]), 1)
                self.assertEqual(X.stern_brocot(n["u"], n["v"])["word"], n["word"])


if __name__ == "__main__":
    unittest.main()

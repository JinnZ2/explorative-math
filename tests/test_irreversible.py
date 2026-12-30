"""Tests for experiments/irreversible.py. CC0. Co-authored. About 8 seconds."""
import math
import unittest
from fractions import Fraction as Fr

import _path  # noqa: F401
import emlib
import irreversible as I


def quiet(*a, **k):
    pass


class Exact(unittest.TestCase):
    def test_two_pasts_one_present_by_hand(self):
        g = lambda w, e: w - e * (w ** 3 - w)
        self.assertEqual(g(Fr(1), Fr(1, 6)), 1)
        self.assertEqual(g(Fr(2), Fr(1, 6)), 1)          # 2 - (8 - 2)/6
        self.assertNotEqual(g(Fr(1), Fr(1, 11)), g(Fr(2), Fr(1, 11)))

    def test_step_below_one_over_curvature_keeps_order(self):
        e = Fr(1, 11)                                      # |3 w^2 - 1| <= 11 on [-2, 2]
        g = [w - e * (w ** 3 - w) for w in (Fr(k, 50) - 2 for k in range(201))]
        self.assertTrue(all(b > a for a, b in zip(g, g[1:])))


class Heat(unittest.TestCase):
    def test_reset_stays_above_the_floor_and_known_bit_goes_to_zero(self):
        blank, known = I.e5(quiet, n=600, times=(16, 256))
        self.assertTrue(all(row[1] > math.log(2) for row in blank))
        self.assertLess(blank[-1][1] - math.log(2), .05)
        self.assertLess(known[-1][1], .03)

    def test_left_alone_record_goes_without_heat(self):
        for _, _, bits, heat, gained in I.e6(quiet):
            self.assertLess(bits, 1e-3)
            self.assertLess(abs(heat), .01)
            self.assertLess(abs(gained - math.log(2)), .01)


class Net(unittest.TestCase):
    def test_small_steps_run_back_and_rounding_breaks_it(self):
        arms = [a for a in I.ARMS if a[0] in ("step 0.03, 700 steps", "step 0.03, weights rounded to 2^-12")]
        res, _ = I.e8(quiet, 1, arms)
        whole, rounded = (res[a[0]][0] for a in arms)
        self.assertEqual(whole[2], 1)                      # all eight old facts back
        self.assertLess(whole[3], 1e-3)
        self.assertGreater(rounded[3], 1e-3)

    def test_e8_pair_in_the_run_file_lands_on_one_net(self):
        rows = emlib.load_run(emlib.RUNS / "irreversible_seed0.json")["outputs"]["e8"][0]["step 0.1, 210 steps"]
        before, _, undone, apart, landing = rows[6]
        self.assertEqual((before, undone), (1, .625))      # 8 of 8 and 5 of 8
        self.assertAlmostEqual(apart, 2.0, places=2)
        self.assertLess(landing, 1e-9)


class Ring(unittest.TestCase):
    def test_full_record_brings_it_back(self):
        _, got = I.e9(quiet, 1000, rings=2)
        self.assertEqual(got[0], 1)
        self.assertLess(abs(got[1]), .2)


class CommandLine(unittest.TestCase):
    def test_unknown_part_is_refused(self):
        self.assertEqual(I.main(["e99"]), 2)


if __name__ == "__main__":
    unittest.main()

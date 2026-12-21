"""Tests for experiments/number_shape.py (be). CC0. Co-authored.

Two kinds of test here: the encodings themselves, and whether each measure
measures what it says it measures (the counter counts the remainder operations
of the one routine; the bit measure is the bit length of what the form stores;
the two radical routes agree)."""
import math
import random
import unittest

import _path  # noqa: F401
import number_shape as N
from exact import clifford as cl

OUT = N.run(0, small=True)
SPF = N.spf_sieve(2100)


class TestDigitSpread(unittest.TestCase):
    def test_round_trip_in_range(self):
        for n in (0, 1, 9, 10, 1234, 99999, 10 ** 7 + 3):
            mv, carry = N.e1_encode(n, 10)
            self.assertEqual(carry, 0)
            self.assertEqual(N.e1_decode(mv, 10), n)

    def test_capacity_boundary_is_data_not_an_error(self):
        cap = 10 ** cl.SIZE
        mv, carry = N.e1_encode(cap, 10)
        self.assertNotEqual(carry, 0)
        self.assertNotEqual(N.e1_decode(mv, 10), cap)
        self.assertEqual(N.e1_decode(mv, 10), 0)

    def test_digits_land_in_the_blades(self):
        mv, _ = N.e1_encode(4321, 10)
        self.assertEqual(mv.to_list()[:4], [1, 2, 3, 4])

    def test_product_is_not_multiplication(self):
        a, b = 37, 43
        ma, _ = N.e1_encode(a, 10)
        mb, _ = N.e1_encode(b, 10)
        self.assertNotEqual(N.e1_decode(ma * mb, 10), a * b)

    def test_scalar_factor_is_the_case_that_does_decode(self):
        """The decode is linear, so a factor below the base sits in the scalar
        slot alone and scalar times multivector always decodes. Two factors with
        a blade each do not."""
        mb, _ = N.e1_encode(1234, 10)
        for s in range(1, 10):
            ms, _ = N.e1_encode(s, 10)
            self.assertEqual(N.e1_decode(ms * mb, 10), s * 1234)
        for a, b in ((11, 23), (37, 43), (99, 1234)):
            ma, _ = N.e1_encode(a, 10)
            mbb, _ = N.e1_encode(b, 10)
            self.assertNotEqual(N.e1_decode(ma * mbb, 10), a * b)


class TestMultiplicativeCharts(unittest.TestCase):
    def test_gaussian_factor_norm(self):
        for p in (2, 5, 13, 17, 29):
            m = N.gaussian_factor(p)
            self.assertIsNotNone(m)
            self.assertEqual(m.norm2(), p)
        for p in (3, 7, 11, 19):
            self.assertIsNone(N.gaussian_factor(p))

    def test_split_factor_norm(self):
        for p in (3, 5, 7, 11, 97):
            m = N.split_factor(p)
            self.assertEqual(N.split_norm(m), p)
        self.assertIsNone(N.split_factor(2))

    def test_split_norm_is_multiplicative_on_its_line(self):
        rng = random.Random(0)
        for _ in range(100):
            a = cl.Mv({"1": rng.randint(-9, 9), "e1": rng.randint(-9, 9)})
            b = cl.Mv({"1": rng.randint(-9, 9), "e1": rng.randint(-9, 9)})
            self.assertEqual(N.split_norm(a * b), N.split_norm(a) * N.split_norm(b))

    def test_four_chart_norm_is_the_square_of_the_number(self):
        for n in (1, 2, 3, 4, 6, 12, 35, 97, 1000, 1001):
            m, missing = N.encode_multiplicative(n, N.four_factor, SPF)
            self.assertEqual(missing, [])
            n2, scalar_only = N.four_norm(m)
            self.assertTrue(scalar_only)
            self.assertEqual(n2, n * n)
            self.assertEqual(N.four_decode(m), n)

    def test_four_chart_product_carries_multiplication(self):
        for a, b in ((6, 35), (12, 7), (2, 3), (49, 10)):
            ma, _ = N.encode_multiplicative(a, N.four_factor, SPF)
            mb, _ = N.encode_multiplicative(b, N.four_factor, SPF)
            mab, _ = N.encode_multiplicative(a * b, N.four_factor, SPF)
            self.assertEqual(ma * mb, mab)
            self.assertEqual(N.four_decode(ma * mb), a * b)

    def test_four_chart_stays_in_its_four_components(self):
        for n in (6, 30, 210, 1001):
            m, _ = N.encode_multiplicative(n, N.four_factor, SPF)
            self.assertTrue(N.in_four_chart(m))

    def test_two_dimensional_charts_miss_six(self):
        """6 = 2 * 3 has no per-prime element in either 2-dimensional chart."""
        ma, miss_a = N.encode_multiplicative(6, N.gaussian_factor, SPF)
        mb, miss_b = N.encode_multiplicative(6, N.split_factor, SPF)
        self.assertIsNone(ma)
        self.assertIsNone(mb)
        self.assertEqual(miss_a, [3])
        self.assertEqual(miss_b, [2])

    def test_sum_of_two_squares_criterion(self):
        self.assertTrue(N.is_sum_of_two_squares(9, SPF))     # 9 = 9 + 0
        self.assertFalse(N.is_sum_of_two_squares(6, SPF))
        self.assertTrue(N.is_sum_of_two_squares(25, SPF))
        for n in range(1, 400):
            found = any(math.isqrt(n - a * a) ** 2 == n - a * a
                        for a in range(math.isqrt(n) + 1))
            self.assertEqual(found, N.is_sum_of_two_squares(n, SPF), n)


class TestMeasures(unittest.TestCase):
    def test_counter_counts_the_remainders_of_the_one_routine(self):
        c = N.Counter()
        N.factor_counted(97, c)
        # 97 is prime: the routine divides by 2, then odd d = 3, 5, 7, 9 and stops
        # at 11 because 121 > 97. Five remainders, counted one by one.
        self.assertEqual(c.ops, 5)
        c = N.Counter()
        self.assertEqual(N.factor_counted(12, c), {2: 2, 3: 1})
        # 12 % 2 (the test), then 12 % 2 and 6 % 2 inside the division loop; the
        # loop ends because 3 % 2 is not reached: n = 3 and 3 * 3 > 3
        self.assertEqual(c.ops, 3)
        c2 = N.Counter()
        N.factor_counted(1, c2)
        self.assertEqual(c2.ops, 0)
        c3 = N.Counter()
        N.factor_counted(9973, c3)              # a larger prime costs more
        self.assertEqual(c3.ops, 50)

    def test_factoring_is_correct(self):
        c = N.Counter()
        for n in (2, 3, 4, 360, 1001, 9973, 10 ** 6):
            f = N.factor_counted(n, c)
            m = 1
            for p, e in f.items():
                m *= p ** e
            self.assertEqual(m, n)

    def test_both_routes_give_the_same_radical(self):
        for t in list(range(2, 60)) + [101, 256, 999, 1000]:
            cd, cs = N.Counter(), N.Counter()
            self.assertEqual(N.rad_from_digits(t, cd), N.rad_from_shape(t, cs))

    def test_radical_matches_a_hand_check(self):
        c = N.Counter()
        # t = 2: 1 + 8 = 9, rad = 1 * 2 * 3 = 6
        self.assertEqual(N.rad_from_digits(2, c), 6)
        # t = 8: 49 + 32 = 81, rad = 7 * 2 * 3 = 42
        self.assertEqual(N.rad_from_digits(8, c), 42)

    def test_reduced_triple_matches_abc_shadow(self):
        import abc_shadow as X
        spf = X.spf_sieve(5000)
        for t in list(range(2, 80)) + [999, 1000]:
            a, b, c, g = N.reduced_triple(t)
            p = X.read_point(t, 1, spf)
            # bd stores the roots x, y of the two squares; here the triple itself
            self.assertEqual((a, b, c, g),
                             (p["x"] ** 2, p["z"], p["y"] ** 2, p["g"]))
            self.assertEqual(a + b, c)

    def test_bits_measure_is_the_bit_length_of_what_is_stored(self):
        r = N.race_point(1000)
        a, b, c, _ = N.reduced_triple(1000)
        self.assertEqual(r["bits_digits"],
                         a.bit_length() + b.bit_length() + c.bit_length())
        self.assertEqual(r["bits_shape"], (1000).bit_length() + 1)

    def test_shape_side_never_does_more_work_here(self):
        for t in list(range(2, 200)) + [512, 1000]:
            r = N.race_point(t)
            self.assertLessEqual(r["ops_shape"], r["ops_digits"])

    def test_sampling_is_declared_and_deterministic(self):
        a = N.sample_t(20, 5, 200)
        b = N.sample_t(20, 5, 200)
        self.assertEqual(a, b)
        self.assertEqual(a[:19], list(range(2, 21)))
        self.assertTrue(all(x <= 200 for x in a))
        self.assertEqual(sorted(a), a)

    def test_container_costs_nothing(self):
        for t in (7, 100, 1000):
            plain = N.race_point(t, carry_in_multivector=False)
            inside = N.race_point(t, carry_in_multivector=True)
            self.assertEqual(plain["ops_shape"], inside["ops_shape"])
            self.assertEqual(plain["bits_shape"], inside["bits_shape"])

    def test_coverage_counts_squares_of_the_family(self):
        cov = N.coverage(1000)
        self.assertLess(cov["fraction"], 0.05)
        self.assertIn(9, cov["smallest_20"])        # t = 2: c = 9
        for c in cov["smallest_20"]:
            r = math.isqrt(c)
            self.assertEqual(r * r, c)              # every c of this family is a square

    def test_largest_prime_factor(self):
        self.assertEqual(N.largest_prime_factor(1), 1)
        self.assertEqual(N.largest_prime_factor(2), 2)
        self.assertEqual(N.largest_prime_factor(999), 37)
        self.assertEqual(N.largest_prime_factor(9973), 9973)

    def test_spearman_and_slope(self):
        self.assertAlmostEqual(N.spearman([1, 2, 3, 4], [2, 4, 6, 8]), 1.0)
        self.assertAlmostEqual(N.spearman([1, 2, 3, 4], [8, 6, 4, 2]), -1.0)
        self.assertAlmostEqual(N.loglog_slope([1, 2, 4, 8], [1, 4, 16, 64]), 2.0)
        self.assertIsNone(N.loglog_slope([1, 2], [1, 2]))


class TestRunRecord(unittest.TestCase):
    def test_predictions_are_all_judged(self):
        ids = [p["id"] for p in OUT["predictions"]]
        self.assertEqual(ids, ["P1", "P2", "P3", "P4", "P5", "P6", "P7"])
        for p in OUT["predictions"]:
            self.assertIn(p["verdict"], ("hit", "miss"))
            self.assertTrue(p["prediction"])
            self.assertIsInstance(p["observed"], dict)

    def test_four_chart_covers_the_whole_small_range(self):
        at = OUT["B"]["atlas"]
        self.assertEqual(at["covered_by_the_four_dimensional_chart"], at["range"][1])
        self.assertLess(at["covered_by_either_two_dimensional_chart"], at["range"][1])

    def test_no_radical_disagrees(self):
        self.assertEqual(OUT["C"]["radicals_disagree_at"], [])

    def test_centre_and_largest_are_computed(self):
        self.assertEqual(OUT["B"]["centre_dimension"], 2)
        self.assertEqual(OUT["B"]["largest_commuting_closed_dimension"], 4)

    def test_schema_of_the_written_runs(self):
        import emlib
        for f in N.write(OUT, 0, small=True):
            rec = emlib.load_run(f)
            emlib.check_run(rec)
            self.assertIsNone(rec["human_interest"])
            self.assertIsNotNone(rec["ai_interest"])


if __name__ == "__main__":
    unittest.main()

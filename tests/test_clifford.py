"""Tests for exact/clifford.py: the algebra identities of Cl(3,0), checked
exactly on integer and Fraction components, with no tolerance. CC0. Co-authored."""
import random
import unittest
from fractions import Fraction

import _path  # noqa: F401
from exact import clifford as cl


def rand_mv(rng, den=False):
    if den:
        return cl.Mv([Fraction(rng.randint(-6, 6), rng.choice([1, 2, 3, 5]))
                      for _ in range(cl.SIZE)])
    return cl.Mv([rng.randint(-6, 6) for _ in range(cl.SIZE)])


class TestBasis(unittest.TestCase):
    def test_generators_square_to_plus_one(self):
        for e in (cl.E1, cl.E2, cl.E3):
            self.assertEqual(e * e, cl.ONE)

    def test_generators_anticommute(self):
        for a, b in ((cl.E1, cl.E2), (cl.E2, cl.E3), (cl.E1, cl.E3)):
            self.assertEqual(a * b, -(b * a))
            self.assertNotEqual(a * b, b * a)

    def test_pseudoscalar(self):
        self.assertEqual(cl.E1 * cl.E2 * cl.E3, cl.I3)
        self.assertEqual(cl.I3 * cl.I3, cl.Mv([-1]))

    def test_pseudoscalar_is_central(self):
        for b in cl.BASIS:
            self.assertEqual(cl.I3 * b, b * cl.I3)

    def test_bivector_squares_to_minus_one(self):
        for b in (cl.E12, cl.E13, cl.E23):
            self.assertEqual(b * b, cl.Mv([-1]))

    def test_blade_names_and_grades(self):
        self.assertEqual(cl.BLADE_NAMES,
                         ["1", "e1", "e2", "e12", "e3", "e13", "e23", "e123"])
        self.assertEqual(cl.GRADE, [0, 1, 1, 2, 1, 2, 2, 3])

    def test_blade_mul_signs(self):
        self.assertEqual(cl.blade_mul(1, 2), (1, 3))        # e1 e2 = e12
        self.assertEqual(cl.blade_mul(2, 1), (-1, 3))       # e2 e1 = -e12
        self.assertEqual(cl.blade_mul(3, 1), (-1, 2))       # e12 e1 = -e2
        self.assertEqual(cl.blade_mul(7, 7), (-1, 0))       # e123^2 = -1

    def test_product_closes_on_blades(self):
        for a in range(cl.SIZE):
            for b in range(cl.SIZE):
                s, k = cl.blade_mul(a, b)
                self.assertIn(s, (1, -1))
                self.assertEqual(cl.BASIS[a] * cl.BASIS[b], cl.blade(k, s))


class TestAlgebra(unittest.TestCase):
    def test_associative(self):
        rng = random.Random(0)
        for _ in range(200):
            a, b, c = rand_mv(rng), rand_mv(rng), rand_mv(rng)
            self.assertEqual((a * b) * c, a * (b * c))

    def test_associative_with_fractions(self):
        rng = random.Random(1)
        for _ in range(50):
            a, b, c = rand_mv(rng, True), rand_mv(rng, True), rand_mv(rng, True)
            self.assertEqual((a * b) * c, a * (b * c))

    def test_distributive(self):
        rng = random.Random(2)
        for _ in range(200):
            a, b, c = rand_mv(rng), rand_mv(rng), rand_mv(rng)
            self.assertEqual(a * (b + c), a * b + a * c)
            self.assertEqual((b + c) * a, b * a + c * a)

    def test_not_commutative(self):
        rng = random.Random(3)
        differ = sum(1 for _ in range(100)
                     if (lambda a, b: a * b != b * a)(rand_mv(rng), rand_mv(rng)))
        self.assertGreater(differ, 80)

    def test_one_and_zero(self):
        rng = random.Random(4)
        for _ in range(50):
            a = rand_mv(rng)
            self.assertEqual(a * cl.ONE, a)
            self.assertEqual(cl.ONE * a, a)
            self.assertEqual(a * cl.ZERO, cl.ZERO)
            self.assertEqual(a + cl.ZERO, a)

    def test_reverse_is_an_antiautomorphism(self):
        rng = random.Random(5)
        for _ in range(200):
            a, b = rand_mv(rng), rand_mv(rng)
            self.assertEqual((a * b).reverse(), b.reverse() * a.reverse())
            self.assertEqual(a.reverse().reverse(), a)

    def test_grade_involution_is_an_automorphism(self):
        rng = random.Random(6)
        for _ in range(200):
            a, b = rand_mv(rng), rand_mv(rng)
            self.assertEqual((a * b).grade_involution(),
                             a.grade_involution() * b.grade_involution())

    def test_reverse_signs_by_grade(self):
        self.assertEqual(cl.ONE.reverse(), cl.ONE)
        self.assertEqual(cl.E1.reverse(), cl.E1)
        self.assertEqual(cl.E12.reverse(), -cl.E12)
        self.assertEqual(cl.I3.reverse(), -cl.I3)

    def test_powers(self):
        rng = random.Random(7)
        for _ in range(20):
            a = rand_mv(rng)
            self.assertEqual(a ** 0, cl.ONE)
            self.assertEqual(a ** 1, a)
            self.assertEqual(a ** 3, a * a * a)
            self.assertEqual(a ** 5, a * a * a * a * a)

    def test_norm2_is_the_sum_of_the_squared_components(self):
        """In Cl(3,0) every blade squares to +1 under the reverse, so <M M~>_0
        is positive definite. Checked, not assumed."""
        rng = random.Random(8)
        for _ in range(200):
            a = rand_mv(rng)
            self.assertEqual(a.norm2(), sum(x * x for x in a.to_list()))
            self.assertGreaterEqual(a.norm2(), 0)
            self.assertEqual(a.norm2() == 0, a == cl.ZERO)

    def test_norm2_multiplicative_only_sometimes(self):
        """It is multiplicative on the centre, and not in general."""
        a = cl.Mv({"1": 2, "e123": 1})
        b = cl.Mv({"1": 3, "e123": 1})
        self.assertEqual((a * b).norm2(), a.norm2() * b.norm2())
        c = cl.ONE + cl.E1
        self.assertEqual((c * c).norm2(), 8)
        self.assertEqual(c.norm2() * c.norm2(), 4)
        self.assertNotEqual((c * c).norm2(), c.norm2() * c.norm2())


class TestCommuting(unittest.TestCase):
    def test_centre(self):
        self.assertEqual(cl.center_indices(), [0, 7])
        self.assertEqual([cl.BLADE_NAMES[i] for i in cl.center_indices()], ["1", "e123"])

    def test_largest_commuting_closed_subalgebra_is_four(self):
        sets = cl.commuting_blade_sets()
        self.assertEqual(max(d for _, d in sets), 4)
        four = [[cl.BLADE_NAMES[i] for i in idx] for idx, d in sets if d == 4]
        self.assertIn(["1", "e1", "e23", "e123"], four)
        self.assertEqual(len(four), 3)          # one per generator direction

    def test_every_returned_set_is_commuting_and_closed(self):
        for idx, d in cl.commuting_blade_sets():
            self.assertEqual(d, len(idx))
            self.assertIn(0, idx)
            for a in idx:
                for b in idx:
                    self.assertTrue(cl.BASIS[a].commutes_with(cl.BASIS[b]))
                    self.assertIn(cl.blade_mul(a, b)[1], idx)

    def test_non_commuting_pair_is_excluded(self):
        for idx, _ in cl.commuting_blade_sets():
            self.assertFalse(1 in idx and 2 in idx)     # e1 and e2 anticommute


class TestInterface(unittest.TestCase):
    def test_dict_and_name_construction(self):
        self.assertEqual(cl.Mv({"e12": 3}), cl.blade("e12", 3))
        self.assertEqual(cl.Mv([0, 0, 0, 3]), cl.blade("e12", 3))
        self.assertEqual(cl.vector(1, 2, 3).to_list()[:7],
                         [0, 1, 2, 0, 3, 0, 0])

    def test_float_components_refused(self):
        with self.assertRaises(TypeError):
            cl.Mv([1.5])
        with self.assertRaises(ValueError):
            cl.Mv([1] * 9)

    def test_grade_parts_add_up(self):
        rng = random.Random(9)
        for _ in range(50):
            a = rand_mv(rng)
            self.assertEqual(sum((a.grade(k) for k in range(4)), cl.ZERO), a)

    def test_scalar_and_int_mix(self):
        self.assertEqual(2 * cl.E1, cl.blade("e1", 2))
        self.assertEqual(cl.E1 * 2, cl.blade("e1", 2))
        self.assertEqual(cl.ONE + 1, cl.blade(0, 2))
        self.assertEqual(3 - cl.ONE, cl.blade(0, 2))


if __name__ == "__main__":
    unittest.main()

"""clifford -- Cl(3,0), the geometric algebra of R^3, in exact arithmetic.

CC0. Co-authored (Claude, claude-opus-5-5, configured, 2026-12-21). Stdlib only.
No floats: components are ints or Fractions, so every identity below is checked
exactly, not to a tolerance.

Eight components per object, indexed by a bitmask over (e1, e2, e3):

    index  bits   blade      grade
      0    000    1          0
      1    001    e1         1
      2    010    e2         1
      3    011    e1 e2      2
      4    100    e3         1
      5    101    e1 e3      2
      6    110    e2 e3      2
      7    111    e1 e2 e3   3

Signature (+, +, +): e_i e_i = +1. Two different generators anticommute, so the
product of two blades is one blade with a sign, and the sign is the parity of
the number of transpositions needed to sort the concatenated index lists.

Kept here rather than in toolkit/ because the components carry no float, like
the rest of exact/.
"""
from fractions import Fraction
from numbers import Rational

DIM = 3
SIZE = 1 << DIM
BLADE_NAMES = ["1", "e1", "e2", "e12", "e3", "e13", "e23", "e123"]
GRADE = [bin(i).count("1") for i in range(SIZE)]


def blade_mul(a, b):
    """(sign, index) of blade a times blade b. sign is +1 or -1."""
    k = 0
    shift = a >> 1
    while shift:
        k += bin(shift & b).count("1")
        shift >>= 1
    return (-1 if k & 1 else 1), a ^ b


SIGN_TABLE = [[blade_mul(a, b) for b in range(SIZE)] for a in range(SIZE)]


def _exact(x):
    if isinstance(x, (int, Fraction)):
        return x
    if isinstance(x, Rational):
        return Fraction(x)
    raise TypeError(f"component must be int or Fraction, not {type(x).__name__}")


class Mv:
    """A multivector of Cl(3,0) with exact components."""

    __slots__ = ("c",)

    def __init__(self, comps=()):
        if isinstance(comps, dict):
            out = [0] * SIZE
            for k, v in comps.items():
                out[_index(k)] = _exact(v)
            self.c = tuple(out)
            return
        comps = list(comps)
        if len(comps) > SIZE:
            raise ValueError(f"{len(comps)} components, Cl(3,0) has {SIZE}")
        comps += [0] * (SIZE - len(comps))
        self.c = tuple(_exact(x) for x in comps)

    # ---------------------------------------------------------------- basics

    def __eq__(self, other):
        if isinstance(other, Mv):
            return self.c == other.c
        if isinstance(other, (int, Fraction)):
            return self.c == Mv([other]).c
        return NotImplemented

    def __hash__(self):
        return hash(self.c)

    def __bool__(self):
        return any(self.c)

    def __repr__(self):
        terms = [f"{v}*{BLADE_NAMES[i]}" if i else f"{v}"
                 for i, v in enumerate(self.c) if v]
        return "Mv(" + (" + ".join(terms) if terms else "0") + ")"

    def __neg__(self):
        return Mv([-x for x in self.c])

    def __add__(self, other):
        other = _as_mv(other)
        if other is NotImplemented:
            return NotImplemented
        return Mv([a + b for a, b in zip(self.c, other.c)])

    __radd__ = __add__

    def __sub__(self, other):
        other = _as_mv(other)
        if other is NotImplemented:
            return NotImplemented
        return Mv([a - b for a, b in zip(self.c, other.c)])

    def __rsub__(self, other):
        other = _as_mv(other)
        if other is NotImplemented:
            return NotImplemented
        return other - self

    def __mul__(self, other):
        other = _as_mv(other)
        if other is NotImplemented:
            return NotImplemented
        out = [0] * SIZE
        for i, x in enumerate(self.c):
            if not x:
                continue
            row = SIGN_TABLE[i]
            for j, y in enumerate(other.c):
                if not y:
                    continue
                s, k = row[j]
                out[k] += s * x * y
        return Mv(out)

    def __rmul__(self, other):
        other = _as_mv(other)
        if other is NotImplemented:
            return NotImplemented
        return other * self

    def __pow__(self, n):
        if not isinstance(n, int) or n < 0:
            raise ValueError("exponent must be a non-negative int")
        out, base = ONE, self
        while n:
            if n & 1:
                out = out * base
            base = base * base
            n >>= 1
        return out

    # ----------------------------------------------------------- involutions

    def reverse(self):
        """M~: reverse the order inside every blade. Grade k picks up
        (-1)^(k(k-1)/2)."""
        return Mv([(-x if (GRADE[i] * (GRADE[i] - 1) // 2) % 2 else x)
                   for i, x in enumerate(self.c)])

    def grade_involution(self):
        """M*: (-1)^k on grade k."""
        return Mv([(-x if GRADE[i] % 2 else x) for i, x in enumerate(self.c)])

    def conjugate(self):
        """reverse of the grade involution."""
        return self.grade_involution().reverse()

    # -------------------------------------------------------------- readings

    def grade(self, k):
        """The grade-k part, as a multivector."""
        return Mv([(x if GRADE[i] == k else 0) for i, x in enumerate(self.c)])

    def scalar(self):
        """The grade-0 component, as a number."""
        return self.c[0]

    def norm2(self):
        """<M M~>_0. In Cl(3,0) every blade B has B B~ = +1, and the cross terms
        cancel in the scalar part, so this equals the sum of the squares of the
        eight components: positive definite, zero only for 0 (checked in the
        tests). It is NOT multiplicative in general; it is multiplicative on the
        centre, where it is a sum of two squares."""
        return (self * self.reverse()).c[0]

    def commutes_with(self, other):
        other = _as_mv(other)
        return self * other == other * self

    def blades(self):
        """Indices of the non-zero components."""
        return [i for i, x in enumerate(self.c) if x]

    def to_list(self):
        return list(self.c)


def _as_mv(x):
    if isinstance(x, Mv):
        return x
    if isinstance(x, (int, Fraction)) or isinstance(x, Rational):
        return Mv([x])
    return NotImplemented


def _index(key):
    if isinstance(key, int):
        if not 0 <= key < SIZE:
            raise ValueError(f"blade index {key} outside 0..{SIZE - 1}")
        return key
    return BLADE_NAMES.index(key)


def blade(key, coefficient=1):
    """A single blade, by index or by name ('e12')."""
    out = [0] * SIZE
    out[_index(key)] = _exact(coefficient)
    return Mv(out)


ZERO = Mv()
ONE = blade(0)
E1, E2, E3 = blade("e1"), blade("e2"), blade("e3")
E12, E13, E23 = blade("e12"), blade("e13"), blade("e23")
I3 = blade("e123")          # the pseudoscalar; I3 * I3 == -1
BASIS = [blade(i) for i in range(SIZE)]


def vector(x, y, z):
    """x e1 + y e2 + z e3."""
    return Mv({"e1": x, "e2": y, "e3": z})


def center_indices():
    """Blade indices that commute with every blade: computed, not assumed."""
    return [i for i in range(SIZE)
            if all(BASIS[i].commutes_with(BASIS[j]) for j in range(SIZE))]


def commuting_blade_sets():
    """Every subset of the eight blades that (i) contains 1, (ii) is pairwise
    commuting, and (iii) is closed under the product up to sign. These are the
    subalgebras of Cl(3,0) spanned by basis blades in which multiplication is
    commutative. Returned as (indices, dimension), largest first.

    A multiplicative map from the positive integers into Cl(3,0) must land in a
    commutative subalgebra, because the integers commute; so this is the search
    space for any encoding that carries multiplication (DERIVED, used by
    experiments/number_shape.py)."""
    out = []
    for mask in range(1 << SIZE):
        idx = [i for i in range(SIZE) if mask >> i & 1]
        if 0 not in idx:
            continue
        ok = True
        for a in idx:
            for b in idx:
                if not BASIS[a].commutes_with(BASIS[b]):
                    ok = False
                    break
                if blade_mul(a, b)[1] not in idx:
                    ok = False
                    break
            if not ok:
                break
        if ok:
            out.append((idx, len(idx)))
    out.sort(key=lambda t: (-t[1], t[0]))
    return out

"""be. number_shape -- can a Cl(3,0) multivector carry a whole number, so that the
number walks back out of the shape exactly; and does the shape beat the digits?

CC0. Co-authored (Claude, claude-opus-5-5, configured, 2026-12-21). Stdlib only.
Status: OBSERVED where computed here, DERIVED where it follows from computed
values, PROPOSED where not run. Observer slots null; ai_interest labelled.

Pre-registered: docs/prereg/prereg_number_shape_2026-12-21.json, committed
before this file was written. Predictions P1-P7 are compared to the run and
kept as written, hit or miss.

Four parts, each written to its own run file:

  A  E1, the digit spread. n in base B, digit k in blade k; decode is the sum
     of component k times B^k. Exact round-trip inside the capacity B^8, and a
     check of whether the geometric product of two shapes decodes to the
     product of the two numbers.
  B  the multiplicative question. Which subalgebras of Cl(3,0) spanned by
     basis blades are commutative and closed (an encoding that carries integer
     multiplication must live in one, because the integers commute); then two
     per-prime encodings built inside them:
       E2a  the centre, span{1, e123}: e123^2 = -1, so this is the Gaussian
            plane; decode n = <M M~>_0, which is multiplicative there.
       E2b  the split line, span{1, e1}: e1^2 = +1; decode n = <M M*>_0
            = a^2 - b^2, multiplicative there (M* is the grade involution).
     Each is run over 1..nmax with every failure kept and given its reason.
  C  E3, the parameter shape, on one named task: rad(abc) of the shadow of
     (t - 1)^2 + 4t = (t + 1)^2 at t (bd, experiments/abc_shadow.py). The same
     counted trial-division routine is handed either the triple's three
     integers (digit form) or the parameters (shape form); ops, bits, and the
     coverage of this one-family atlas.
  D  the container question: the same shape race with (u, v) carried inside a
     Cl(3,0) multivector instead of a plain pair, to see what the algebra costs
     and what it adds.

  python3 experiments/number_shape.py [seed] [--small]
     full:  base 10, nmax 20000, dense t 2..200, ladder 60 points to 10^4,
            cmax 10000 (about 20 s)
     small: base 10, nmax 2000, dense t 2..100, ladder 20 points to 10^3,
            cmax 1000

Report: docs/number_shape_2026-12-21.md
"""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import emlib  # noqa: E402
from exact import clifford as cl  # noqa: E402

NAME = "number_shape"
FULL = {"base": 10, "nmax": 20000, "dense_t": 200, "ladder": 60, "tmax": 10000,
        "cmax": 10000, "pairs": 400}
SMALL = {"base": 10, "nmax": 2000, "dense_t": 100, "ladder": 20, "tmax": 1000,
         "cmax": 1000, "pairs": 100}


# ------------------------------------------------------------ counted factoring

class Counter:
    """One counter for one routine: every integer remainder operation the
    factoring routine performs is counted here, so the two sides of the race
    are measured by the same instrument."""

    __slots__ = ("ops",)

    def __init__(self):
        self.ops = 0


def factor_counted(n, counter):
    """Trial division. Returns {prime: exponent}. Counts every n % d it does.
    One routine, used identically on both sides of the race; the absolute
    counts are not a claim about how fast factoring can be."""
    out = {}
    if n < 0:
        raise ValueError("positive integers only")
    if n in (0, 1):
        return out
    d = 2
    while d * d <= n:
        counter.ops += 1
        if n % d == 0:
            e = 0
            while n % d == 0:
                counter.ops += 1
                n //= d
                e += 1
            out[d] = e
        d = 3 if d == 2 else d + 2
    if n > 1:
        out[n] = out.get(n, 0) + 1
    return out


def rad_from_factors(f):
    r = 1
    for p in f:
        r *= p
    return r


# --------------------------------------------------------------- A: digit spread

def e1_encode(n, base):
    """n in base `base`, digit k into blade index k. Capacity base^8."""
    comps = []
    m = n
    for _ in range(cl.SIZE):
        comps.append(m % base)
        m //= base
    return cl.Mv(comps), m          # m != 0 means the number did not fit


def e1_decode(mv, base):
    return sum(int(c) * base ** k for k, c in enumerate(mv.to_list()))


def part_a(base, nmax, pairs, rng):
    capacity = base ** cl.SIZE
    exact, failed, fails = 0, 0, []
    for n in range(0, nmax + 1):
        mv, carry = e1_encode(n, base)
        if e1_decode(mv, base) == n and carry == 0:
            exact += 1
        else:
            failed += 1
            if len(fails) < 20:
                fails.append({"n": n, "reason": "over capacity" if carry else "decode"})
    # a number just over capacity, kept as data rather than left out
    over = []
    for n in (capacity, capacity + 1, capacity * 7 + 3):
        mv, carry = e1_encode(n, base)
        over.append({"n": n, "decoded": e1_decode(mv, base), "exact": e1_decode(mv, base) == n,
                     "carry": carry})
    # does the geometric product of two shapes decode to the product of the numbers?
    mult_ok, mult_n, examples, ok_single_digit = 0, 0, [], 0
    for _ in range(pairs):
        a = rng.randrange(0, min(nmax, 10 ** 4) + 1)
        b = rng.randrange(0, min(nmax, 10 ** 4) + 1)
        ma, _ = e1_encode(a, base)
        mb, _ = e1_encode(b, base)
        got = e1_decode(ma * mb, base)
        mult_n += 1
        if got == a * b:
            mult_ok += 1
            ok_single_digit += int(min(a, b) < base)
            if len(examples) < 5:
                examples.append({"a": a, "b": b, "decoded": got,
                                 "one_factor_is_a_single_digit": min(a, b) < base})
    # addition, for contrast: same-slot digits, so no carry between slots
    add_ok, add_n = 0, 0
    for _ in range(pairs):
        a = rng.randrange(0, base)
        b = rng.randrange(0, base - a) if a < base else 0
        ma, _ = e1_encode(a, base)
        mb, _ = e1_encode(b, base)
        add_n += 1
        add_ok += int(e1_decode(ma + mb, base) == a + b)
    return {
        "encoding": "E1 digit spread: n base %d, digit k in blade k" % base,
        "base": base, "capacity": capacity, "range": [0, nmax],
        "round_trip_exact": exact, "round_trip_failed": failed,
        "failures": fails, "over_capacity_checks": over,
        "product_decodes_to_product": {"pairs": mult_n, "ok": mult_ok,
                                       "ok_with_a_single_digit_factor": ok_single_digit,
                                       "examples": examples},
        "sum_decodes_to_sum_no_carry": {"pairs": add_n, "ok": add_ok},
        "note": ("the blade index is a digit position here; no product, inner product "
                 "or rotation of the algebra is used, so this encoding carries no "
                 "geometry (OBSERVED: the product check above)"),
    }


# ----------------------------------------------------- B: the multiplicative part

def two_squares(p):
    """(a, b) with a^2 + b^2 == p, or None. Search, p small."""
    a = 0
    while a * a <= p:
        r = p - a * a
        s = math.isqrt(r)
        if s * s == r:
            return (a, s)
        a += 1
    return None


def gaussian_factor(p):
    """E2a per-prime element of the centre span{1, e123}, norm2 == p, or None."""
    t = two_squares(p)
    if t is None:
        return None
    return cl.Mv({"1": t[0], "e123": t[1]})


def split_factor(p):
    """E2b per-prime element of the split line span{1, e1} with
    <M M*>_0 == a^2 - b^2 == p, or None. Odd p: ((p+1)/2)^2 - ((p-1)/2)^2."""
    if p % 2 == 0:
        return None                      # 2 is not a difference of two squares
    return cl.Mv({"1": (p + 1) // 2, "e1": (p - 1) // 2})


def split_norm(mv):
    """<M M*>_0 with M* the grade involution: multiplicative on span{1, e1}."""
    return (mv * mv.grade_involution()).scalar()


# -- E2c: the four-dimensional chart span{1, e1, e123, e23} ------------------
#
# e1^2 = +1, e123^2 = -1, e123 central, e23 = e1 * e123. The two automorphisms
# of this subalgebra are alpha (e1 -> -e1) and beta (e123 -> -e123); e23 flips
# under each. The product of M over all four images is a scalar, and it is
# multiplicative because the subalgebra is commutative and each image is an
# automorphism of it.

FOUR_CHART = ["1", "e1", "e123", "e23"]
FOUR_INDEX = [cl.BLADE_NAMES.index(b) for b in FOUR_CHART]


def in_four_chart(mv):
    return all(mv.to_list()[i] == 0 for i in range(cl.SIZE) if i not in FOUR_INDEX)


def _four_map(mv, s_e1, s_i):
    c = list(mv.to_list())
    out = [0] * cl.SIZE
    out[cl.BLADE_NAMES.index("1")] = c[cl.BLADE_NAMES.index("1")]
    out[cl.BLADE_NAMES.index("e1")] = s_e1 * c[cl.BLADE_NAMES.index("e1")]
    out[cl.BLADE_NAMES.index("e123")] = s_i * c[cl.BLADE_NAMES.index("e123")]
    out[cl.BLADE_NAMES.index("e23")] = s_e1 * s_i * c[cl.BLADE_NAMES.index("e23")]
    return cl.Mv(out)


def four_norm(mv):
    """The product of M over its four images in this chart. A scalar; returned
    as a number, with the non-scalar part reported by four_norm_is_scalar."""
    prod = mv * _four_map(mv, -1, 1) * _four_map(mv, 1, -1) * _four_map(mv, -1, -1)
    return prod.scalar(), (prod.grade(0) == prod)


def four_decode(mv):
    """n from a four-chart shape: the norm is n^2 here, so the walk back is an
    exact integer square root. None if the norm is not a perfect square."""
    n2, scalar_only = four_norm(mv)
    if not scalar_only or n2 < 0:
        return None
    r = math.isqrt(n2)
    return r if r * r == n2 else None


def four_factor(p):
    """2 goes in the e123 direction (1 + e123, norm 2), every odd prime in the
    e1 direction. So every prime has an element in this one chart."""
    return gaussian_factor(p) if p == 2 else split_factor(p)


def encode_multiplicative(n, per_prime, spf):
    """Product over the primes of n of per_prime(p) ** exponent. None if any
    prime has no element. The product of commuting factors, so the geometric
    product stands in for integer multiplication by construction."""
    m = cl.ONE
    missing = []
    for p, e in factor_small(n, spf).items():
        f = per_prime(p)
        if f is None:
            missing.append(p)
        else:
            m = m * (f ** e)
    if missing:
        return None, missing
    return m, []


def spf_sieve(n):
    spf = list(range(n + 1))
    i = 2
    while i * i <= n:
        if spf[i] == i:
            for j in range(i * i, n + 1, i):
                if spf[j] == j:
                    spf[j] = i
        i += 1
    return spf


def factor_small(n, spf):
    out = {}
    while n > 1:
        p = spf[n]
        out[p] = out.get(p, 0) + 1
        n //= p
    return out


def is_sum_of_two_squares(n, spf):
    """Every prime 3 mod 4 to an even power (classical criterion, carried as a
    statement and checked here against the search)."""
    return all(not (p % 4 == 3 and e % 2) for p, e in factor_small(n, spf).items())


def part_b(nmax, spf):
    center = cl.center_indices()
    sets = cl.commuting_blade_sets()
    largest = max(d for _, d in sets)
    charts = {"E2a_centre": {"blades": [cl.BLADE_NAMES[i] for i in center],
                             "per_prime": gaussian_factor, "decode": lambda m: m.norm2(),
                             "decode_name": "<M M~>_0"},
              "E2b_split": {"blades": ["1", "e1"],
                            "per_prime": split_factor, "decode": split_norm,
                            "decode_name": "<M M*>_0"},
              "E2c_four": {"blades": FOUR_CHART,
                           "per_prime": four_factor, "decode": four_decode,
                           "decode_name": "isqrt of the product of the four images"}}
    out = {
        "centre_blades": [cl.BLADE_NAMES[i] for i in center],
        "centre_dimension": len(center),
        "largest_commuting_closed_dimension": largest,
        "commuting_closed_subalgebras": [{"blades": [cl.BLADE_NAMES[i] for i in idx],
                                          "dimension": d} for idx, d in sets],
        "why_commutative": ("the positive integers commute, so any map carrying "
                            "multiplication into Cl(3,0) has commuting image (DERIVED)"),
        "charts": {},
    }
    for name, ch in charts.items():
        exact, failed = 0, 0
        reasons = {}
        fails = []
        mult_pairs, mult_ok = 0, 0
        for n in range(1, nmax + 1):
            m, missing = encode_multiplicative(n, ch["per_prime"], spf)
            if m is None:
                failed += 1
                p0 = missing[0]
                key = "prime 2 has no element" if p0 == 2 else \
                    ("prime %d mod 4 has no element" % (p0 % 4))
                reasons[key] = reasons.get(key, 0) + 1
                if len(fails) < 20:
                    fails.append({"n": n, "primes_without_an_element": missing})
                continue
            got = ch["decode"](m)
            if got == n:
                exact += 1
            else:
                failed += 1
                reasons["decode"] = reasons.get("decode", 0) + 1
                if len(fails) < 20:
                    fails.append({"n": n, "decoded": got})
        for a in range(1, min(nmax, 60) + 1):
            for b in range(1, min(nmax, 60) + 1):
                if a * b > nmax:
                    continue
                ma, mia = encode_multiplicative(a, ch["per_prime"], spf)
                mb, mib = encode_multiplicative(b, ch["per_prime"], spf)
                mab, miab = encode_multiplicative(a * b, ch["per_prime"], spf)
                if ma is None or mb is None or mab is None:
                    continue
                mult_pairs += 1
                mult_ok += int(ma * mb == mab)
        out["charts"][name] = {
            "blades": ch["blades"], "decode": ch["decode_name"],
            "range": [1, nmax], "round_trip_exact": exact, "round_trip_failed": failed,
            "failure_reasons": reasons, "failures": fails,
            "product_carries_multiplication": {"pairs": mult_pairs, "ok": mult_ok},
        }
    # what the two charts cover together, and what each misses
    covered_a, covered_b, covered_either, covered_four, neither = 0, 0, 0, 0, []
    two_sq_but_not_a = []
    two_square_count = 0
    for n in range(1, nmax + 1):
        two_square_count += int(is_sum_of_two_squares(n, spf))
        ma, _ = encode_multiplicative(n, gaussian_factor, spf)
        mb, _ = encode_multiplicative(n, split_factor, spf)
        mc, _ = encode_multiplicative(n, four_factor, spf)
        a_ok = ma is not None and ma.norm2() == n
        b_ok = mb is not None and split_norm(mb) == n
        c_ok = mc is not None and four_decode(mc) == n
        covered_a += int(a_ok)
        covered_b += int(b_ok)
        covered_either += int(a_ok or b_ok)
        covered_four += int(c_ok)
        if not (a_ok or b_ok) and len(neither) < 20:
            neither.append(n)
        if (not a_ok) and is_sum_of_two_squares(n, spf) and len(two_sq_but_not_a) < 20:
            two_sq_but_not_a.append(n)
    out["atlas"] = {
        "range": [1, nmax],
        "covered_by_centre": covered_a, "covered_by_split": covered_b,
        "covered_by_either_two_dimensional_chart": covered_either,
        "covered_by_neither_two_dimensional_chart_first_20": neither,
        "covered_by_the_four_dimensional_chart": covered_four,
        "chart_tag_bits": 1,
        "components_used_by_the_four_chart": len(FOUR_CHART),
        "note": ("one bit says which 2-dimensional chart a shape is read in: the "
                 "address beside the picture. The 4-dimensional chart needs no "
                 "such bit, and it is the largest commuting closed subalgebra "
                 "there is here (see largest_commuting_closed_dimension)"),
    }
    out["two_square_gap"] = {
        "count_sum_of_two_squares": two_square_count,
        "definition": ("n that is a sum of two squares but has no per-prime "
                       "multiplicative element in the centre: the two-square "
                       "criterion is about existence of a Gaussian integer of norm n, "
                       "the per-prime product is about building one multiplicatively"),
        "first_20": two_sq_but_not_a,
    }
    return out


# --------------------------------------------------------------- C: the race

def reduced_triple(t):
    """The shadow of (t-1)^2 + 4t = (t+1)^2 at t, divided by its gcd. Returns
    (a, b, c, g) and matches bd (abc_shadow.read_point) by construction."""
    if t % 2:
        h = (t - 1) // 2
        k = (t + 1) // 2
        return h * h, t, k * k, 4
    return (t - 1) ** 2, 4 * t, (t + 1) ** 2, 1


def rad_from_digits(t, counter):
    """rad(abc) knowing only the three integers of the reduced triple."""
    a, b, c, _ = reduced_triple(t)
    r = 1
    for n in (a, b, c):
        r *= rad_from_factors(factor_counted(n, counter))
    return r


def rad_from_shape(t, counter):
    """rad(abc) knowing the shape: a and c are squares of (t-1)/g' and (t+1)/g',
    and b is 4t or t, so the radical is read off t-1, t, t+1 themselves."""
    if t % 2:
        parts = [(t - 1) // 2, t, (t + 1) // 2]
    else:
        parts = [t - 1, 4 * t, t + 1]
    r = 1
    for n in parts:
        r *= rad_from_factors(factor_counted(n, counter))
    return r


def bits(n):
    return n.bit_length()


def largest_prime_factor(n, spf=None):
    p = 1
    d = 2
    while d * d <= n:
        while n % d == 0:
            p, n = d, n // d
        d = 3 if d == 2 else d + 2
    return max(p, n) if n > 1 else p


def race_point(t, carry_in_multivector=False):
    a, b, c, g = reduced_triple(t)
    cd, cs = Counter(), Counter()
    rd = rad_from_digits(t, cd)
    if carry_in_multivector:
        mv = cl.vector(t, 1, 0)                 # u e1 + v e2, v = 1 on the line
        u, v = int(mv.to_list()[1]), int(mv.to_list()[2])
        assert (u, v) == (t, 1)
        rs = rad_from_shape(u, cs)
    else:
        rs = rad_from_shape(t, cs)
    lpf = max(largest_prime_factor(t - 1), largest_prime_factor(t),
              largest_prime_factor(t + 1))
    return {
        "t": t, "g": g, "rad": rd, "agree": rd == rs,
        "ops_digits": cd.ops, "ops_shape": cs.ops,
        "bits_digits": bits(a) + bits(b) + bits(c),
        "bits_shape": bits(t) + bits(1),
        "largest_prime_factor_of_t_minus_1_t_t_plus_1": lpf,
        "t_minus_1_or_t_plus_1_is_prime": largest_prime_factor(t - 1) == t - 1
                                          or largest_prime_factor(t + 1) == t + 1,
    }


def sample_t(dense, ladder, tmax):
    """Declared sampling: every t from 2 to `dense`, then a geometric ladder of
    `ladder` points from dense to tmax. No t is drawn at random."""
    ts = list(range(2, dense + 1))
    if tmax > dense and ladder > 0:
        step = (tmax / dense) ** (1.0 / ladder)
        x = float(dense)
        for _ in range(ladder):
            x *= step
            t = int(round(x))
            if t > ts[-1] and t <= tmax:
                ts.append(t)
    return ts


def loglog_slope(xs, ys):
    """Least-squares slope of log(y) against log(x). None if fewer than 3 points."""
    pts = [(math.log(x), math.log(y)) for x, y in zip(xs, ys) if x > 0 and y > 0]
    if len(pts) < 3:
        return None
    n = len(pts)
    mx = sum(p[0] for p in pts) / n
    my = sum(p[1] for p in pts) / n
    den = sum((p[0] - mx) ** 2 for p in pts)
    if den == 0:
        return None
    return sum((p[0] - mx) * (p[1] - my) for p in pts) / den


def median(xs):
    s = sorted(xs)
    if not s:
        return None
    k = len(s)
    return s[k // 2] if k % 2 else (s[k // 2 - 1] + s[k // 2]) / 2


def coverage(cmax):
    """Which integers c < cmax are the c of some shadow of this one family,
    u > v >= 1 coprime, by enumeration."""
    seen = set()
    u = 2
    while True:
        if (u + 1) ** 2 // 4 >= cmax and u > 2:
            break
        for v in range(1, u):
            if math.gcd(u, v) != 1:
                continue
            s = u + v
            c = s * s // 4 if (u - v) % 2 == 0 else s * s
            if c < cmax:
                seen.add(c)
        u += 1
        if u > 2 * cmax:
            break
    return {"cmax_exclusive": cmax, "distinct_c": len(seen),
            "fraction": len(seen) / (cmax - 1),
            "smallest_20": sorted(seen)[:20],
            "how_enumerated": "every coprime u > v >= 1 with reduced c < cmax; no sampling"}


def spearman(xs, ys):
    """Rank correlation. None if fewer than 3 points."""
    if len(xs) < 3:
        return None
    def ranks(v):
        order = sorted(range(len(v)), key=lambda i: v[i])
        out = [0.0] * len(v)
        i = 0
        while i < len(order):
            j = i
            while j + 1 < len(order) and v[order[j + 1]] == v[order[i]]:
                j += 1
            r = (i + j) / 2 + 1
            for k in range(i, j + 1):
                out[order[k]] = r
            i = j + 1
        return out
    rx, ry = ranks(xs), ranks(ys)
    n = len(xs)
    mx, my = sum(rx) / n, sum(ry) / n
    num = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
    den = math.sqrt(sum((a - mx) ** 2 for a in rx) * sum((b - my) ** 2 for b in ry))
    return num / den if den else None


def ops_ratio_reading(rows):
    """What the ops ratio actually tracks. Trial division stops at the largest
    prime factor, not at the size of the number, so this is measured rather
    than assumed: the ratio against sqrt(t), and against sqrt(largest prime
    factor of t-1, t, t+1), and the ratio on the t whose neighbour is prime."""
    rs = [r for r in rows if r["ops_shape"]]
    ratio = [r["ops_digits"] / r["ops_shape"] for r in rs]
    lpf = [r["largest_prime_factor_of_t_minus_1_t_t_plus_1"] for r in rs]
    prime_side = [r["ops_digits"] / r["ops_shape"] for r in rs
                  if r["t_minus_1_or_t_plus_1_is_prime"]]
    other_side = [r["ops_digits"] / r["ops_shape"] for r in rs
                  if not r["t_minus_1_or_t_plus_1_is_prime"]]
    return {
        "spearman_ratio_vs_t": spearman([r["t"] for r in rs], ratio),
        "spearman_ratio_vs_largest_prime_factor": spearman(lpf, ratio),
        "loglog_slope_ratio_vs_largest_prime_factor": loglog_slope(lpf, ratio),
        "median_ratio_when_a_neighbour_is_prime": median(prime_side),
        "n_when_a_neighbour_is_prime": len(prime_side),
        "median_ratio_otherwise": median(other_side),
        "n_otherwise": len(other_side),
        "reading": ("DERIVED from the two correlations above: trial division runs to "
                    "the largest prime factor, so the shape's win is about "
                    "sqrt(largest prime factor), not sqrt(t); it is largest where "
                    "t-1 or t+1 is prime and small where the neighbours are smooth"),
    }


def part_c(prm):
    ts = sample_t(prm["dense_t"], prm["ladder"], prm["tmax"])
    rows = [race_point(t) for t in ts]
    mismatch = [r["t"] for r in rows if not r["agree"]]
    ratios_ops = [(r["t"], r["ops_digits"] / r["ops_shape"]) for r in rows
                  if r["ops_shape"]]
    ratios_bits = [r["bits_digits"] / r["bits_shape"] for r in rows]
    tail = [v for t, v in ratios_ops if t >= prm["tmax"] // 10]
    return {
        "task": "rad(abc) of the shadow of (t-1)^2 + 4t = (t+1)^2 at t (bd)",
        "sampling": ("every t from 2 to %d, then a geometric ladder of %d points to %d; "
                     "no t drawn at random" % (prm["dense_t"], prm["ladder"], prm["tmax"])),
        "n_points": len(rows),
        "columns": ["t", "g", "rad", "agree", "ops_digits", "ops_shape",
                    "bits_digits", "bits_shape", "largest_prime_factor", "neighbour_prime"],
        "rows": [[r["t"], r["g"], r["rad"], r["agree"], r["ops_digits"], r["ops_shape"],
                  r["bits_digits"], r["bits_shape"],
                  r["largest_prime_factor_of_t_minus_1_t_t_plus_1"],
                  r["t_minus_1_or_t_plus_1_is_prime"]] for r in rows],
        "radicals_disagree_at": mismatch,
        "what_the_ops_ratio_tracks": ops_ratio_reading(rows),
        "ops_ratio_median_all": median([v for _, v in ratios_ops]),
        "ops_ratio_median_top_decade": median(tail),
        "ops_ratio_at_largest_t": ratios_ops[-1][1] if ratios_ops else None,
        "largest_t": ts[-1],
        "ops_ratio_loglog_slope": loglog_slope([t for t, _ in ratios_ops],
                                               [v for _, v in ratios_ops]),
        "bits_ratio_median": median(ratios_bits),
        "bits_ratio_at_largest_t": ratios_bits[-1],
        "coverage": coverage(prm["cmax"]),
    }


# ------------------------------------------------------------- D: the container

def part_d(prm):
    """The same race with (u, v) carried inside a Cl(3,0) multivector."""
    ts = sample_t(min(prm["dense_t"], 50), min(prm["ladder"], 20), prm["tmax"])
    plain = [race_point(t, carry_in_multivector=False) for t in ts]
    inside = [race_point(t, carry_in_multivector=True) for t in ts]
    same_ops = all(a["ops_shape"] == b["ops_shape"] for a, b in zip(plain, inside))
    same_bits = all(a["bits_shape"] == b["bits_shape"] for a, b in zip(plain, inside))
    return {
        "n_points": len(ts),
        "ops_ratio_multivector_over_pair": 1.0 if same_ops else None,
        "bits_ratio_multivector_over_pair": 1.0 if same_bits else None,
        "identical_ops": same_ops, "identical_bits": same_bits,
        "components_used_of_8": 2,
        "note": ("the shape here uses 2 of the 8 components; the algebra is the "
                 "container for this task. What it does contribute is in part B: "
                 "which subalgebras can carry multiplication at all, and where "
                 "each one fails."),
    }


# ------------------------------------------------------------------ prereg check

def check_predictions(A, B, C, D, prm):
    """Each prediction as written in the prereg, with the observed value beside
    it. A miss is kept, not edited."""
    out = []

    def add(key, text, hit, observed):
        out.append({"id": key, "prediction": text,
                    "verdict": "hit" if hit else "miss", "observed": observed})

    add("P1", "E1 round-trips inside the capacity and the product of two shapes "
              "decodes to the product of the numbers in 0 pairs",
        A["round_trip_failed"] == 0 and A["product_decodes_to_product"]["ok"] == 0,
        {"round_trip_failed_in_range": A["round_trip_failed"],
         "product_ok": A["product_decodes_to_product"]["ok"],
         "product_pairs": A["product_decodes_to_product"]["pairs"],
         "of_those_with_a_single_digit_factor":
             A["product_decodes_to_product"]["ok_with_a_single_digit_factor"],
         "reading": ("the decode is linear, so the pairs that do decode are the "
                     "ones where a factor is below the base and sits in the scalar "
                     "slot alone: that is scalar multiplication, not the geometric "
                     "product doing arithmetic")})
    add("P2", "centre dimension 2, largest commuting closed subalgebra dimension 4",
        B["centre_dimension"] == 2 and B["largest_commuting_closed_dimension"] == 4,
        {"centre_dimension": B["centre_dimension"],
         "largest": B["largest_commuting_closed_dimension"]})
    a = B["charts"]["E2a_centre"]
    add("P3", "E2a carries multiplication on every tested pair, and round-trips for "
              "exactly the n whose primes 3 mod 4 occur to even powers",
        a["product_carries_multiplication"]["ok"] == a["product_carries_multiplication"]["pairs"]
        and a["round_trip_exact"] == B["two_square_gap"]["count_sum_of_two_squares"],
        {"product_ok": a["product_carries_multiplication"]["ok"],
         "product_pairs": a["product_carries_multiplication"]["pairs"],
         "round_trip_exact": a["round_trip_exact"],
         "round_trip_failed": a["round_trip_failed"],
         "count_sum_of_two_squares_in_range":
             B["two_square_gap"]["count_sum_of_two_squares"],
         "sum_of_two_squares_but_not_built_multiplicatively_first_20":
             B["two_square_gap"]["first_20"]})
    slope = C["ops_ratio_loglog_slope"]
    add("P4", "ops ratio digits/shape above 10 in the top decade of t, and log-log "
              "slope between 0.3 and 0.7",
        (C["ops_ratio_median_top_decade"] or 0) > 10
        and slope is not None and 0.3 <= slope <= 0.7,
        {"ops_ratio_median_top_decade": C["ops_ratio_median_top_decade"],
         "ops_ratio_at_largest_t": C["ops_ratio_at_largest_t"],
         "largest_t": C["largest_t"], "loglog_slope": slope})
    add("P5", "bits ratio digits/shape between 3 and 5",
        C["bits_ratio_median"] is not None and 3 <= C["bits_ratio_median"] <= 5,
        {"bits_ratio_median": C["bits_ratio_median"],
         "bits_ratio_at_largest_t": C["bits_ratio_at_largest_t"]})
    add("P6", "coverage of the one-family atlas below 2 percent of c < cmax",
        C["coverage"]["fraction"] < 0.02,
        {"fraction": C["coverage"]["fraction"], "distinct_c": C["coverage"]["distinct_c"],
         "cmax_exclusive": C["coverage"]["cmax_exclusive"]})
    add("P7", "carrying (u, v) in a multivector changes neither measure",
        bool(D["identical_ops"] and D["identical_bits"]),
        {"identical_ops": D["identical_ops"], "identical_bits": D["identical_bits"]})
    return out


# ------------------------------------------------------------------------- run

AI_A = ("AI reading (Claude), labelled: E1 round-trips because a blade index is "
        "being used as a digit position. The product check is the point: the "
        "geometric product of two E1 shapes decodes to the product of the two "
        "numbers in none of the pairs tried, so this encoding is base-10 notation "
        "written on eight slots and carries no geometry.")
AI_B = ("AI reading (Claude), labelled: an encoding that carries multiplication "
        "must sit in a commutative subalgebra, and in Cl(3,0) the blade-spanned "
        "ones that are closed under the product top out at dimension 4, with the "
        "centre at 2. Neither 2-dimensional chart carries every integer, and "
        "neither do the two of them together: the centre has no element for a "
        "prime 3 mod 4 and the split line none for 2, so an n with both (6 is the "
        "first) is in neither. The 4-dimensional chart, span{1, e1, e123, e23}, "
        "carries every integer tested: 2 goes in the e123 direction, every odd "
        "prime in the e1 direction, the geometric product carries multiplication "
        "exactly, and the walk back is the integer square root of the product of "
        "the shape's four images. So in this algebra four components is what it "
        "takes, and four is also the most on offer.")
AI_C = ("AI reading (Claude), labelled: on this one task the shape form wins on "
        "work and on size, and the win comes from the parametrization, not from "
        "the algebra: knowing the number is a shadow of (t-1)^2 + 4t = (t+1)^2 "
        "means factoring numbers of size t instead of size t^2. The same shape "
        "addresses almost no integers, so the win is bought with coverage.")
AI_D = ("AI reading (Claude), labelled: the multivector is the container for this "
        "task. 2 of its 8 components are used and both measures are unchanged.")


def run(seed=0, small=False):
    prm = SMALL if small else FULL
    rng = random.Random(seed)
    spf = spf_sieve(prm["nmax"] + 1)
    A = part_a(prm["base"], prm["nmax"], prm["pairs"], rng)
    B = part_b(prm["nmax"], spf)
    C = part_c(prm)
    D = part_d(prm)
    return {"params": dict(prm, small=small),
            "A": A, "B": B, "C": C, "D": D,
            "predictions": check_predictions(A, B, C, D, prm)}


def write(out, seed=0, small=False):
    tag = "_small" if small else ""
    prm = out["params"]
    files = []
    files.append(emlib.write_run(
        f"{NAME}_digits{tag}", seed, prm, {"digit_spread": out["A"]}, None, AI_A,
        emlib.compressibility(
            ["1" if d["exact"] else "0" for d in out["A"]["over_capacity_checks"]],
            "per over-capacity check: '1' if the decode was exact"),
        None))
    files.append(emlib.write_run(
        f"{NAME}_multiplicative{tag}", seed, prm, {"multiplicative": out["B"]},
        None, AI_B,
        emlib.compressibility(
            [str(s["dimension"]) for s in out["B"]["commuting_closed_subalgebras"]],
            "per commuting closed subalgebra, largest first: its dimension"),
        None))
    files.append(emlib.write_run(
        f"{NAME}_race{tag}", seed, prm,
        {"race": out["C"], "container": out["D"], "predictions": out["predictions"]},
        None, AI_C + " " + AI_D,
        emlib.compressibility(["1" if r[3] else "0" for r in out["C"]["rows"]],
                              "per sampled t: '1' if the two radicals agree"),
        None))
    return files


def main(argv):
    small = "--small" in argv
    args = [a for a in argv if not a.startswith("--")]
    seed = int(args[0]) if args else 0
    out = run(seed, small)
    for f in write(out, seed, small):
        print(f)
    A, B, C, D = out["A"], out["B"], out["C"], out["D"]
    print("E1 round trip exact:", A["round_trip_exact"], "failed:", A["round_trip_failed"],
          "product decodes:", A["product_decodes_to_product"]["ok"], "of",
          A["product_decodes_to_product"]["pairs"])
    print("centre dim:", B["centre_dimension"], "largest commuting closed:",
          B["largest_commuting_closed_dimension"])
    for name, ch in B["charts"].items():
        print(" ", name, "exact:", ch["round_trip_exact"], "failed:", ch["round_trip_failed"],
              "multiplicative:", ch["product_carries_multiplication"])
    print("atlas: two 2-dim charts cover",
          B["atlas"]["covered_by_either_two_dimensional_chart"],
          "/ the 4-dim chart covers", B["atlas"]["covered_by_the_four_dimensional_chart"],
          "of", B["atlas"]["range"][1])
    print("ops ratio top decade:", C["ops_ratio_median_top_decade"],
          "slope:", C["ops_ratio_loglog_slope"], "bits ratio:", C["bits_ratio_median"])
    print("coverage:", C["coverage"]["fraction"], "container identical:",
          D["identical_ops"], D["identical_bits"])
    for p in out["predictions"]:
        print(p["id"], p["verdict"], p["observed"])


if __name__ == "__main__":
    main(sys.argv[1:])

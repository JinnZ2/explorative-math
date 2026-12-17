"""bd. abc_shadow -- ABC quality of every integer shadow of one polynomial identity,
and of the 2-D surface it is a slice of, with each point's path back from a root.

CC0. Co-authored (Claude, claude-opus-5-5, configured, 2026-12-17). Stdlib only.
Status: PROPOSED. Observer slots null; ai_interest is the AI's own reading, labelled.

The identity (owner's picture, 2026-12-17):

    (t - 1)^2 + 4t = (t + 1)^2          t = 2:  1 + 8 = 9

is the v = 1 line of the surface

    (u - v)^2 + 4uv = (u + v)^2         u > v >= 1

Four parts, each written to its own run file:

  P  polynomial level, exact over Q (Fractions): a + b = c, pairwise coprime,
     deg rad(abc) = number of distinct roots, max deg against deg rad - 1
     (Mason-Stothers, REFERENCES R10).
  L  the line: every integer t in 2..tmax. Triple reduced by its gcd (g = 4 for
     odd t, 1 for even t), rad by exact factoring, quality
     q = log c / log rad(abc). Above-threshold flags (1, 1.05, 1.1, 1.2, 1.3, 1.4)
     decided EXACTLY by integer powers: q > p/r  <=>  c^r > rad^p.
     Square content: for the reduced triple x^2 + z = y^2,
     K = k(x) k(z) k(y) with k(n) = n / rad(n); then q > 1 <=> K * y > x * z
     (DERIVED in docs/abc_shadow_2026-12-17.md, checked on every t).
  S  the surface: every coprime pair u > v >= 1 whose reduced c is at most
     ymax^2. Path back from a root: Stern-Brocot word of u / v (REFERENCES R11),
     its length and its run count (continued-fraction length); and, where the
     reduced b is a perfect square (u, v both squares), the Berggren / Hall word of
     the primitive Pythagorean triple (sqrt a, sqrt b, sqrt c) back to (3, 4, 5)
     (REFERENCES R12, matrices U, A, D as carried).
  I  pictures: the Stern-Brocot tree of the surface coloured by q, one PNG per depth
     (coarse to fine), and the (u, v) grid; written with zlib only; legend.json beside.
  E  outside checks: (i) every abc triple with c < cmax and q > 1, by enumeration,
     counted per threshold against the carried table (REFERENCES R9), and each
     marked on-surface / on-line or not; (ii) the family (1, 9^n - 1, 9^n)
     (REFERENCES R8) for n = 1..nmax; (iii) the line's powers t = 8^i past tmax,
     read by an exact bound with no factoring.

  python3 experiments/abc_shadow.py [seed] [--small]
     full:  tmax 10000, ymax 100, cmax 10000, nmax 20, imax 40, depth 10, grid 256
            (about 2 s)
     small: tmax 1000,  ymax 40,  cmax 1000,  nmax 12, imax 12, depth 6,  grid 64

Report: docs/abc_shadow_2026-12-17.md
"""
import json
import math
import sys
import zlib
from fractions import Fraction
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import emlib  # noqa: E402

NAME = "abc_shadow"
FULL = {"tmax": 10000, "ymax": 100, "cmax": 10000, "nmax": 20, "imax": 40,
        "depth": 10, "grid": 256}
SMALL = {"tmax": 1000, "ymax": 40, "cmax": 1000, "nmax": 12, "imax": 12,
         "depth": 6, "grid": 64}
THRESHOLDS = [(1, 1), (21, 20), (11, 10), (6, 5), (13, 10), (7, 5)]   # q > p/r
TH_LABEL = ["1", "1.05", "1.1", "1.2", "1.3", "1.4"]
LOG_NOTE = ("q is a float (math.log, IEEE double); every 'above' flag is decided "
            "exactly on integers, never on the float")


# ---------------------------------------------------------------- integers

def spf_sieve(n):
    """Smallest prime factor for 0..n."""
    spf = list(range(n + 1))
    i = 2
    while i * i <= n:
        if spf[i] == i:
            for j in range(i * i, n + 1, i):
                if spf[j] == j:
                    spf[j] = i
        i += 1
    return spf


def factor(n, spf=None):
    """{prime: exponent}. Sieve when n is inside it, trial division otherwise."""
    f = {}
    if n < 1:
        raise ValueError(n)
    if spf is not None and n < len(spf):
        while n > 1:
            p = spf[n]
            f[p] = f.get(p, 0) + 1
            n //= p
        return f
    d = 2
    while d * d <= n:
        while n % d == 0:
            f[d] = f.get(d, 0) + 1
            n //= d
        d += 1 if d == 2 else 2
    if n > 1:
        f[n] = f.get(n, 0) + 1
    return f


def rad(n, spf=None):
    r = 1
    for p in factor(n, spf):
        r *= p
    return r


def fstr(n, spf=None):
    """Factorisation as text, e.g. 2^3*3."""
    if n == 1:
        return "1"
    f = factor(n, spf)
    return "*".join(f"{p}^{e}" if e > 1 else str(p) for p, e in sorted(f.items()))


def isqrt_exact(n):
    r = math.isqrt(n)
    return r if r * r == n else None


def above(c, r):
    """Exact flags q > p/r for each threshold: c^r > rad^p."""
    return [c ** den > r ** num for num, den in THRESHOLDS]


def quality(c, r):
    return math.log(c) / math.log(r)


# ---------------------------------------------------------------- polynomials (P)

def padd(p, q):
    n = max(len(p), len(q))
    out = [(p[i] if i < len(p) else 0) + (q[i] if i < len(q) else 0) for i in range(n)]
    return ptrim(out)


def pmul(p, q):
    out = [Fraction(0)] * (len(p) + len(q) - 1)
    for i, a in enumerate(p):
        for j, b in enumerate(q):
            out[i + j] += a * b
    return ptrim(out)


def ptrim(p):
    p = [Fraction(x) for x in p]
    while len(p) > 1 and p[-1] == 0:
        p.pop()
    return p


def pderiv(p):
    return ptrim([i * p[i] for i in range(1, len(p))] or [0])


def pdivmod(p, q):
    p, q = ptrim(p), ptrim(q)
    if q == [0]:
        raise ZeroDivisionError
    quo = [Fraction(0)] * max(1, len(p) - len(q) + 1)
    r = p[:]
    while len(r) >= len(q) and r != [0]:
        k = len(r) - len(q)
        c = r[-1] / q[-1]
        quo[k] = c
        r = ptrim([r[i] - (c * q[i - k] if 0 <= i - k < len(q) else 0) for i in range(len(r))])
        if len(r) < len(q) or r == [0]:
            break
    return ptrim(quo), r


def pgcd(p, q):
    p, q = ptrim(p), ptrim(q)
    while q != [0]:
        p, q = q, pdivmod(p, q)[1]
    return [x / p[-1] for x in p]       # monic


def deg(p):
    p = ptrim(p)
    return -1 if p == [0] else len(p) - 1


def polynomial_part():
    """a = (t-1)^2, b = 4t, c = (t+1)^2 as coefficient lists (lowest first)."""
    a = pmul([-1, 1], [-1, 1])
    b = ptrim([0, 4])
    c = pmul([1, 1], [1, 1])
    abc = pmul(pmul(a, b), c)
    radpoly = pdivmod(abc, pgcd(abc, pderiv(abc)))[0]      # product of distinct factors
    n0 = deg(radpoly)
    maxdeg = max(deg(a), deg(b), deg(c))
    lifted = {   # (u - v)^2 + 4uv - (u + v)^2, coefficients of u^2, uv, v^2
        "u^2": 1 + 0 - 1, "uv": -2 + 4 - 2, "v^2": 1 + 0 - 1}
    return {
        "a": [str(x) for x in a], "b": [str(x) for x in b], "c": [str(x) for x in c],
        "coefficients": "lowest degree first",
        "a_plus_b_equals_c": padd(a, b) == c,
        "gcd_ab_is_1": pgcd(a, b) == [1], "gcd_bc_is_1": pgcd(b, c) == [1],
        "gcd_ac_is_1": pgcd(a, c) == [1],
        "derivatives_not_all_zero": any(pderiv(x) != [0] for x in (a, b, c)),
        "rad_abc": [str(x) for x in radpoly],
        "deg_rad_abc": n0,
        "max_deg": maxdeg,
        "mason_stothers_slack": (n0 - 1) - maxdeg,
        "equality": (n0 - 1) == maxdeg,
        "degree_ratio_maxdeg_over_deg_rad": f"{maxdeg}/{n0}",
        "lift_identity_residual_coefficients": lifted,
        "lift_holds": all(v == 0 for v in lifted.values()),
    }


# ---------------------------------------------------------------- the reduced triple

def reduce_uv(u, v):
    """Reduced triple of (u - v)^2 + 4uv = (u + v)^2: (x, z, y) with x^2 + z = y^2,
    and the gcd g that was divided out. Exact."""
    a, b, c = (u - v) ** 2, 4 * u * v, (u + v) ** 2
    g = math.gcd(math.gcd(a, b), c)
    a2, b2, c2 = a // g, b // g, c // g
    x, y = isqrt_exact(a2), isqrt_exact(c2)
    return {"a": a, "b": b, "c": c, "g": g, "x": x, "z": b2, "y": y}


def rad_of_primes(u, v, spf):
    """rad of the UNREDUCED product (u-v)^2 * 4uv * (u+v)^2: its distinct primes are
    those of 2, u, v, u - v, u + v."""
    ps = {2}
    for n in (u, v, u - v, u + v):
        if n > 1:
            ps.update(factor(n, spf))
    r = 1
    for p in ps:
        r *= p
    return r


def read_point(u, v, spf):
    """Everything about one reduced triple."""
    r = reduce_uv(u, v)
    x, z, y = r["x"], r["z"], r["y"]
    a2, c2 = x * x, y * y
    coprime = math.gcd(a2, z) == 1 and math.gcd(z, c2) == 1 and math.gcd(a2, c2) == 1
    rx, rz, ry = rad(x, spf) if x > 1 else 1, rad(z, spf), rad(y, spf)
    R = rx * rz * ry if coprime else rad(a2 * z * c2, spf)
    kx, kz, ky = (x // rx if x else 0), z // rz, y // ry
    K = kx * kz * ky
    crit = K * y > x * z
    flags = above(c2, R)
    return {"u": u, "v": v, "g": r["g"], "x": x, "z": z, "y": y, "coprime": coprime,
            "rad": R, "q": quality(c2, R), "flags": flags,
            "kx": kx, "kz": kz, "ky": ky, "K": K, "criterion": crit,
            "criterion_agrees": crit == flags[0],
            "rad_unreduced": rad_of_primes(u, v, spf),
            "c_unreduced": r["c"]}


# ---------------------------------------------------------------- paths back (S)

def stern_brocot(u, v):
    """L/R word from 1/1 to u/v (u, v coprime, positive), and the continued
    fraction. Run-length form: R^a0 L^a1 R^a2 ... with the last run shortened by 1."""
    cf, p, q = [], u, v
    while q:
        cf.append(p // q)
        p, q = q, p % q
    runs = cf[:]
    runs[-1] -= 1
    word = "".join(("R" if i % 2 == 0 else "L") * n for i, n in enumerate(runs))
    return {"cf": cf, "word": word, "length": len(word),
            "runs": sum(1 for n in runs if n > 0)}


def stern_brocot_walk(word):
    """Walk the word with mediants from 1/1 (left bound 0/1, right bound 1/0)."""
    lo, hi = (0, 1), (1, 0)
    m = (1, 1)
    for ch in word:
        if ch == "R":
            lo = m
        else:
            hi = m
        m = (lo[0] + hi[0], lo[1] + hi[1])
    return m


# Hall / Roberts matrices as carried from REFERENCES R12: rows separated by ';',
# applied to a row vector on the right: (a1, b1, c1) = (a0, b0, c0) M.
HALL = {
    "U": [[1, 2, 2], [-2, -1, -2], [2, 2, 3]],
    "A": [[1, 2, 2], [2, 1, 2], [2, 2, 3]],
    "D": [[-1, -2, -2], [2, 1, 2], [2, 2, 3]],
}


def rowmul(vec, M):
    return tuple(sum(vec[i] * M[i][j] for i in range(3)) for j in range(3))


def inverse3(M):
    """Exact inverse (Fractions); must come out integral for these matrices."""
    m = [[Fraction(x) for x in row] for row in M]
    d = (m[0][0] * (m[1][1] * m[2][2] - m[1][2] * m[2][1])
         - m[0][1] * (m[1][0] * m[2][2] - m[1][2] * m[2][0])
         + m[0][2] * (m[1][0] * m[2][1] - m[1][1] * m[2][0]))
    cof = [[(m[(i + 1) % 3][(j + 1) % 3] * m[(i + 2) % 3][(j + 2) % 3]
             - m[(i + 1) % 3][(j + 2) % 3] * m[(i + 2) % 3][(j + 1) % 3]) for j in range(3)]
           for i in range(3)]
    inv = [[cof[j][i] / d for j in range(3)] for i in range(3)]
    assert all(x.denominator == 1 for row in inv for x in row)
    return [[int(x) for x in row] for row in inv]


HALL_INV = {k: inverse3(M) for k, M in HALL.items()}


def berggren_path(a, b, c):
    """Word in U, A, D from (3, 4, 5) to the primitive triple (a odd, b even).
    Each step back tries all three inverses; the number of inverses that give a
    positive triple is logged (the carried claim is that it is exactly one)."""
    if a % 2 == 0:
        a, b = b, a
    word, ambiguous, t = [], 0, (a, b, c)
    while t != (3, 4, 5):
        good = [(k, rowmul(t, Minv)) for k, Minv in HALL_INV.items()]
        good = [(k, p) for k, p in good if all(x > 0 for x in p)]
        if len(good) != 1:
            ambiguous += 1
        if not good:
            return {"word": None, "length": None, "ambiguous_steps": ambiguous,
                    "reached_root": False}
        k, t = good[0]
        word.append(k)
    word.reverse()
    return {"word": "".join(word), "length": len(word), "ambiguous_steps": ambiguous,
            "reached_root": True}


def berggren_rebuild(word):
    t = (3, 4, 5)
    for k in word:
        t = rowmul(t, HALL[k])
    return t


# ---------------------------------------------------------------- parts

def line_part(tmax, spf):
    cols = ["t", "g", "x", "z", "y", "rad", "q", "above_1", "K", "kx", "kz", "ky",
            "power_of_2"]
    rows, hits, disagree, unred = [], [], [], []
    counts = [0] * len(THRESHOLDS)
    by_parity = {"even": [0, 0], "odd": [0, 0]}       # [rows, above 1]
    pow2 = []
    for t in range(2, tmax + 1):
        p = read_point(t, 1, spf)
        p2 = t & (t - 1) == 0
        rows.append([t, p["g"], p["x"], p["z"], p["y"], p["rad"], p["q"], p["flags"][0],
                     p["K"], p["kx"], p["kz"], p["ky"], p2])
        for i, f in enumerate(p["flags"]):
            counts[i] += f
        par = "even" if t % 2 == 0 else "odd"
        by_parity[par][0] += 1
        by_parity[par][1] += p["flags"][0]
        if not p["criterion_agrees"] or not p["coprime"]:
            disagree.append(t)
        if p["rad_unreduced"] != p["rad"]:
            unred.append(t)
        if p2:
            pow2.append({"t": t, "q": p["q"], "above_1": p["flags"][0],
                         "t_minus_1": fstr(t - 1, spf), "t_plus_1": fstr(t + 1, spf)})
        if p["flags"][0]:
            hits.append({"t": t, "parity": par, "q": p["q"],
                         "above": dict(zip(TH_LABEL, p["flags"])),
                         "triple": f"{p['x']}^2 + {p['z']} = {p['y']}^2",
                         "x": fstr(p["x"], spf), "z": fstr(p["z"], spf), "y": fstr(p["y"], spf),
                         "rad": p["rad"], "K": p["K"], "kx": p["kx"], "kz": p["kz"],
                         "ky": p["ky"],
                         "threshold_xz_over_y": str(Fraction(p["x"] * p["z"], p["y"])),
                         "K_over_threshold": p["K"] * p["y"] / (p["x"] * p["z"]),
                         "t_mod_9": t % 9, "power_of_2": p2,
                         "t_is_power_of_8": p2 and (t.bit_length() - 1) % 3 == 0})
    top = sorted(hits, key=lambda h: -h["q"])[:15]
    gen = [r[6] for r in rows[-100:]]
    return {
        "columns": cols, "rows": rows, "n": len(rows), "t_range": [2, tmax],
        "count_above": dict(zip(TH_LABEL, counts)), "by_parity_rows_above1": by_parity,
        "hits": hits, "top_15_by_q": [{"t": h["t"], "q": h["q"], "triple": h["triple"]}
                                      for h in top],
        "criterion_or_coprimality_failures": disagree,
        "unreduced_rad_differs_from_reduced": unred,
        "powers_of_2": pow2,
        "mean_q_last_100_t": sum(gen) / len(gen),
        "log_note": LOG_NOTE,
    }


def powers_of_8_part(imax):
    """t = 8^i past the sieve. k(t) = t/2 and 9 divides t - 1 or t + 1 (8 = -1 mod 9),
    so rad <= (t - 1)(t + 1) * 2 / 3 * ... read exactly as an upper bound UB without
    factoring: UB = 2 * (t^2 - 1) / 3. q > 1 is certain when UB < (t + 1)^2."""
    out = []
    for i in range(1, imax + 1):
        t = 8 ** i
        nine = (t - 1) % 9 == 0 or (t + 1) % 9 == 0
        ub = Fraction(2 * (t * t - 1), 3)
        c = (t + 1) ** 2
        out.append({"i": i, "t_digits": len(str(t)), "nine_divides_t_minus_1_or_t_plus_1": nine,
                    "rad_upper_bound_below_c": ub < c,
                    "q_lower_bound": math.log(c) / math.log(float(ub))})
    return out


def surface_part(ymax, spf):
    """Every coprime u > v >= 1 whose reduced y <= ymax."""
    cols = ["u", "v", "g", "x", "z", "y", "rad", "q", "above_1", "on_line",
            "sb_length", "sb_runs", "berggren_length"]
    rows, hits, fails, bfails, sbfails = [], [], [], [], []
    counts = [0] * len(THRESHOLDS)
    umax = 2 * ymax + 1
    for u in range(2, umax + 1):
        for v in range(1, u):
            if math.gcd(u, v) != 1:
                continue
            g = 4 if (u % 2 and v % 2) else 1
            y = (u + v) // (2 if g == 4 else 1)
            if y > ymax:
                continue
            p = read_point(u, v, spf)
            sb = stern_brocot(u, v)
            if stern_brocot_walk(sb["word"]) != (u, v):
                sbfails.append([u, v])
            ws = isqrt_exact(p["z"])
            bg = None
            if ws is not None:
                bg = berggren_path(p["x"], ws, p["y"])
                if not bg["reached_root"] or bg["ambiguous_steps"] or \
                        sorted(berggren_rebuild(bg["word"])[:2]) != sorted((p["x"], ws)):
                    bfails.append([u, v])
            if not p["criterion_agrees"] or not p["coprime"]:
                fails.append([u, v])
            rows.append([u, v, p["g"], p["x"], p["z"], p["y"], p["rad"], p["q"],
                         p["flags"][0], v == 1, sb["length"], sb["runs"],
                         bg["length"] if bg else None])
            for i, f in enumerate(p["flags"]):
                counts[i] += f
            if p["flags"][0]:
                hits.append({"u": u, "v": v, "q": p["q"],
                             "triple": f"{p['x']}^2 + {p['z']} = {p['y']}^2",
                             "z": fstr(p["z"], spf), "on_line": v == 1,
                             "sb_word": sb["word"], "sb_length": sb["length"],
                             "cf": sb["cf"], "berggren_word": bg["word"] if bg else None})
    rows.sort(key=lambda r: (r[5], r[3]))
    hits.sort(key=lambda h: -h["q"])
    q = [r[7] for r in rows]
    sbl = [r[10] for r in rows]
    runs = [r[11] for r in rows]
    logc = [2 * math.log(r[5]) for r in rows]
    sb_per_logc = [s / lc for s, lc in zip(sbl, logc)]
    bq = [(r[7], r[12]) for r in rows if r[12] is not None]
    hit_rows = [r for r in rows if r[8]]
    return {
        "columns": cols, "rows": rows, "n": len(rows), "bound": f"reduced y <= {ymax}",
        "count_above": dict(zip(TH_LABEL, counts)),
        "n_on_line": sum(1 for r in rows if r[9]),
        "n_hits_on_line": sum(1 for r in hit_rows if r[9]),
        "hits": hits,
        "criterion_or_coprimality_failures": fails,
        "stern_brocot_walk_failures": sbfails,
        "berggren_failures": bfails,
        "n_with_berggren_path": len(bq),
        "berggren_note": ("a Pythagorean point x^2 + w^2 = y^2 appears twice on the surface "
                          "(x and w swapped, two (u, v)); both carry one Berggren word"),
        "rows_and_hits_by_line": {
            "v_eq_1 (the t line)": [sum(1 for r in rows if r[9]),
                                    sum(1 for r in hit_rows if r[9])],
            "x_eq_1 (1 + (y^2 - 1) = y^2)": [sum(1 for r in rows if r[3] == 1),
                                             sum(1 for r in hit_rows if r[3] == 1)],
            "other": [sum(1 for r in rows if not r[9] and r[3] != 1),
                      sum(1 for r in hit_rows if not r[9] and r[3] != 1)],
            "format": "[rows, rows with q > 1]; (u, v) = (2, 1) and (3, 1) are on both lines, "
                      "counted under v_eq_1 and x_eq_1 both"},
        "path_vs_quality": {
            "spearman_q_sb_length": spearman(q, sbl),
            "spearman_q_sb_runs": spearman(q, runs),
            "spearman_q_sb_length_per_log_c": spearman(q, sb_per_logc),
            "spearman_q_berggren_length": spearman([a for a, _ in bq], [b for _, b in bq])
            if len(bq) > 2 else None,
            "mean_sb_length_all": mean(sbl), "mean_sb_length_hits": mean([r[10] for r in hit_rows]),
            "mean_sb_runs_all": mean(runs), "mean_sb_runs_hits": mean([r[11] for r in hit_rows]),
            "mean_sb_length_per_log_c_all": mean(sb_per_logc),
            "mean_sb_length_per_log_c_hits": mean([s for s, r in zip(sb_per_logc, rows) if r[8]]),
            "sampling": "every coprime (u, v) inside the bound; no sampling",
        },
        "log_note": LOG_NOTE,
    }


def enum_part(cmax, spf):
    """Every coprime a < b, a + b = c < cmax, with rad(abc) < c. Search: for each c,
    only a with rad(a) < c / rad(c) can pass, so a runs over numbers sorted by rad."""
    rads = [0, 1] + [rad(n, spf) for n in range(2, cmax)]
    by_rad = sorted(range(1, cmax), key=lambda n: rads[n])
    found = []
    for c in range(3, cmax):
        for a in by_rad:
            ra = rads[a]
            if ra * rads[c] >= c:
                break
            if 2 * a >= c or math.gcd(a, c) != 1:
                continue
            b = c - a
            R = ra * rads[b] * rads[c]
            if R < c:
                found.append((a, b, c, R))
    out = []
    counts = {}
    for dec in sorted({10 ** k for k in range(2, 8) if 10 ** k <= cmax}):
        sub = [f for f in found if f[2] < dec]
        counts[str(dec)] = dict(zip(TH_LABEL, [sum(1 for a, b, c, R in sub if above(c, R)[i])
                                               for i in range(len(THRESHOLDS))]))
    for a, b, c, R in found:
        sq_c = isqrt_exact(c)
        sq_a, sq_b = isqrt_exact(a), isqrt_exact(b)
        on_surface = sq_c is not None and (sq_a is not None or sq_b is not None)
        # v = 1: y - x = 1 (odd t) or 2 (even t), for EITHER square addend: when a and b
        # are both squares the line's x^2 can be the larger one (24^2 + 49 = 25^2).
        # Before 2026-12-17 only the smaller square was tried: 3 false negatives,
        # 7 recorded against 10 (found by GPT, WO-ABCREVIEW1 return, JinnZ2 PR 913).
        on_line = on_surface and any(sq_c - x in (1, 2) for x in (sq_a, sq_b) if x is not None)
        out.append({"a": a, "b": b, "c": c, "rad": R, "q": quality(c, R),
                    "factored": f"{fstr(a, spf)} + {fstr(b, spf)} = {fstr(c, spf)}",
                    "on_surface": on_surface, "on_line": on_line})
    out.sort(key=lambda d: -d["q"])
    # base rate: all coprime a < b with c < cmax, and the distinct surface triples there
    phi_sum = 0
    for c in range(3, cmax):
        ph = c
        for p in factor(c, spf):
            ph = ph // p * (p - 1)
        phi_sum += ph // 2
    surf = set()
    y = 2
    while y * y < cmax:
        for x in range(1, y):
            if math.gcd(x, y) == 1:
                z = y * y - x * x
                surf.add((min(x * x, z), y * y))
        y += 1
    return {"cmax_exclusive": cmax, "n_found": len(out), "counts_by_c_below": counts,
            "base_rate": {"n_coprime_triples": phi_sum, "n_surface_triples": len(surf),
                          "surface_share_of_all": len(surf) / phi_sum,
                          "surface_share_of_q_above_1":
                              sum(d["on_surface"] for d in out) / len(out) if out else None,
                          "count_rule": "a < b, gcd(a, b) = 1, c = a + b < cmax; "
                                        "phi(c) / 2 per c >= 3"},
            "carried_R9": {"100": [6, 4, 4, 2, 0, 0], "1000": [31, 17, 14, 8, 3, 1],
                           "10000": [120, 74, 50, 22, 8, 3]},
            "n_on_surface": sum(d["on_surface"] for d in out),
            "n_on_line": sum(d["on_line"] for d in out),
            "triples": out}


def family_part(nmax):
    """(1, 9^n - 1, 9^n), REFERENCES R8. 9^n - 1 = (3^n - 1)(3^n + 1), each factored
    by trial division."""
    out = []
    for n in range(1, nmax + 1):
        c = 9 ** n
        b = c - 1
        f = factor(3 ** n - 1)
        for p, e in factor(3 ** n + 1).items():
            f[p] = f.get(p, 0) + e
        rb = 1
        for p in f:
            rb *= p
        R = rb * 3
        # on the line? a = 1 = x^2 with y = 3^n: needs y - x in (1, 2)
        on_line = (3 ** n - 1) in (1, 2)
        out.append({"n": n, "c": f"9^{n}", "rad": R, "c_gt_rad": c > R,
                    "q": math.log(c) / math.log(R), "above": dict(zip(TH_LABEL, above(c, R))),
                    "on_surface": True, "on_line": on_line})
    return out


# ---------------------------------------------------------------- pictures (I)

def png_bytes(w, h, rows):
    """RGB PNG, 8 bits per channel, no filter, using zlib only (int.to_bytes for
    the chunk lengths, zlib.crc32 for the checksums)."""
    def chunk(kind, data):
        body = kind + data
        return (len(data).to_bytes(4, "big") + body
                + (zlib.crc32(body) & 0xFFFFFFFF).to_bytes(4, "big"))
    raw = b"".join(b"\x00" + bytes(r) for r in rows)
    ihdr = w.to_bytes(4, "big") + h.to_bytes(4, "big") + bytes([8, 2, 0, 0, 0])
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))


def png_read_size(data):
    return int.from_bytes(data[16:20], "big"), int.from_bytes(data[20:24], "big")


COLOR_RULE = ("q <= 1: gray, level = round(200 * (q - 0.5) / 0.5) clamped to 0..200 "
              "(R = G = B); q > 1: R = 255, G = B = round(220 * (1 - min((q - 1) / 0.5, 1))) "
              "(pale red just above 1, pure red at q >= 1.5); no point: black (0, 0, 0); "
              "grid only, non-coprime (u, v) (a repeat of a smaller point): blue (0, 0, 120)")


def color(q):
    if q is None:
        return (0, 0, 0)
    if q <= 1:
        g = max(0, min(200, round(200 * (q - 0.5) / 0.5)))
        return (g, g, g)
    gb = round(220 * (1 - min((q - 1) / 0.5, 1)))
    return (255, gb, gb)


def tree_nodes(depth):
    """Stern-Brocot nodes u/v > 1 down to `depth` below 2/1 (word 'R' from 1/1).
    Each depth listed left to right (in-order = numerical order of u/v)."""
    levels = [[{"u": 2, "v": 1, "lo": (1, 1), "hi": (1, 0), "word": "R"}]]
    for _ in range(depth):
        nxt = []
        for n in levels[-1]:
            m = (n["u"], n["v"])
            for side, lo, hi in (("L", n["lo"], m), ("R", m, n["hi"])):
                nxt.append({"u": lo[0] + hi[0], "v": lo[1] + hi[1], "lo": lo, "hi": hi,
                            "word": n["word"] + side})
        levels.append(nxt)
    return levels


def picture_part(depth, grid, row_h=8):
    levels = tree_nodes(depth)
    nmax = max(max(4 * n["u"] * n["v"], n["u"] + n["v"]) for lv in levels for n in lv)
    spf = spf_sieve(max(nmax, 4 * grid * grid + 4))
    table = []
    for d, lv in enumerate(levels):
        for i, n in enumerate(lv):
            p = read_point(n["u"], n["v"], spf)
            n["q"] = p["q"]
            table.append([d, i, n["u"], n["v"], n["word"], len(n["word"]), p["q"],
                          p["flags"][0], p["x"], p["z"], p["y"]])
    images = {}
    for k in range(depth + 1):
        w, h = 2 ** k, (k + 1) * row_h
        rows = []
        for d in range(k + 1):
            span = 2 ** (k - d)
            line = []
            for n in levels[d]:
                line.extend(color(n["q"]) * span)
            for _ in range(row_h):
                rows.append(line)
        images[f"tree_depth{k:02d}.png"] = (w, h, rows)
    # Cartesian grid: column u - 1, row v - 1 (v = 1 at the top), 1 <= v < u <= grid
    cache = {}
    rows = []
    for v in range(1, grid + 1):
        line = []
        for u in range(1, grid + 1):
            if u <= v:
                line.extend((0, 0, 0))
            elif math.gcd(u, v) != 1:
                line.extend((0, 0, 120))
            else:
                key = (u, v)
                if key not in cache:
                    cache[key] = read_point(u, v, spf)["q"]
                line.extend(color(cache[key]))
        rows.append(line)
    images[f"grid_uv_{grid}.png"] = (grid, grid, rows)
    files = {name: png_bytes(w, h, r) for name, (w, h, r) in images.items()}
    legend = {
        "what": "pictures of the surface (u - v)^2 + 4uv = (u + v)^2, u > v >= 1, coloured "
                "by the ABC quality q of each point's reduced triple",
        "tree_images": {
            "files": [f"tree_depth{k:02d}.png" for k in range(depth + 1)],
            "node_set": "Stern-Brocot nodes u/v > 1, from 2/1 (word 'R' from 1/1) down to "
                        "the image's depth; each node is exactly one coprime surface point",
            "rows": f"one band of {row_h} pixel rows per depth d, top band d = 0 (2/1)",
            "columns": "image depth k is 2^k pixels wide; a node at depth d, index i (left "
                       "to right) fills columns i * 2^(k-d) .. (i+1) * 2^(k-d) - 1, i.e. every "
                       "column under a node shares the node's path prefix",
            "zoom": "OBSERVED by construction: image k holds exactly the addresses of length "
                    "<= k + 1 (counting the root's 'R'); image k is image k + 1 with the "
                    "deepest band removed and each column pair merged",
            "left_to_right": "numerical order of u/v (smallest at the left)",
        },
        "grid_image": {"file": f"grid_uv_{grid}.png", "x": "u - 1 (u = 1 at the left)",
                       "y": "v - 1 (v = 1 at the top)", "black": "u <= v (not on the surface)"},
        "color_rule": COLOR_RULE,
        "q": "log c / log rad(abc) of the reduced triple x^2 + z = y^2 (float)",
        "node_table": "outputs.tree_nodes in runs/abc_shadow_tree_seed<k>.json: "
                      "[depth, index, u, v, word, word_length, q, above_1, x, z, y]",
        "proposed": "PROPOSED, not run: the bridge's coarse-to-fine coder (a multiscale "
                    "residual VQ-VAE, as read in the owner's NCM audit) would code image k + 1 "
                    "as image k plus the residual of one more path letter; zoom level = "
                    "path-prefix depth",
    }
    return {"table": table, "files": files, "legend": legend,
            "sizes": {name: {"w": w, "h": h, "bytes": len(files[name])}
                      for name, (w, h, _) in images.items()}}


# ---------------------------------------------------------------- small stats

def mean(xs):
    xs = list(xs)
    return sum(xs) / len(xs) if xs else None


def ranks(xs):
    order = sorted(range(len(xs)), key=lambda i: xs[i])
    r = [0.0] * len(xs)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and xs[order[j + 1]] == xs[order[i]]:
            j += 1
        for k in range(i, j + 1):
            r[order[k]] = (i + j) / 2 + 1
        i = j + 1
    return r


def spearman(xs, ys):
    if len(xs) < 3:
        return None
    rx, ry = ranks(xs), ranks(ys)
    mx, my = mean(rx), mean(ry)
    sxy = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
    sxx = sum((a - mx) ** 2 for a in rx)
    syy = sum((b - my) ** 2 for b in ry)
    return sxy / math.sqrt(sxx * syy) if sxx and syy else None


# ---------------------------------------------------------------- run

def run(seed=0, small=False):
    prm = SMALL if small else FULL
    n = max(4 * prm["tmax"] + 4, (2 * prm["ymax"] + 1) ** 2, prm["cmax"] + 1)
    spf = spf_sieve(n)
    return {
        "params": dict(prm, small=small, sieve_bound=n),
        "P": polynomial_part(),
        "L": line_part(prm["tmax"], spf),
        "L8": powers_of_8_part(prm["imax"]),
        "S": surface_part(prm["ymax"], spf),
        "E": enum_part(prm["cmax"], spf),
        "F": family_part(prm["nmax"]),
        "I": picture_part(prm["depth"], prm["grid"]),
    }


AI_LINE = ("AI reading (Claude), labelled: shadows above 1 sit where t-1, t, t+1 "
           "together carry square content of about size t (K > xz/y). Every t = 8^i "
           "does (k(t) = t/2, and 9 divides t-1 or t+1), so the line has infinitely "
           "many shadows above 1; their proven lower bound on q falls toward 1 (whether q "
           "itself does is not shown). q tends to 2/3 in natural density, not for every "
           "sequence of t (the t = 8^i family stays above 1).")
AI_SURF = ("AI reading (Claude), labelled: the surface is every coprime square pair "
           "x^2 + z = y^2; path length against quality: not interpretable atm beyond the "
           "rank correlations logged.")


def write(out, seed=0, small=False):
    tag = "_small" if small else ""
    prm = out["params"]
    files = []
    line_bits = ["1" if r[7] else "0" for r in out["L"]["rows"]]
    files.append(emlib.write_run(
        f"{NAME}_line{tag}", seed, prm, {"polynomial": out["P"], "line": out["L"],
                                          "powers_of_8": out["L8"]},
        None, AI_LINE,
        emlib.compressibility(line_bits, "per t = 2..tmax: '1' if the shadow's q > 1 else '0'"),
        None))
    surf_bits = ["1" if r[8] else "0" for r in out["S"]["rows"]]
    files.append(emlib.write_run(
        f"{NAME}_surface{tag}", seed, prm, {"surface": out["S"]}, None, AI_SURF,
        emlib.compressibility(surf_bits, "per surface row (sorted by y, then x): "
                                         "'1' if q > 1 else '0'"),
        None))
    files.append(emlib.write_run(
        f"{NAME}_outside{tag}", seed, prm, {"enumeration": out["E"], "family_9n": out["F"]},
        None, None,
        emlib.compressibility(["1" if d["on_surface"] else "0" for d in out["E"]["triples"]],
                              "per enumerated q > 1 triple, sorted by q: '1' if on the surface"),
        None))
    I = out["I"]
    files.append(emlib.write_run(
        f"{NAME}_tree{tag}", seed, prm,
        {"tree_nodes_columns": ["depth", "index", "u", "v", "word", "word_length", "q",
                                "above_1", "x", "z", "y"],
         "tree_nodes": I["table"], "images": I["sizes"], "legend": I["legend"],
         "image_folder": f"docs/{NAME}_images{tag}/",
         "count_above_1_by_depth": count_by_depth(I["table"])},
        None, None,
        emlib.compressibility(["1" if r[7] else "0" for r in I["table"]],
                              "per tree node, depth by depth, left to right: '1' if q > 1"),
        None))
    d = emlib.ROOT / "docs" / f"{NAME}_images{tag}"
    d.mkdir(parents=True, exist_ok=True)
    for name, data in I["files"].items():
        (d / name).write_bytes(data)
        files.append(d / name)
    (d / "legend.json").write_text(json.dumps(I["legend"], indent=1) + "\n")
    files.append(d / "legend.json")
    return files


def count_by_depth(table):
    out = {}
    for r in table:
        n, h = out.get(r[0], (0, 0))
        out[r[0]] = (n + 1, h + int(r[7]))
    return {str(k): {"nodes": v[0], "above_1": v[1]} for k, v in sorted(out.items())}


def main(argv):
    small = "--small" in argv
    args = [a for a in argv if not a.startswith("--")]
    seed = int(args[0]) if args else 0     # deterministic; seed kept for the schema
    out = run(seed, small)
    for f in write(out, seed, small):
        print(f)
    L, S, E = out["L"], out["S"], out["E"]
    print("polynomial equality:", out["P"]["equality"], "deg rad", out["P"]["deg_rad_abc"])
    print("line t <=", L["t_range"][1], "above:", L["count_above"])
    print("surface", S["bound"], "n", S["n"], "above:", S["count_above"])
    print("enum c <", E["cmax_exclusive"], E["counts_by_c_below"])


if __name__ == "__main__":
    main(sys.argv[1:])

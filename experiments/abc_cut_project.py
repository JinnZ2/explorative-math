"""abc_cut_project -- the abc shadow pieces set beside the cut-and-project route.

CC0. Co-authored (JinnZ2, Claude). Stdlib only. EXPERIMENTAL.
Pre-registration: docs/prereg/prereg_abc_cut_project_2026-12-29.json, committed
(824d2f1) before this file was written. Write-up: docs/abc_cut_project_2026-12-29.md.

Nothing here is a statement about the abc conjecture being true or false. Three
small measurements test three links between the two routes:

  A  control: the Fibonacci model set (Z^2, window [-1, tau - 1)).
     Does the instrument see what a model set looks like? (P1)
  B  the 7-smooth integers on the line log n: a linear, injective map of the
     exponent lattice Z^4 with dense image (the first two parts of a
     cut-and-project scheme), selected by "all exponents >= 0".
     Is that selection a compact window (model set) or not? (P2, P3)
  C  the shadows of (t-1)^2 + 4t = (t+1)^2, recomputed from scratch.
     Does the q > 1 set sit in one finite-rank lattice, so the backward route
     has something finite to recover? (P4, P5)

  python3 experiments/abc_cut_project.py [seed]          (about 2 s)
  python3 experiments/abc_cut_project.py [seed] --small  (own run file)

The seed is logged for the schema; no step here draws random numbers.
"""
import bisect
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import emlib  # noqa: E402

NAME = "abc_cut_project"
TAU = (1 + math.sqrt(5)) / 2
TAU_C = (1 - math.sqrt(5)) / 2        # Galois conjugate of tau
SMOOTH_PRIMES = (2, 3, 5, 7)

FULL = {"fib_X": (250, 500, 1000, 2000), "smooth_X": tuple(range(10, 41, 2)),
        "slope_from": 20, "abc_T": (100, 1000, 10000, 30000)}
SMALL = {"fib_X": (250, 500), "smooth_X": tuple(range(10, 25, 2)),
         "slope_from": 16, "abc_T": (100, 1000, 3000)}


# ---------------------------------------------------------------- A: control
def fibonacci_model_set(X):
    """Points x = m + n*tau in [0, X] whose internal coordinate m + n*tau'
    lies in W = [-1, tau - 1). Returns the sorted points."""
    pts = []
    n_hi = int(X / math.sqrt(5)) + 3
    for n in range(-3, n_hi + 1):
        lo = -1 - n * TAU_C
        hi = (TAU - 1) - n * TAU_C
        for m in range(math.ceil(lo) - 1, math.floor(hi) + 2):
            s = m + n * TAU_C
            if -1 <= s < TAU - 1:
                x = m + n * TAU
                if 0 <= x <= X:
                    pts.append(x)
    pts.sort()
    return pts


def gap_lengths(pts, sep=1e-9):
    gaps = sorted(b - a for a, b in zip(pts, pts[1:]))
    clusters = []
    for g in gaps:
        if clusters and g - clusters[-1][-1] <= sep:
            clusters[-1].append(g)
        else:
            clusters.append([g])
    return [{"length": sum(c) / len(c), "count": len(c)} for c in clusters]


def part_A(cfg):
    density = TAU / math.sqrt(5)      # vol(W) / |det [[1, tau], [1, tau']]|
    rows = []
    for X in cfg["fib_X"]:
        pts = fibonacci_model_set(X)
        gl = gap_lengths(pts)
        rows.append({"X": X, "N": len(pts), "N_over_X": len(pts) / X,
                     "gap_lengths": gl,
                     "min_gap": min(b - a for a, b in zip(pts, pts[1:]))})
    last = rows[-1]
    two = len(last["gap_lengths"]) == 2
    ratio = (last["gap_lengths"][1]["length"] / last["gap_lengths"][0]["length"]
             if two else None)
    p1 = (two and abs(ratio - TAU) < 1e-9
          and abs(last["N_over_X"] - density) < 0.01
          and all(abs(r["min_gap"] - 1.0) < 1e-9 for r in rows))
    return {"window": "[-1, tau - 1)", "lattice": "Z^2 via (m + n tau, m + n tau')",
            "density_expected": density, "rows": rows,
            "gap_ratio_at_largest_X": ratio,
            "P1": "HOLDS" if p1 else "FAILS",
            "bound": "float64; gap lengths closer than 1e-9 are one length"}


# ------------------------------------------------------ B: 7-smooth on log n
def smooth_integers(xmax, primes=SMOOTH_PRIMES):
    """Every n built from `primes` with log n <= xmax, as (n, exponent tuple).
    The loop bounds carry a 1e-12 slack for pruning only; membership is decided
    by math.log(n) <= xmax on the exact integer."""
    lp = [math.log(p) for p in primes]
    out = []

    def walk(i, partial_log, n, exps):
        if i == len(primes):
            if math.log(n) <= xmax:
                out.append((n, tuple(exps)))
            return
        e, pl, nn = 0, partial_log, n
        while pl <= xmax + 1e-12:
            walk(i + 1, pl, nn, exps + [e])
            e += 1
            pl += lp[i]
            nn *= primes[i]

    walk(0, 0.0, 1, [])
    return out


_SORTED = {}


def sorted_smooth(xmax, primes=SMOOTH_PRIMES):
    """Sorted exact integers and their float logs, computed once per (xmax, primes)."""
    key = (xmax, tuple(primes))
    if key not in _SORTED:
        ns = sorted(n for n, _ in smooth_integers(xmax, primes))
        _SORTED[key] = (ns, [math.log(n) for n in ns])
    return _SORTED[key]


def window(ns, logs, X):
    """The exact integers whose log lies in (X - 1, X]."""
    return ns[bisect.bisect_right(logs, X - 1):bisect.bisect_right(logs, X)]


def log_gap(n1, n2):
    """log(n2 / n1) for exact integers n2 > n1, without losing the difference."""
    return math.log1p((n2 - n1) / n1)


def lsq_slope(xs, ys):
    mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
    sxx = sum((x - mx) ** 2 for x in xs)
    return sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sxx


def part_B(cfg, primes=SMOOTH_PRIMES):
    Xs = cfg["smooth_X"]
    ns, logs = sorted_smooth(max(Xs), primes)
    exact_distinct = len(set(ns)) == len(ns)          # injective on Z^k_{>=0}
    float_collisions = len(logs) - len(set(logs))
    rows = []
    for X in Xs:
        N = bisect.bisect_right(logs, X)
        inside = window(ns, logs, X)
        mg = (min(log_gap(a, b) for a, b in zip(inside, inside[1:]))
              if len(inside) > 1 else None)
        rows.append({"X": X, "N": N, "N_over_X": N / X, "min_gap": mg,
                     "points_in_window": len(inside)})
    sel = [r for r in rows if r["X"] >= cfg["slope_from"]]
    slope = lsq_slope([math.log(r["X"]) for r in sel], [math.log(r["N"]) for r in sel])
    leading = 1.0
    for p in primes:
        leading *= math.log(p)
    leading = 1.0 / (math.factorial(len(primes)) * leading)
    rising = all(b["N_over_X"] > a["N_over_X"] for a, b in zip(rows, rows[1:]))
    gaps = [r["min_gap"] for r in rows if r["min_gap"] is not None]
    p2 = exact_distinct and gaps[-1] < 1e-3 and gaps[-1] < gaps[0]
    p3 = rising and 3.0 <= slope <= 4.0
    return {"primes": list(primes), "lattice": "Z^%d exponent vectors" % len(primes),
            "map": "log n = sum of e_p log p (linear in the exponents)",
            "selection": "all exponents >= 0 (a cone in Z^4), not a strip over a compact window",
            "points_enumerated": len(ns), "exact_integers_distinct": exact_distinct,
            "float_log_collisions": float_collisions,
            "rows": rows, "slope_fit_from_X": cfg["slope_from"], "slope": slope,
            "leading_term_coefficient": leading,
            "leading_term_at_largest_X": leading * max(Xs) ** len(primes),
            "N_over_X_rising_every_step": rising,
            "P2": "HOLDS" if p2 else "FAILS", "P3": "HOLDS" if p3 else "FAILS",
            "bound": ("min_gap from exact integers (log1p of the exact difference); "
                      "float_log_collisions counts how many logs float64 cannot tell "
                      "apart, an instrument bound, not a collision of the map")}


# --------------------------------------------------------- C: the abc line
def spf_sieve(n):
    spf = list(range(n + 1))
    for i in range(2, int(n ** 0.5) + 1):
        if spf[i] == i:
            for j in range(i * i, n + 1, i):
                if spf[j] == j:
                    spf[j] = i
    return spf


def primes_of(n, spf):
    ps = set()
    while n > 1:
        p = spf[n]
        ps.add(p)
        while n % p == 0:
            n //= p
    return ps


def shadow(t, spf):
    """Reduced shadow at t: even t -> (t-1)^2 + 4t = (t+1)^2;
    odd t -> ((t-1)/2)^2 + t = ((t+1)/2)^2. In both cases the distinct primes
    of abc are those of (t-1) t (t+1) (for odd t one of (t-1)/2, (t+1)/2 is even)."""
    if t % 2 == 0:
        a, b, c = (t - 1) ** 2, 4 * t, (t + 1) ** 2
    else:
        a, b, c = ((t - 1) // 2) ** 2, t, ((t + 1) // 2) ** 2
    assert a + b == c
    ps = primes_of(t - 1, spf) | primes_of(t, spf) | primes_of(t + 1, spf)
    r = 1
    for p in ps:
        r *= p
    return a, b, c, r, ps


def part_C(cfg):
    Ts = cfg["abc_T"]
    spf = spf_sieve(max(Ts) + 1)
    hits, support, all_support = 0, set(), set()
    rows, hit_ts, i = [], [], 0
    for t in range(2, max(Ts) + 1):
        a, b, c, r, ps = shadow(t, spf)
        all_support |= ps
        if c > r:                                    # q > 1, integer comparison
            hits += 1
            support |= ps
            hit_ts.append(t)
        if i < len(Ts) and t == Ts[i]:
            primes_to_T = sum(1 for k in range(2, t + 2) if spf[k] == k)
            rows.append({"T": t, "shadows": t - 1, "q_above_1": hits,
                         "support_rank_hits": len(support),
                         "support_rank_all_shadows": len(all_support),
                         "primes_up_to_T_plus_1": primes_to_T})
            i += 1
    by_T = {r["T"]: r for r in rows}
    p4 = by_T.get(10000, {}).get("q_above_1") == 78 if 10000 in by_T else None
    grows = all(b["support_rank_hits"] > a["support_rank_hits"] for a, b in zip(rows, rows[1:]))
    p5 = None
    if 1000 in by_T and 10000 in by_T:
        p5 = (by_T[10000]["support_rank_hits"] >= 2 * by_T[1000]["support_rank_hits"]
              and grows)
    return {"identity": "(t-1)^2 + 4t = (t+1)^2", "rows": rows,
            "hit_t_first_20": hit_ts[:20],
            "support_rank_grows_every_step": grows,
            "P4": None if p4 is None else ("HOLDS" if p4 else "FAILS"),
            "P5": None if p5 is None else ("HOLDS" if p5 else "FAILS"),
            "bound": "every t in 2..T, exact integers; q > 1 read as c > rad(abc)"}


# ----------------------------------- D: EXPLORE (not pre-registered)
def rad_trial(n):
    r, p = 1, 2
    while p * p <= n:
        if n % p == 0:
            r *= p
            while n % p == 0:
                n //= p
        p += 1 if p == 2 else 2
    return r * n if n > 1 else r


def abc_of_pair(n1, n2):
    """The triple a + b = c with a = n1/g, c = n2/g, b = (n2 - n1)/g, g = gcd."""
    g = math.gcd(n1, n2)
    a, c = n1 // g, n2 // g
    b = c - a
    r = rad_trial(a) * rad_trial(b) * rad_trial(c)   # a, b, c pairwise coprime
    return {"a": a, "b": b, "c": c, "rad": r, "q": math.log(c) / math.log(r),
            "q_above_1": c > r}


def part_D(cfg, primes=SMOOTH_PRIMES):
    """Where the two routes touch. In the log picture of B, the closest pairs of
    points are lattice vectors whose projection is nearly 0. Each such pair is an
    abc triple whose two outer terms are smooth (rad at most the product of
    the primes: 210 for 2..7, 510510 for 2..17)."""
    xmax = max(cfg["smooth_X"])
    ns, logs = sorted_smooth(xmax, primes)
    prod = 1
    for p in primes:
        prod *= p
    consecutive = [(a, b) for a, b in zip(ns, ns[1:]) if b - a == 1]
    rows = []
    for X in cfg["smooth_X"]:
        inside = window(ns, logs, X)
        g, n1, n2 = min((log_gap(a, b), a, b) for a, b in zip(inside, inside[1:]))
        t = abc_of_pair(n1, n2)
        rows.append(dict(X=X, n1=n1, n2=n2, log_gap=g, **t))
    # sufficient condition (DERIVED): rad(a c) <= 210 and rad(b) <= b, so
    # 210 * b < c gives q > 1; b / c = 1 - n1/n2, so log_gap < -log(1 - 1/210)
    cut = -math.log(1 - 1 / prod)
    below = [r for r in rows if r["log_gap"] < cut]
    return {"label": "EXPLORE: not in the pre-registration",
            "consecutive_7_smooth_pairs": len(consecutive),
            "largest_consecutive_pair": list(consecutive[-1]),
            "consecutive_pairs": [list(p) for p in consecutive],
            "consecutive_pairs_q_above_1": sum(1 for a, b in consecutive
                                               if abc_of_pair(a, b)["q_above_1"]),
            "closest_pair_per_window": rows,
            "sufficient_log_gap_for_q_above_1": cut,
            "windows_below_cut": len(below),
            "windows_below_cut_all_q_above_1": all(r["q_above_1"] for r in below),
            "repeated_reduced_ratios": len({(r["a"], r["c"]) for r in rows}),
            "bound": ("smooth set enumerated to log n <= " + str(xmax)
                      + "; consecutive pairs are complete there only because the largest "
                      "is far below that bound (Stormer's theorem, carried, not run)")}


# ------------------------------------------------ 7D addendum (Q1-Q6)
PRIMES_7D = (2, 3, 5, 7, 11, 13, 17)


def lattice_share(tmax, prime_sets):
    """Of the q > 1 shadows with t <= tmax, how many have every prime of
    (t-1) t (t+1) inside each prime set (= fit in that k-direction lattice)."""
    spf = spf_sieve(tmax + 1)
    hits, held, support = [], {len(ps): [] for ps in prime_sets}, set()
    for t in range(2, tmax + 1):
        a, b, c, r, ps = shadow(t, spf)
        if c > r:
            hits.append(t)
            support |= ps
            for pset in prime_sets:
                if ps <= set(pset):
                    held[len(pset)].append(t)
    return {"tmax": tmax, "q_above_1": len(hits), "distinct_primes_used": len(support),
            "held_by_lattice": {str(k): {"count": len(v), "t": v} for k, v in held.items()}}


def run7(cfg):
    B = part_B(cfg, PRIMES_7D)
    D = part_D(cfg, PRIMES_7D)
    tmax = 10000 if 10000 in cfg["abc_T"] else max(cfg["abc_T"])
    E = lattice_share(tmax, (SMOOTH_PRIMES, PRIMES_7D))
    gaps = [r["min_gap"] for r in B["rows"] if r["min_gap"] is not None]
    slope = B["slope"]
    top7 = max(r["q"] for r in D["closest_pair_per_window"])
    full = 40 in cfg["smooth_X"] and tmax == 10000
    v = {
        "Q1": "HOLDS" if (B["exact_integers_distinct"] and (not full or gaps[-1] < 1e-7))
              else "FAILS",
        "Q2": "HOLDS" if (B["N_over_X_rising_every_step"]
                          and (not full or 4.5 <= slope <= 7.0)) else "FAILS",
        "Q3": ("HOLDS" if (D["consecutive_7_smooth_pairs"] == 108
                           and D["largest_consecutive_pair"] == [11859210, 11859211])
               else "FAILS") if full else None,
        "Q4": "HOLDS" if (D["windows_below_cut_all_q_above_1"]
                          and (not full or D["windows_below_cut"] >= 10)) else "FAILS",
        "Q5": "HOLDS" if top7 < 1.5679 else "FAILS",
        "Q6": ("HOLDS" if (E["held_by_lattice"]["4"]["count"] <= 15
                           and E["held_by_lattice"]["7"]["count"] <= 30) else "FAILS")
              if tmax == 10000 else None,
    }
    D["note"] = ("key names say 7_smooth because the 4D run named them; here the set "
                 "is the 17-smooth integers (primes 2..17)")
    return {"B_smooth_7d": B, "D_touch_point_7d": D, "E_lattice_share": E,
            "top_q_closest_pairs_7d": top7, "predictions": v}


def run(cfg):
    return {"A_control": part_A(cfg), "B_smooth": part_B(cfg), "C_abc_line": part_C(cfg),
            "D_explore_touch_point": part_D(cfg)}


def main(argv):
    small = "--small" in argv
    args = [a for a in argv if not a.startswith("--")]
    seed = int(args[0]) if args else 0
    cfg = SMALL if small else FULL
    out = run(cfg)
    verdicts = {k: out[part][k] for part, k in
                (("A_control", "P1"), ("B_smooth", "P2"), ("B_smooth", "P3"),
                 ("C_abc_line", "P4"), ("C_abc_line", "P5"))}
    out["predictions"] = verdicts
    prm = {"config": {k: list(v) if isinstance(v, tuple) else v for k, v in cfg.items()},
           "small": small, "prereg": "docs/prereg/prereg_abc_cut_project_2026-12-29.json",
           "prereg_commit": "824d2f11d6ae23b06cf055f89f53acb7d33966bc"}
    path = emlib.write_run(
        NAME + ("_small" if small else ""), seed, prm, out, None, None,
        None, None, strict_json=True)
    print(path)
    for k, v in verdicts.items():
        print(k, v)
    out7 = run7(cfg)
    prm7 = dict(prm, primes=list(PRIMES_7D),
                prereg="docs/prereg/prereg_abc_cut_project_7d_2026-12-29.json",
                prereg_commit="fb6b2a02cc24ebab95b3102c9656aa455f5132c3")
    path7 = emlib.write_run(
        NAME + "_7d" + ("_small" if small else ""), seed, prm7, out7, None, None,
        None, None, strict_json=True)
    print(path7)
    for k, v in out7["predictions"].items():
        print(k, v)
    return out


if __name__ == "__main__":
    main(sys.argv[1:])

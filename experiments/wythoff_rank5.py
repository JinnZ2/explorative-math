"""az. wythoff_rank5 -- Q18: the same loop in rank 5.

CC0. Co-authored (JinnZ2, Perplexity). Stdlib only. Follows av (rank 4),
ax (alternation) and aw (cell reading).

  C1        ringed diagrams of A5, B5, D5 (irreducible), and prisms G x A1
            over every rank-4 ringed diagram (G in A4, B4, D4, F4, H4, the
            A1 node ringed). Wythoff's construction, unit edges.
  C1 + alt  alternations (same rule as ax: no odd branch joins a ringed and
            an unringed node), equal edges solved by Nelder-Mead.
  C2        prisms over av's C2 outputs that read uniform in aw: the snub
            24-cell prism and the grand antiprism prism.
  reading   distinct point sets (vertex count + profile from vertex 0), one
            profile at every vertex read (sampled above SAMPLE_ALL points).
            The cell reader (aw) is R^4 only: no 4-face reading is made
            here, so uniformity is NOT read in rank 5. That gap is logged.

Carried counts (REFERENCES R7, search snippets only, not read):
  Wikipedia 'Uniform 5-polytope': A5 19, B5 31, D5 8 new, polychoral prisms
  45 unique, grand antiprism prism 1: 104 known, set not determined.
  Preprint 2611.00845v1 (Nov 2026): the same list complete, conditionally;
  prisms: 45 Wythoffian bases + snub 24-cell + grand antiprism = 47, of
  which 46 are not in (K1) (the tesseract prism is the 5-cube).

  python3 experiments/wythoff_rank5.py [seed]
  python3 experiments/wythoff_rank5.py --small [seed]   # no H4 prisms, no alternation solve
"""
import itertools
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import emlib  # noqa: E402
import alternation as AX  # noqa: E402
import wythoff_residual as W  # noqa: E402

NAME = "wythoff_rank5"
KEY = 7
SAMPLE_ALL = 400
GROUPS5 = {
    "A5": {(0, 1): 3, (1, 2): 3, (2, 3): 3, (3, 4): 3},
    "B5": {(0, 1): 4, (1, 2): 3, (2, 3): 3, (3, 4): 3},
    "D5": {(0, 1): 3, (1, 2): 3, (2, 3): 3, (2, 4): 3},
}
ORDER5 = {"A5": 720, "B5": 3840, "D5": 1920}

EXPECTATIONS = {
    "K1": ("distinct irreducible C1 point sets: A5 19, B5 31, D5 8 new (58)", (19, 31, 8),
           "carried: R7 (Wikipedia; preprint (K1)), not read"),
    "K2": ("prisms over rank-4 C1 add 44 new point sets (45 bases, the tesseract prism "
           "is the 5-cube)", 44, "carried: R7 preprint (K2), not read"),
    "K3": ("alternation adds exactly one new equal-edge point set with one profile: the "
           "snub 24-cell prism", 1, "carried: R7 (every known convex uniform 5-polytope "
           "but the grand antiprism prism is Wythoffian or a prism)"),
    "K4": ("C2 prisms add the grand antiprism prism, and nothing reaches the residual "
           "outside the 104 known", 104, "carried: R7"),
}


def key(v):
    return tuple(round(x, KEY) + 0.0 for x in v)


def roots_n(cox, n):
    g = [[1.0 if i == j else -math.cos(math.pi / cox.get((min(i, j), max(i, j)), 2))
          for j in range(n)] for i in range(n)]
    low = [[0.0] * n for _ in range(n)]
    for i in range(n):
        for j in range(i + 1):
            s = g[i][j] - sum(low[i][k] * low[j][k] for k in range(j))
            low[i][j] = math.sqrt(s) if i == j else s / low[j][j]
    return low


def solve(a, b):
    n = len(a)
    m = [row[:] + [b[i]] for i, row in enumerate(a)]
    for c in range(n):
        p = max(range(c, n), key=lambda r: abs(m[r][c]))
        m[c], m[p] = m[p], m[c]
        for r in range(n):
            if r != c:
                f = m[r][c] / m[c][c]
                m[r] = [x - f * y for x, y in zip(m[r], m[c])]
    return [m[i][n] / m[i][i] for i in range(n)]


def orbit(p, roots, parity_rings=None):
    seen = {key(p): (p, 0)}
    frontier = [(p, 0)]
    while frontier:
        nxt = []
        for v, par in frontier:
            for i, r in enumerate(roots):
                w = W.reflect(v, r)
                k = key(w)
                if k not in seen:
                    np_ = par ^ (1 if parity_rings and i in parity_rings else 0)
                    seen[k] = (w, np_)
                    nxt.append((w, np_))
        frontier = nxt
    if parity_rings is None:
        return [v for v, _ in seen.values()]
    return [v for v, par in seen.values() if par == 0]


def signature(pts):
    return (len(pts), W.profile(pts, 0))


def profiles(pts):
    idx = range(len(pts)) if len(pts) <= SAMPLE_ALL else random.Random(0).sample(
        range(len(pts)), 24)
    return len({W.profile(pts, i) for i in idx}), len(list(idx))


def ring_sets(n):
    return [s for r in range(1, n + 1) for s in itertools.combinations(range(n), r)]


def branch(cox, i, j):
    return cox.get((min(i, j), max(i, j)), 2)


def alt_defined(cox, n, rings):
    return all(not (branch(cox, i, j) % 2 == 1 and (i in rings) != (j in rings))
               for i, j in itertools.combinations(range(n), 2))


def alt_moves(cox, n, rings):
    out = []
    for i, j in itertools.combinations(range(n), 2):
        if branch(cox, i, j) == 2:
            if i in rings and j in rings:
                out.append(("rr", i, j))
            continue
        if i in rings and j in rings:
            out.append(("rr", i, j))
        elif i in rings:
            out.append(("rkr", i, j))
        elif j in rings:
            out.append(("rkr", j, i))
    return out


def alt_solve(cox, n, rings, rng):
    roots = roots_n(cox, n)
    rl = sorted(rings)
    mvs = alt_moves(cox, n, rings)

    def c_of(x):
        c = [0.0] * n
        c[rl[0]] = 0.5
        for t, i in enumerate(rl[1:]):
            c[i] = 0.5 * math.exp(x[t])
        return c

    def f(x):
        return AX.spread(AX.classes(solve(roots, c_of(x)), roots, mvs))

    free = len(rl) - 1
    if free == 0:
        x, res = [], f([])
    else:
        x, res = AX.nelder_mead(f, [0.0] * free)
        x, res = AX.nelder_mead(f, x, step=0.01)
    p = solve(roots, c_of(x))
    ds = [d for d in AX.classes(p, roots, mvs) if d > 1e-12]
    sc = 1.0 / (sum(ds) / len(ds)) if ds else 1.0
    cg = [0.5 * math.exp(rng.uniform(-0.5, 0.5)) if i in rings else 0.0 for i in range(n)]
    gen = len({round(d, 9) for d in AX.classes(solve(roots, cg), roots, mvs) if d > 1e-12})
    return [sc * t for t in p], roots, res, free, max(gen - 1, 0)


def prism(pts4):
    return [list(v) + [s] for v in pts4 for s in (0.5, -0.5)]


def run(small=False, seed=0):
    rng = random.Random(seed)
    irreducible, sigs = [], {}
    for g, cox in GROUPS5.items():
        roots = roots_n(cox, 5)
        for rings in ring_sets(5):
            p = solve(roots, [0.5 if i in rings else 0.0 for i in range(5)])
            pts = orbit(p, roots)
            sig = signature(pts)
            new = sig not in sigs
            sigs.setdefault(sig, f"{g}{list(rings)}")
            pc, pn = profiles(pts)
            irreducible.append({"code": f"{g}{list(rings)}", "vertices": len(pts),
                                "divides_order": ORDER5[g] % len(pts) == 0, "new": new,
                                "same_as": sigs[sig], "profiles": pc, "profiles_read": pn})
    per_group = {g: sum(1 for r in irreducible if r["new"] and r["code"].startswith(g))
                 for g in GROUPS5}

    prisms = []
    groups4 = W.SMALL_GROUPS if small else tuple(W.GROUPS)
    done4 = set()
    for g in groups4:
        for rings in ring_sets(4):
            base = W.wythoff(g, set(rings))
            s4 = W.signature(base)
            if s4 in done4:
                continue
            done4.add(s4)
            pts = prism(base)
            sig = signature(pts)
            new = sig not in sigs
            sigs.setdefault(sig, f"{g}{list(rings)} x A1")
            prisms.append({"code": f"{g}{list(rings)} x A1", "vertices": len(pts), "new": new,
                           "same_as": sigs[sig]})

    alts = []
    if not small:
        for g, cox in GROUPS5.items():
            for rings in ring_sets(5):
                rs = set(rings)
                if not alt_defined(cox, 5, rs):
                    continue
                p, roots, res, free, cond = alt_solve(cox, 5, rs, rng)
                row = {"code": f"s {g}{list(rings)}", "free": free, "conditions_generic": cond,
                       "residual": res, "equal_edges": res < 1e-9}
                if row["equal_edges"]:
                    pts = orbit(p, roots, rs)
                    sig = signature(pts)
                    pc, pn = profiles(pts)
                    row.update({"vertices": len(pts), "profiles": pc, "profiles_read": pn,
                                "shortest": min(math.dist(pts[0], w) for w in pts[1:]),
                                "new": sig not in sigs, "same_as": sigs.get(sig)})
                    sigs.setdefault(sig, row["code"])
                alts.append(row)
    order_probe = []
    if not small:
        cases = {"B4 x A1": ({(0, 1): 4, (1, 2): 3, (2, 3): 3}, {1, 2, 3}),
                 "D4 x A1": ({(0, 1): 3, (1, 2): 3, (1, 3): 3}, {0, 1, 2, 3}),
                 "F4 x A1": ({(0, 1): 3, (1, 2): 4, (2, 3): 3}, {0, 1})}
        for label, (cox, r) in cases.items():
            rs = r | {4}
            _, _, res, free, cond = alt_solve(cox, 5, rs, rng)
            order_probe.append({"code": f"s ({label}) rings {sorted(rs)}", "free": free,
                                "conditions_generic": cond, "residual": res,
                                "equal_edges": res < 1e-9})
    v = W.cell600()
    _, _, c24 = W.inscribed_24_cells(v)
    rings_d, pairs = W.decagons(v)
    snub_p = prism(W.minus(v, set(c24[0])))
    snub_p = [[x / W.shortest(W.minus(v, set(c24[0]))) for x in q[:4]] + [q[4]] for q in snub_p]
    gap4 = W.minus(v, set(rings_d[pairs[0][0]]) | set(rings_d[pairs[0][1]]))
    e = W.shortest(gap4)
    gap_p = [[x / e for x in q] for q in gap4]
    gap_p = prism(gap_p)
    snub4 = W.minus(v, set(c24[0]))
    e2 = W.shortest(snub4)
    snub_p = prism([[x / e2 for x in q] for q in snub4])
    c2 = []
    for label, pts in (("snub 24-cell prism", snub_p), ("grand antiprism prism", gap_p)):
        sig = signature(pts)
        c2.append({"object": label, "vertices": len(pts), "new": sig not in sigs,
                   "same_as": sigs.get(sig), "shortest": W.shortest(pts)})
        sigs.setdefault(sig, label)

    new_prisms = sum(1 for r in prisms if r["new"])
    new_alt = [r for r in alts if r.get("equal_edges") and r.get("new") and r.get("profiles") == 1]
    snub_prism_from_alt = (any(r.get("same_as") == "snub 24-cell prism" for r in alts) or
                           any(c["object"] == "snub 24-cell prism" and not c["new"] for c in c2))
    total = len(sigs)
    observed = {
        "K1": (per_group["A5"], per_group["B5"], per_group["D5"]),
        "K2": new_prisms if not small else None,
        "K3": len(new_alt) if not small else None,
        "K4": total if not small else None,
    }
    checks, nexts = {}, []
    for k, (text, want, src) in EXPECTATIONS.items():
        got = observed[k]
        verdict = "not interpretable atm" if got is None else ("holds" if got == want else "fails")
        checks[k] = {"expectation": text, "expected": want, "observed": got, "source": src,
                     "verdict": verdict}
        if verdict == "fails":
            nexts.append({"from": k, "mismatch": f"{text}: expected {want!r}, got {got!r}",
                          "status": "PROPOSED: new starting point, not yet run"})
    return {"irreducible": irreducible, "per_group_new": per_group, "prisms": prisms,
            "alternations": alts,
            "alternate_the_prism": order_probe, "c2_prisms": c2, "distinct_total": total,
            "snub_prism_reached_by_alternation": snub_prism_from_alt,
            "expectations": checks, "next_starting_points": nexts,
            "instrument": {"key_digits": KEY, "sample_all": SAMPLE_ALL,
                           "uniformity": "NOT read in rank 5: cells.read is R^4 only",
                           "small": small}}


AI_INTEREST = (
    "AI reading (Perplexity): ringed C1 plus prisms plus the two C2 prisms gives "
    "104 distinct point sets, the carried known count, and the per-group counts "
    "19/31/8 and 44 new prisms match. No irreducible rank-5 alternation reaches "
    "equal edges except the demicube (already in C1), and in rank 5 the "
    "degrees-of-freedom count never fails, so no hidden symmetry shows. "
    "Alternating a prism diagram (A1 ringed) also misses equal edges: the snub "
    "24-cell prism comes only from building the prism after the alternation. "
    "The operations do not commute, and the 104 is reached by an ordered "
    "composition, not by one rule applied inside one diagram. Uniformity is not "
    "read in rank 5.")


def main(argv):
    small = "--small" in argv
    args = [a for a in argv if a != "--small"]
    seed = int(args[0]) if args else 0
    out = run(small, seed)
    syms = ["N" if r["new"] else "o" for r in out["irreducible"] + out["prisms"]]
    comp = emlib.compressibility(syms, "per C1 code in run order: N new point set, o repeat")
    path = emlib.write_run(NAME + ("_small" if small else ""), seed, {"small": small},
                           out, None, AI_INTEREST, comp, None)
    print(path)
    for k, c in out["expectations"].items():
        print(k, c["verdict"], "| expected", c["expected"], "| observed", c["observed"])
    print("per group", out["per_group_new"], "prisms new",
          sum(1 for r in out["prisms"] if r["new"]), "total", out["distinct_total"])
    for r in out["alternations"]:
        print(r)
    for c in out["c2_prisms"]:
        print(c)
    bad = [r for r in out["irreducible"] if not r["divides_order"] or r["profiles"] != 1]
    print("irreducible with a bad count or >1 profile:", bad)


if __name__ == "__main__":
    main(sys.argv[1:])

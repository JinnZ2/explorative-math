"""bc. arrow_axis -- which added axis gives each 6D 5-cell chain an arrow (an order
that no isometry reverses), and does the mutant still pass the frame checks.

CC0. Co-authored (Claude, claude-opus-5-5, configured, 2026-12-12). Stdlib only.
Status: PROPOSED. Nothing is interpreted. Observer slots null.

Input: runs/spherical_anchor_seed0.json (turns, shares of the four chains, as logged).

Mutations (each a rule "if the problem needs X, add Y"):
  M0 none           the chain as logged (control)
  M1 4th plane      a fourth rotation plane, turn m = 3, share 0.1 (R^8), shares renormalised
  M2 constant       axis x_i = 0.3                       (R^7, closed)
  M3 parity         axis x_i = 0.1 (-1)^i                (R^7, closed; N even)
  M4 linear         axis x_i = 0.05 i,  i = 0..N-1       (R^7, open: one turn)
  M5 quadratic      axis x_i = 0.002 i^2                 (R^7, open)
  M6 log            axis x_i = 0.1 ln(1 + i)             (R^7, open)
  M7 damping        R^6 part scaled by rho^i, rho = 49/50 (R^6, open)
  M8 periodic, no mirror in the wave
                    axis x_i = 0.1 [sin(2 pi i/N) + 0.5 sin(4 pi i/N + 0.7)]  (R^7, closed)

Tests (labelled: a congruence must respect the declared wiring, K6):
  relabellings  closed: i -> i + c and i -> c - i (all c); open: identity, i -> N-1-i
  symmetry      relabelling sigma preserves every pairwise distance (tol 1e-9)
                => an isometry of the span realises it
  ARROW         no order-reversing sigma is a symmetry
  step_isometry closed only: i -> i + 1 is a symmetry (the chain's step; half of D)
  D             every 5 consecutive points a regular 4-simplex AND step_isometry
                (open shapes: windows only, step_isometry VOID)
  det           orientation of the isometry on the span: det(C B^T) / det(B B^T)
  mirror_free   some symmetry has det -1 on the span, or span < declared ambient
Frame checks (WO-SHAPE declarations): size, duplicates, dimension, exact, wiring.

  python3 experiments/arrow_axis.py [seed]

Report: docs/arrow_axis_2026-12-12.md
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import emlib  # noqa: E402

NAME = "arrow_axis"

TOL = 1e-9


def base(n, turns, shares):
    pts = []
    for i in range(n):
        v = []
        for k, s in zip(turns, shares):
            r = math.sqrt(s)
            a = 2 * math.pi * i * k / n
            v += [r * math.cos(a), r * math.sin(a)]
        pts.append(v)
    return pts


def d2(a, b):
    return sum((x - y) ** 2 for x, y in zip(a, b))


def det(m):
    m = [list(r) for r in m]
    n, d = len(m), 1.0
    for c in range(n):
        p = max(range(c, n), key=lambda r: abs(m[r][c]))
        if abs(m[p][c]) < 1e-14:
            return 0.0
        if p != c:
            m[c], m[p] = m[p], m[c]
            d = -d
        d *= m[c][c]
        for r in range(c + 1, n):
            f = m[r][c] / m[c][c]
            m[r] = [x - f * y for x, y in zip(m[r], m[c])]
    return d


def basis_indices(P):
    """Indices j (with 0 as origin) whose differences p_j - p_0 are independent."""
    chosen, rows = [], []
    for j in range(1, len(P)):
        cand = rows + [[x - y for x, y in zip(P[j], P[0])]]
        g = [[sum(a * b for a, b in zip(u, v)) for v in cand] for u in cand]
        if det(g) > 1e-10 * max(1.0, max(abs(g[i][i]) for i in range(len(g)))) ** len(g):
            rows, chosen = cand, chosen + [j]
    return chosen


def orientation(P, sigma, idx):
    B = [[x - y for x, y in zip(P[j], P[0])] for j in idx]
    C = [[x - y for x, y in zip(P[sigma(j)], P[sigma(0)])] for j in idx]
    cb = [[sum(a * b for a, b in zip(c, bb)) for bb in B] for c in C]
    bb = [[sum(a * b for a, b in zip(u, v)) for v in B] for u in B]
    return det(cb) / det(bb)


def analyse(P, closed, ambient, exact_form, size_note):
    n = len(P)
    D = [[d2(P[i], P[j]) for j in range(n)] for i in range(n)]
    sig = []
    if closed:
        for c in range(n):
            sig.append(("shift %d" % c, False, (lambda c: lambda i: (i + c) % n)(c)))
            sig.append(("reflect %d" % c, True, (lambda c: lambda i: (c - i) % n)(c)))
    else:
        sig = [("identity", False, lambda i: i), ("reverse", True, lambda i: n - 1 - i)]
    idx = basis_indices(P)
    span = len(idx)
    syms = []
    for name, rev, s in sig:
        if all(abs(D[i][j] - D[s(i)][s(j)]) < TOL for i in range(n) for j in range(i + 1, n)):
            syms.append({"sigma": name, "order_reversing": rev,
                         "det_on_span": round(orientation(P, s, idx), 9) if span else None})
    rev_syms = [x for x in syms if x["order_reversing"]]
    step_iso = (any(x["sigma"] == "shift 1" for x in syms) if closed else None)
    last = n if closed else n - 4
    e1 = D[0][1]
    windows = True
    for i in range(last):
        for a in range(5):
            for b in range(a + 1, 5):
                if not closed and i + b >= n:
                    continue
                if abs(D[(i + a) % n][(i + b) % n] - e1) > TOL * max(1, e1):
                    windows = False
    md = min(D[i][j] for i in range(n) for j in range(i + 1, n))
    norms = [math.sqrt(sum(x * x for x in p)) for p in P]
    return {
        "closed": closed, "ambient_declared": ambient, "span": span,
        "symmetries_found": syms,
        "ARROW": len(rev_syms) == 0,
        "step_isometry": step_iso,
        "windows_regular": windows,
        "D": (windows and step_iso) if closed else None,
        "mirror_free": any((x["det_on_span"] or 0) < 0 for x in syms) or span < ambient,
        "frame": {
            "size": size_note + " (norm min %.4f max %.4f)" % (min(norms), max(norms)),
            "duplicates": "none" if md > TOL else "PRESENT",
            "dimension": "span %d in declared R^%d" % (span, ambient),
            "exact": exact_form,
            "wiring": "declared (consecutive windows%s)" % ("" if closed else ", open path"),
        },
    }


def mutants(n, turns, shares):
    P = base(n, turns, shares)
    out = [("M0 none", P, True, 6, "exact field of the chain", "radius 1, fixed")]
    if True:
        sh = [s * 0.9 for s in shares] + [0.1]
        out.append(("M1 4th plane m=3", base(n, list(turns) + [3], sh), True, 8,
                    "exact (cyclotomic)", "radius 1, fixed"))
    out.append(("M2 constant", [p + [0.3] for p in P], True, 7, "exact", "R^6 part radius 1"))
    if n % 2 == 0:
        out.append(("M3 parity", [p + [0.1 * (-1) ** i] for i, p in enumerate(P)], True, 7,
                    "exact", "R^6 part radius 1"))
    out.append(("M4 linear", [p + [0.05 * i] for i, p in enumerate(P)], False, 7,
                "exact (rational step)", "R^6 part radius 1"))
    out.append(("M5 quadratic", [p + [0.002 * i * i] for i, p in enumerate(P)], False, 7,
                "exact (rational)", "R^6 part radius 1"))
    out.append(("M6 log", [p + [0.1 * math.log(1 + i)] for i, p in enumerate(P)], False, 7,
                "NO exact form here; tolerance 1e-9 declared", "R^6 part radius 1"))
    rho = 49 / 50
    out.append(("M7 damping", [[x * rho ** i for x in p] for i, p in enumerate(P)], False, 6,
                "exact (rho = 49/50)", "size counts: radius rho^i by design"))
    out.append(("M8 periodic asym", [p + [0.1 * (math.sin(2 * math.pi * i / n)
                                               + 0.5 * math.sin(4 * math.pi * i / n + 0.7))]
                                     for i, p in enumerate(P)], True, 7,
                "NO exact form here (phase 0.7); tolerance 1e-9 declared", "R^6 part radius 1"))
    return out


def run(seed=0):
    src = emlib.load_run(emlib.RUNS / "spherical_anchor_seed0.json")
    res = []
    for c in src["outputs"]["survivors"]:
        n, t, s = c["n_to_close"], c["turns"], c["radius_squared_shares"]
        for name, P, closed, amb, ex, sz in mutants(n, t, s):
            r = analyse(P, closed, amb, ex, sz)
            r.update({"chain": c["chain"], "mutation": name})
            res.append(r)
    arrow_rows = [r for r in res if r["ARROW"]]
    return {"bound": {"seed": seed, "tol": TOL, "points_per_shape": "N of the chain (18, 24, 28)",
                      "relabellings": "closed: 2N (shifts, reflections); open: identity, reverse",
                      "mirror_scope": "wiring-preserving relabellings only; unlabelled symmetries not searched"},
            "results": res,
            "summary": {"runs": len(res), "arrow_runs": len(arrow_rows),
                        "arrow_runs_with_D_true": sum(1 for r in arrow_rows if r["D"] is True),
                        "arrow_mutations": sorted(set(r["mutation"] for r in arrow_rows)),
                        "no_arrow_mutations": sorted(set(r["mutation"] for r in res if not r["ARROW"]))}}


def main(argv):
    seed = int(argv[0]) if argv else 0
    out = run(seed)
    comp = emlib.compressibility(["A" if r["ARROW"] else "a" for r in out["results"]],
                                 "per (chain, mutation) in run order: A arrow, a no arrow")
    p = emlib.write_run(NAME, seed, {"sources": ["runs/spherical_anchor_seed0.json"],
                                     "status_before_run": "PROPOSED"},
                        out, None, None, comp, None)
    print(p)
    for r in out["results"]:
        print("%-28s %-18s span %d/%d  ARROW %-5s step_iso %-5s windows %-5s D %-5s mirror_free %-5s syms %d"
              % (r["chain"][10:], r["mutation"], r["span"], r["ambient_declared"], r["ARROW"],
                 r["step_isometry"], r["windows_regular"], r["D"], r["mirror_free"],
                 len(r["symmetries_found"])))
    print("summary", out["summary"])


if __name__ == "__main__":
    main(sys.argv[1:])

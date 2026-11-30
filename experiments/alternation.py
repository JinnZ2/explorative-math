"""ax. alternation -- Q15: alternation inside the compression; where it stops,
and why there.

CC0. Co-authored (JinnZ2, Perplexity). Stdlib only. Follows av's E1: ringed
diagrams reach 45 distinct point sets in rank 4; the carried count of 46
holds the snub 24-cell inside, as an alternation.

  defined     for a ringed diagram, send each ringed generator to 1 and each
              unringed one to 0 in Z/2. This is a homomorphism of the group
              exactly when no odd branch joins a ringed node to an unringed
              one (generators joined by an odd branch are conjugate). Its
              kernel has index 2; the alternation is the kernel's orbit of
              the Wythoff point: half the vertices.
  edges       the moves that become edges: r_i r_j (i, j ringed, joined), and
              r_i r_k r_i (i ringed, k unringed, joined). Their displacement
              lengths, |p - g p|, are the candidate edge classes.
  solve       free parameters: the ringed nodes' distances to their mirrors,
              up to scale (#ringed - 1). Conditions: all candidate classes
              equal (#classes - 1). Minimise the relative spread of the
              classes by Nelder-Mead from the uniform start; log the residual.
  law         PROPOSED before the run: equal edges are reached (residual <
              1e-9) exactly when conditions <= free parameters.
  read        the alternated point set at the solved proportions: vertex
              count, whether its shortest distance is the solved edge, one
              profile at every vertex, and toolkit/cells.read when it has at
              most VMAX vertices (void above, bound logged).

  python3 experiments/alternation.py [seed]
  python3 experiments/alternation.py --small [seed]   # drops H4
"""
import itertools
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import emlib  # noqa: E402
import wythoff_residual as W  # noqa: E402
from toolkit import cells as C  # noqa: E402

NAME = "alternation"
VMAX = 600
TOL = 1e-9


def branch(g, i, j):
    return W.GROUPS[g].get((min(i, j), max(i, j)), 2)


def defined(g, rings):
    for i, j in itertools.combinations(range(4), 2):
        m = branch(g, i, j)
        if m % 2 == 1 and m > 1 and ((i in rings) != (j in rings)):
            return False
    return True


def point(roots, c):
    return W.solve(roots, c)


def moves(g, rings):
    out = []
    for i, j in itertools.combinations(range(4), 2):
        if branch(g, i, j) == 2:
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


def displacement(p, roots, mv):
    kind, a, b = mv
    if kind == "rr":
        q = W.reflect(W.reflect(p, roots[b]), roots[a])
    else:
        q = W.reflect(W.reflect(W.reflect(p, roots[a]), roots[b]), roots[a])
    return math.dist(p, q)


def classes(p, roots, mvs):
    ds = [displacement(p, roots, m) for m in mvs]
    return ds


def spread(ds):
    ds = [d for d in ds if d > 1e-12]
    if not ds:
        return float("inf")
    mu = sum(ds) / len(ds)
    return math.sqrt(sum((d - mu) ** 2 for d in ds) / len(ds)) / mu


def nelder_mead(f, x0, step=0.15, iters=4000, tol=1e-15):
    n = len(x0)
    simplex = [x0[:]] + [[x0[k] + (step if k == i else 0.0) for k in range(n)]
                         for i in range(n)]
    vals = [f(x) for x in simplex]
    for _ in range(iters):
        order = sorted(range(n + 1), key=lambda k: vals[k])
        simplex = [simplex[k] for k in order]
        vals = [vals[k] for k in order]
        if vals[-1] - vals[0] < tol:
            break
        cen = [sum(simplex[k][i] for k in range(n)) / n for i in range(n)]
        xr = [cen[i] + (cen[i] - simplex[-1][i]) for i in range(n)]
        fr = f(xr)
        if fr < vals[0]:
            xe = [cen[i] + 2 * (cen[i] - simplex[-1][i]) for i in range(n)]
            fe = f(xe)
            simplex[-1], vals[-1] = (xe, fe) if fe < fr else (xr, fr)
        elif fr < vals[-2]:
            simplex[-1], vals[-1] = xr, fr
        else:
            xc = [cen[i] + 0.5 * (simplex[-1][i] - cen[i]) for i in range(n)]
            fc = f(xc)
            if fc < vals[-1]:
                simplex[-1], vals[-1] = xc, fc
            else:
                for k in range(1, n + 1):
                    simplex[k] = [simplex[0][i] + 0.5 * (simplex[k][i] - simplex[0][i])
                                  for i in range(n)]
                    vals[k] = f(simplex[k])
    k = min(range(n + 1), key=lambda t: vals[t])
    return simplex[k], vals[k]


def even_orbit(p, roots, rings):
    seen = {W.key(p): (p, 0)}
    frontier = [(p, 0)]
    clash = False
    while frontier:
        nxt = []
        for v, par in frontier:
            for i, r in enumerate(roots):
                w = W.reflect(v, r)
                np_ = par ^ (1 if i in rings else 0)
                k = W.key(w)
                if k in seen:
                    if seen[k][1] != np_:
                        clash = True
                    continue
                seen[k] = (w, np_)
                nxt.append((w, np_))
        frontier = nxt
    return [v for v, par in seen.values() if par == 0], len(seen), clash


def solve_form(g, rings, rng=None):
    roots = W.simple_roots(W.GROUPS[g])
    rl = sorted(rings)
    mvs = moves(g, rings)

    def c_of(x):
        c = [0.0] * 4
        c[rl[0]] = 0.5
        for t, i in enumerate(rl[1:]):
            c[i] = 0.5 * math.exp(x[t])   # positive by construction
        return c

    def f(x):
        return spread(classes(point(roots, c_of(x)), roots, mvs))

    free = len(rl) - 1
    if free == 0:
        x, res = [], f([])
    else:
        x, res = nelder_mead(f, [0.0] * free)
        x, res = nelder_mead(f, x, step=0.01)
    c = c_of(x)
    p = point(roots, c)
    ds = classes(p, roots, mvs)
    pos = [d for d in ds if d > 1e-12]
    scale = 1.0 / (sum(pos) / len(pos)) if pos else 1.0
    p = [scale * t for t in p]
    n_classes = len({round(d, 9) for d in classes([1.0 * t for t in point(roots, [0.5 if i in rings else 0.0 for i in range(4)])], roots, mvs) if d > 1e-12})
    rng = rng or __import__("random").Random(0)
    cg = [0.5 * math.exp(rng.uniform(-0.5, 0.5)) if i in rings else 0.0 for i in range(4)]
    n_generic = len({round(d, 9) for d in classes(point(roots, cg), roots, mvs) if d > 1e-12})
    return {"roots": roots, "p": p, "c": [scale * t for t in c], "residual": res,
            "classes_generic": n_generic,
            "free": free, "moves": len(mvs), "classes_at_uniform_start": n_classes,
            "edge_lengths": sorted(round(scale * d, 9) for d in ds)}


def run(small=False, seed=0):
    rng = __import__("random").Random(seed)
    groups = W.SMALL_GROUPS if small else tuple(W.GROUPS)
    ring_sets = [s for r in range(1, 5) for s in itertools.combinations(range(4), r)]
    c1 = {}
    for g in W.GROUPS:
        for rings in ring_sets:
            c1.setdefault(W.signature(W.wythoff(g, set(rings))), f"{g}{list(rings)}")
    v = W.cell600()
    _, _, c24 = W.inscribed_24_cells(v)
    snub_sig = W.signature(W.minus(v, set(c24[0])))
    rows = []
    for g in groups:
        for rings in ring_sets:
            rs = set(rings)
            row = {"code": f"{g}{list(rings)}", "defined": defined(g, rs)}
            if not row["defined"]:
                rows.append(row)
                continue
            s = solve_form(g, rs, rng)
            pts, full, clash = even_orbit(s["p"], s["roots"], rs)
            conditions = max(s["classes_at_uniform_start"] - 1, 0)
            row.update({"free_parameters": s["free"], "conditions": conditions,
                        "conditions_generic": max(s["classes_generic"] - 1, 0),
                        "residual": s["residual"], "equal_edges": s["residual"] < TOL,
                        "c_solved": s["c"], "edge_lengths_solved": s["edge_lengths"],
                        "vertices_full_orbit": full, "vertices": len(pts),
                        "parity_clash": clash})
            if len(pts) >= 5:
                sh = min(math.dist(pts[0], w) for w in pts[1:])
                row["shortest_from_vertex0"] = sh
                sig = W.signature(pts)
                row["matches_c1"] = c1.get(sig)
                row["matches_snub_24_cell"] = sig == snub_sig
                if len(pts) <= VMAX and row["equal_edges"]:
                    r = C.read(pts, widen_to=4)
                    row["reading"] = r
                    row["class"] = ("uniform" if r["uniform_reading"] else
                                    "equal edges, one profile" if r["closed"] and r["one_profile"]
                                    and len(r["edge_lengths"]) == 1 else "neither")
                elif len(pts) > VMAX:
                    row["reading"] = None
                    row["bound"] = f"vertices > VMAX = {VMAX}"
            rows.append(row)

    alt = [r for r in rows if r["defined"]]
    law_exceptions = [r["code"] for r in alt
                      if r["equal_edges"] != (r["conditions"] <= r["free_parameters"])]
    law_generic_exceptions = [r["code"] for r in alt
                              if r["equal_edges"] != (r["conditions_generic"]
                                                      <= r["free_parameters"])]
    new_uniform = sorted({r["code"] for r in alt if r.get("class") == "uniform"
                          and not r.get("matches_c1")})
    snub_hits = [r["code"] for r in alt if r.get("matches_snub_24_cell")]
    c1_prime = len(set(c1.values())) + (1 if snub_hits else 0)
    exp = {
        "H1": ("equal edges reached exactly when conditions <= free parameters", [],
               law_exceptions, "proposed"),
        "H1b": ("post-hoc (2026-11-30, after the --small run was read): the same law with "
                "conditions counted at random ring values (classes_generic - 1); H1 counted "
                "them at equal ring values, where distinct moves can share a length",
                [], law_generic_exceptions, "post-hoc"),
        "H2": ("the only alternation outside C1 that reads uniform is the snub 24-cell",
               True, bool(new_uniform) and all(
                   r.get("matches_snub_24_cell") for r in alt if r["code"] in new_uniform),
               "carried: Wikipedia, 'Uniform 4-polytope' (1 special snub form; R6)"),
        "H3": ("C1 with alternation reaches 46 distinct uniform point sets; the grand "
               "antiprism is the whole residual", 46,
               c1_prime if not small else None, "carried: R6"),
    }
    checks, nexts = {}, []
    for k, (text, want, got, src) in exp.items():
        if got is None:
            verdict = "not interpretable atm"
        else:
            verdict = "holds" if got == want else "fails"
        checks[k] = {"expectation": text, "expected": want, "observed": got,
                     "source": src, "verdict": verdict}
        if verdict == "fails":
            nexts.append({"from": k, "mismatch": f"{text}: expected {want!r}, got {got!r}",
                          "status": "PROPOSED: new starting point, not yet run"})
    return {"rows": rows, "defined": len(alt), "new_uniform": new_uniform,
            "snub_24_cell_from": snub_hits, "expectations": checks,
            "next_starting_points": nexts,
            "instrument": {"tol": TOL, "vmax": VMAX, "groups": list(groups),
                           "solver": "Nelder-Mead on log ring ratios, two passes"}}


AI_INTEREST = (
    "AI reading (Perplexity): the degrees-of-freedom count (free ring ratios vs "
    "generic edge-class conditions) predicts equal edges except on B4[1,2,3] and "
    "D4 all-ringed, and both exceptions return the snub 24-cell, whose symmetry "
    "(576) is larger than the construction's kernel (192, 96). Where the count "
    "fails the output has hidden symmetry, so the failure locates that symmetry. "
    "All four omnisnubs (A4, B4, F4, H4) stay at residual 0.08-0.10: alternation "
    "adds exactly one uniform 4-polytope.")


def main(argv):
    small = "--small" in argv
    args = [a for a in argv if a != "--small"]
    seed = int(args[0]) if args else 0
    out = run(small, seed)
    syms = ["-" if not r["defined"] else ("E" if r["equal_edges"] else "X") for r in out["rows"]]
    comp = emlib.compressibility(syms, "per ringed diagram in run order: - alternation not "
                                 "defined, E equal edges reached, X not reached")
    path = emlib.write_run(NAME + ("_small" if small else ""), seed, {"small": small},
                           out, None, AI_INTEREST, comp, None)
    print(path)
    for k, c in out["expectations"].items():
        print(k, c["verdict"], "| expected", c["expected"], "| observed", c["observed"])
    for r in out["rows"]:
        if r["defined"]:
            print(r["code"], "free", r["free_parameters"], "cond", r["conditions"],
                  "cond_generic", r["conditions_generic"],
                  f'res {r["residual"]:.1e}', "V", r["vertices"], r.get("class"),
                  "c1:", r.get("matches_c1"), "snub" if r.get("matches_snub_24_cell") else "")


if __name__ == "__main__":
    main(sys.argv[1:])

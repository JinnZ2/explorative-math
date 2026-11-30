"""ba. loop_length -- is the compress -> leftover -> next compression loop
bounded by rank?

CC0. Co-authored (JinnZ2, Perplexity). Stdlib only. Follows av, ax, aw, az.
Pre-registered before this file was written:
docs/prereg/prereg_loop_length_2026-11-30.json (commit 326a77f). The
definitions, targets and predicted residuals below are copied from it; none
was changed after the run.

Pointer, not a claim: Hilbert's syzygy theorem bounds the length of a
minimal free resolution over n variables by n. Only the counted version is
tested here.

  menu, cut A  R1 Wythoff on an irreducible diagram of rank n; R2 Cartesian
               product of reached objects; R3 alternation (ax rule) of a
               ringed-diagram object (a reducible diagram needs R2 too);
               R4 600-cell vertex removal (av families), rank 4 only.
  menu, cut B  B1 Wythoff on any diagram (products of Wythoff objects only);
               B3 alternation of any B1 diagram; B4 = R4. No product of an
               alternated or removed object.
  step         one rule kind. A set of kinds reaches its closure under
               composition in any order.
  step count   the fewest kinds (R1 / B1 always in) leaving residual 0 on the
               bounded target; 'does not close' if no subset does.
  reached      distinct point set (vertex count + profile from vertex 0) that
               reads uniform at this run's bound: full rank, unit shortest
               edge, one profile at every vertex read (all up to SAMPLE_ALL
               points, 24 sampled above), alternation residual < TOL; R4
               outputs also read by toolkit.cells (aw). Prismatic members count
               only when every polygon factor has at most PMAX sides.

  python3 experiments/loop_length.py [seed]
  python3 experiments/loop_length.py --small [seed]   # ranks 2-4; own run file
"""
import itertools
import math
import random
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import emlib  # noqa: E402
import wythoff_residual as W  # noqa: E402
import wythoff_rank5 as R  # noqa: E402
from toolkit import cells as C  # noqa: E402

NAME = "loop_length"
PREREG = "docs/prereg/prereg_loop_length_2026-11-30.json"
PMAX = 12
TOL = 1e-9
SAMPLE_ALL = 400
SAMPLE = 24
KINDS_A = ("R1", "R2", "R3", "R4")
KINDS_B = ("B1", "B3", "B4")

IRRED = {
    1: {"A1": {}},
    2: {f"I2({p})": {(0, 1): p} for p in range(3, PMAX + 1)},
    3: {"A3": {(0, 1): 3, (1, 2): 3}, "B3": {(0, 1): 4, (1, 2): 3},
        "H3": {(0, 1): 5, (1, 2): 3}},
    4: dict(W.GROUPS),
    5: dict(R.GROUPS5),
}

TARGET = {2: 10, 3: 36, 4: 127, 5: 418}

# Copied from the pre-registration; keys are the kinds in the subset.
PREDICTED_A = {
    2: {("R1",): 0},
    3: {("R1",): 20, ("R1", "R2"): 11, ("R1", "R3"): 18, ("R1", "R2", "R3"): 0},
    4: {("R1",): 82, ("R1", "R2"): 13, ("R1", "R3"): 81, ("R1", "R4"): 80,
        ("R1", "R2", "R3"): 1, ("R1", "R2", "R4"): 11, ("R1", "R3", "R4"): 80,
        ("R1", "R2", "R3", "R4"): 0},
    5: {("R1",): 360, ("R1", "R2"): 112, ("R1", "R3"): 360, ("R1", "R4"): 360,
        ("R1", "R2", "R3"): 1, ("R1", "R2", "R4"): 110, ("R1", "R3", "R4"): 360,
        ("R1", "R2", "R3", "R4"): 0},
}
PREDICTED_STEPS_A = {2: 1, 3: 3, 4: 4, 5: 4}
PREDICTED_B = {3: {("B1",): 11, ("B1", "B3"): 0}}
PREDICTED_STEPS_B = {3: 2, 4: "does not close", 5: "does not close"}


# ---------- point-set readings ----------

def affine_rank(pts, tol=1e-7):
    c = [sum(x) / len(pts) for x in zip(*pts)]
    basis = []
    for v in pts:
        w = [a - b for a, b in zip(v, c)]
        for b in basis:
            d = sum(x * y for x, y in zip(w, b))
            w = [x - d * y for x, y in zip(w, b)]
        n = math.sqrt(sum(x * x for x in w))
        if n > tol:
            basis.append([x / n for x in w])
            if len(basis) == len(c):
                break
    return len(basis)


def profile_reading(pts):
    """(distinct profiles, how many read, shortest from vertex 0)."""
    n = len(pts)
    idx = range(n) if n <= SAMPLE_ALL else random.Random(0).sample(range(n), SAMPLE)
    profs = {W.profile(pts, i) for i in idx}
    short = min(math.dist(pts[0], w) for w in pts[1:])
    return len(profs), len(list(idx)), short


def signature(pts):
    return (len(pts), W.profile(pts, 0))


def rescale(pts):
    s = min(math.dist(pts[0], w) for w in pts[1:])
    return [[x / s for x in v] for v in pts]


# ---------- diagrams ----------

def components(n):
    """Every multiset of irreducible components with ranks summing to n, as a
    tuple of (name, cox, rank); one component means irreducible."""
    out = []

    def parts(rem, maxr):
        if rem == 0:
            yield []
            return
        for r in range(min(rem, maxr), 0, -1):
            for rest in parts(rem - r, r):
                yield [r] + rest

    for ps in parts(n, n):
        pools = []
        for r in sorted(set(ps)):
            k = ps.count(r)
            names = sorted(IRRED[r])
            pools.append(list(itertools.combinations_with_replacement(names, k)))
        for pick in itertools.product(*pools):
            comp = []
            for group in pick:
                for name in group:
                    r = next(rr for rr in IRRED if name in IRRED[rr])
                    comp.append((name, IRRED[r][name], r))
            out.append(tuple(comp))
    return out


def block(comp):
    cox, offs, o = {}, [], 0
    for _, c, r in comp:
        offs.append(o)
        for (i, j), m in c.items():
            cox[(i + o, j + o)] = m
        o += r
    return cox, offs


def ring_sets(comp):
    per = []
    o = 0
    for _, _, r in comp:
        per.append([tuple(o + i for i in s) for k in range(1, r + 1)
                    for s in itertools.combinations(range(r), k)])
        o += r
    for pick in itertools.product(*per):
        yield tuple(sorted(i for s in pick for i in s))


def label(comp, rings):
    parts, o = [], 0
    for name, _, r in comp:
        parts.append(f"{name}{[i - o for i in rings if o <= i < o + r]}")
        o += r
    return " x ".join(parts)


def factors(comp, rings, alternated):
    """Polygon factor sizes: I2(p) one ring -> p, both -> 2p; alternated both -> p,
    alternated one ring (p even) -> p/2."""
    out, o = [], 0
    for name, cox, r in comp:
        if name.startswith("I2"):
            p = cox[(0, 1)]
            k = sum(1 for i in rings if o <= i < o + r)
            out.append((p if k == 2 else p // 2) if alternated else (p if k == 1 else 2 * p))
        o += r
    return out


# ---------- the store ----------

def minimal(sets):
    sets = {frozenset(s) for s in sets}
    return [s for s in sets if not any(t < s for t in sets)]


class Store:
    def __init__(self, n):
        self.n = n
        self.objs = {}

    def add(self, pts, uniform, inbound, kA, kB, how, lab, extra=None):
        sig = signature(pts)
        o = self.objs.get(sig)
        if o is None:
            o = self.objs[sig] = {"pts": pts, "vertices": len(pts), "uniform": uniform,
                                  "constructions": []}
        else:
            o["uniform"] = o["uniform"] and uniform
        o["constructions"].append({"label": lab, "how": how, "inbound": inbound,
                                   "A": sorted(kA) if kA is not None else None,
                                   "B": sorted(kB) if kB is not None else None,
                                   **(extra or {})})
        return sig

    def kinds(self, sig, cut, inbound_only=True):
        cs = self.objs[sig]["constructions"]
        return minimal([frozenset(c[cut]) for c in cs
                        if c[cut] is not None and (c["inbound"] or not inbound_only)])

    def reached(self, subset, cut):
        s = frozenset(subset)
        return [sig for sig, o in self.objs.items()
                if o["uniform"] and any(k <= s for k in self.kinds(sig, cut))]


# ---------- rules ----------

def wythoff_irreducible(store, rng):
    n = store.n
    for name, cox in IRRED[n].items():
        comp = ((name, cox, n),)
        roots = R.roots_n(cox, n) if n > 1 else [[1.0]]
        for rings in ring_sets(comp):
            p = R.solve(roots, [0.5 if i in rings else 0.0 for i in range(n)]) if n > 1 else [0.5]
            pts = R.orbit(p, roots)
            fs = factors(comp, rings, False)
            pc, pn, short = profile_reading(pts)
            uni = affine_rank(pts) == n and pc == 1 and abs(short - 1) < 1e-6
            store.add(pts, uni, all(f <= PMAX for f in fs), {"R1"}, {"B1"}, "R1",
                      label(comp, rings), {"profiles": [pc, pn]})


def alternations(store, rng, log):
    n = store.n
    for comp in components(n):
        if n == 1:
            continue
        cox, _ = block(comp)
        reducible = len(comp) > 1
        for rings in ring_sets(comp):
            if not R.alt_defined(cox, n, set(rings)):
                continue
            t0 = time.time()
            p, roots, res, free, cond = R.alt_solve(cox, n, set(rings), rng)
            row = {"label": "s " + label(comp, rings), "free": free,
                   "conditions_generic": cond, "residual": res,
                   "equal_edges": res < TOL, "seconds": round(time.time() - t0, 3)}
            if res < TOL:
                pts = R.orbit(p, roots, parity_rings=set(rings))
                if len(pts) < 2:
                    row["read"] = "fewer than 2 points"
                    log.append(row)
                    continue
                full = affine_rank(pts) == n
                pc, pn, short = profile_reading(pts)
                uni = full and pc == 1 and abs(short - 1) < 1e-6
                row.update({"vertices": len(pts), "full_rank": full, "profiles": [pc, pn],
                            "shortest": short, "reads_uniform": uni})
                if full:
                    fs = factors(comp, rings, True)
                    kA = {"R1", "R2", "R3"} if reducible else {"R1", "R3"}
                    store.add(pts, uni, all(f <= PMAX for f in fs), kA, {"B1", "B3"},
                              "R3", row["label"], {"profiles": [pc, pn]})
            log.append(row)


def removals(store, log):
    if store.n != 4:
        return
    v600 = W.cell600()
    _, _, c24 = W.inscribed_24_cells(v600)
    rings, dpairs = W.decagons(v600)
    disjoint = [(a, b) for a, b in itertools.combinations(range(len(c24)), 2)
                if not (c24[a] & c24[b])]
    fams = [("600-cell minus one 24-cell", set(c24[0])),
            ("600-cell minus an orthogonal decagon pair",
             set(rings[dpairs[0][0]]) | set(rings[dpairs[0][1]])),
            ("600-cell minus two disjoint 24-cells",
             set(c24[disjoint[0][0]]) | set(c24[disjoint[0][1]]))]
    for lab, rem in fams:
        pts = rescale(W.minus(v600, rem))
        t0 = time.time()
        rd = C.read(pts)
        pc, pn, short = profile_reading(pts)
        uni = bool(rd["uniform_reading"]) and pc == 1
        log.append({"label": lab, "vertices": len(pts), "cells": rd["cells"],
                    "closed": rd["closed"], "uniform_reading": rd["uniform_reading"],
                    "profiles": [pc, pn], "seconds": round(time.time() - t0, 2)})
        store.add(pts, uni, True, {"R1", "R4"}, {"B1", "B4"}, "R4", lab,
                  {"profiles": [pc, pn]})


def products(stores, n):
    """Every unordered pair of distinct uniform in-bound objects of ranks a <= b,
    a + b = n, from the lower-rank stores."""
    st = stores[n]
    for a in range(1, n // 2 + 1):
        b = n - a
        left = [s for s, o in stores[a].objs.items() if o["uniform"]]
        right = [s for s, o in stores[b].objs.items() if o["uniform"]]
        for i, x in enumerate(left):
            for j, y in enumerate(right):
                if a == b and j < i:
                    continue
                X, Y = stores[a].objs[x], stores[b].objs[y]
                kxA, kyA = stores[a].kinds(x, "A"), stores[b].kinds(y, "A")
                if not kxA or not kyA:
                    continue   # out of bound only: not used as a factor
                pts = [list(u) + list(v) for u in X["pts"] for v in Y["pts"]]
                pc, pn, short = profile_reading(pts)
                uni = affine_rank(pts) == n and pc == 1 and abs(short - 1) < 1e-6
                kAs = minimal([p | q | {"R2"} for p in kxA for q in kyA])
                pureB = (frozenset({"B1"}) in stores[a].kinds(x, "B")
                         and frozenset({"B1"}) in stores[b].kinds(y, "B"))
                lab = (f'[{X["constructions"][0]["label"]}] x '
                       f'[{Y["constructions"][0]["label"]}]')
                for kA in kAs:
                    st.add(pts, uni, True, kA, {"B1"} if pureB else None, "R2", lab,
                           {"profiles": [pc, pn]})


def subsets(menu):
    head, rest = menu[0], menu[1:]
    return [(head,) + c for k in range(len(rest) + 1) for c in itertools.combinations(rest, k)]


def reading(store, n):
    out = {"A": {}, "B": {}}
    for cut, menu in (("A", KINDS_A), ("B", KINDS_B)):
        for s in subsets(menu):
            got = len(store.reached(s, cut))
            out[cut]["".join(s)] = {"reached": got, "residual": TARGET[n] - got}
    steps = {}
    for cut in ("A", "B"):
        closing = [k for k, v in out[cut].items() if v["residual"] == 0]
        sizes = [len(k) // 2 for k in closing]
        steps[cut] = min(sizes) if sizes else "does not close"
        out[cut + "_closing_subsets"] = closing
    out["step_count"] = steps
    over = {cut: [k for k, v in out[cut].items() if v["residual"] < 0] for cut in ("A", "B")}
    out["negative_residual"] = over
    return out


def build(ranks, rng):
    stores, logs, timing = {}, {}, {}
    for n in ranks:
        t0 = time.time()
        st = stores[n] = Store(n)
        logs[n] = {"alternations": [], "removals": []}
        wythoff_irreducible(st, rng)
        if n >= 2:
            products(stores, n)
        alternations(st, rng, logs[n]["alternations"])
        removals(st, logs[n]["removals"])
        timing[n] = round(time.time() - t0, 1)
    return stores, logs, timing


def run(small=False, seed=0):
    rng = random.Random(seed)
    ranks = (1, 2, 3, 4) if small else (1, 2, 3, 4, 5)
    stores, logs, timing = build(ranks, rng)
    per_rank, checks, nexts = {}, {}, []
    for n in ranks:
        if n == 1:
            continue
        st = stores[n]
        rd = reading(st, n)
        objs = []
        for sig, o in sorted(st.objs.items(), key=lambda kv: (kv[1]["vertices"], str(kv[0]))):
            objs.append({"vertices": o["vertices"], "uniform_reading": o["uniform"],
                         "kinds_A": [sorted(k) for k in st.kinds(sig, "A")],
                         "kinds_B": [sorted(k) for k in st.kinds(sig, "B")],
                         "out_of_bound_only": not st.kinds(sig, "A") and not st.kinds(sig, "B"),
                         "constructions": o["constructions"]})
        per_rank[str(n)] = {"target": TARGET[n], "reading": rd, "objects": objs,
                            "alternations": logs[n]["alternations"],
                            "removals": logs[n]["removals"], "seconds": timing[n]}

        def check(key, text, want, got, src):
            verdict = "holds" if got == want else "fails"
            checks[key] = {"expectation": text, "expected": want, "observed": got,
                           "source": src, "verdict": verdict}
            if verdict == "fails":
                nexts.append({"from": key, "mismatch": f"{text}: expected {want!r}, got {got!r}",
                              "status": "PROPOSED: new starting point, not yet run"})

        for s, want in PREDICTED_A.get(n, {}).items():
            check(f"r{n}_A_{''.join(s)}", f"rank {n}, cut A, kinds {'+'.join(s)}: residual",
                  want, rd["A"]["".join(s)]["residual"], PREREG)
        check(f"r{n}_A_steps", f"rank {n}, cut A: step count", PREDICTED_STEPS_A[n],
              rd["step_count"]["A"], PREREG)
        for s, want in PREDICTED_B.get(n, {}).items():
            check(f"r{n}_B_{''.join(s)}", f"rank {n}, cut B, kinds {'+'.join(s)}: residual",
                  want, rd["B"]["".join(s)]["residual"], PREREG)
        if n in PREDICTED_STEPS_B:
            check(f"r{n}_B_steps", f"rank {n}, cut B: step count", PREDICTED_STEPS_B[n],
                  rd["step_count"]["B"], PREREG)

    steps_a = {n: per_rank[str(n)]["reading"]["step_count"]["A"] for n in ranks if n > 1}
    p1 = all(isinstance(v, int) and v <= n for n, v in steps_a.items())
    checks["P1"] = {"expectation": "cut A: step count <= rank in every computed rank",
                    "expected": True, "observed": p1, "source": PREREG,
                    "verdict": "holds" if p1 else "fails",
                    "scope": "the menu has 4 kinds, so ranks >= 4 cannot fail P1"}
    if not p1:
        nexts.append({"from": "P1", "mismatch": f"step counts {steps_a}",
                      "status": "PROPOSED: new starting point, not yet run"})
    nexts.append({"from": "L5", "mismatch": "non-convex rank 3 (great dirhombicosidodecahedron) "
                  "carried only, predicted step count 4 > 3 under cut A extended to Schwarz "
                  "triangles", "status": "PROPOSED: not run"})
    return {"per_rank": per_rank, "step_counts_A": steps_a,
            "step_counts_B": {n: per_rank[str(n)]["reading"]["step_count"]["B"]
                              for n in ranks if n > 1},
            "expectations": checks, "next_starting_points": nexts,
            "instrument": {"key_digits": R.KEY, "profile_digits": W.PROFILE_DIGITS,
                           "pmax": PMAX, "tol": TOL, "sample_all": SAMPLE_ALL,
                           "sample": SAMPLE, "ranks": list(ranks), "small": small,
                           "uniformity": "necessary tests only; cells read for R4 outputs "
                                         "(R^4); faces not read in R^3 or R^5",
                           "same_set_test": "vertex count + profile from vertex 0 "
                                            "(necessary, not sufficient)"},
            "prereg": PREREG}


def main(argv):
    small = "--small" in argv
    args = [a for a in argv if a != "--small"]
    seed = int(args[0]) if args else 0
    out = run(small, seed)
    for k, v in out["expectations"].items():
        print(k, v["verdict"], "expected", v["expected"], "observed", v["observed"])
    print("step counts A", out["step_counts_A"], "B", out["step_counts_B"])
    name = NAME + ("_small" if small else "")
    path = emlib.write_run(
        name, seed, {"small": small, "prereg": PREREG}, out, angles=[],
        ai_interest=None,
        compressibility=None, nature_match=None)
    print("wrote", path)


if __name__ == "__main__":
    main(sys.argv[1:])

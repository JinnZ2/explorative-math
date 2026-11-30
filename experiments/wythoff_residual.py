"""av. wythoff_residual -- where the ringed-diagram compression stops in R^4,
and what one next compression costs.

CC0. Co-authored (JinnZ2, Perplexity). Stdlib only.

Question, from the human (2026-11-30), restated here, not quoted: a
compression (a short rule) summarises everything computed up to it. Keep
computing from it; the place where results stop being short under it is
where it leaves off. Whatever then makes those results short again is the
next compression. Any mismatch on the way is a new starting point, not a
failure to hide.

  C1         a Coxeter diagram of an irreducible rank-4 group (A4, B4, D4,
             F4, H4) with a non-empty set of ringed nodes. Wythoff's
             construction turns it into a point set: the orbit, under the
             group, of the point at distance 1/2 from every ringed mirror
             and on every unringed one (unit edges).
  residual   uniform 4-polytopes that no C1 code reaches. Carried
             (Wikipedia, "Uniform 4-polytope"; not re-derived here): the
             grand antiprism and the snub 24-cell, both 600-cell vertex
             subsets.
  C2         C1, plus one rule: the 600-cell with k disjoint members of a
             named family of its vertex subsets deleted. Families: the
             inscribed 24-cells (cosets of conjugates of the binary
             tetrahedral group inside the binary icosahedral group) and
             pairs of completely orthogonal great decagons.
  reading    description length of every object under a literal code, C1
             and C2 (code declared below, DERIVED from counts computed
             here), and a list of pre-registered EXPECTATIONS with
             holds / fails / not interpretable atm. Every 'fails' is copied
             into outputs.next_starting_points.

Instrument bounds, logged in the run:
  * points are deduplicated by rounding to KEY_DIGITS decimals;
  * two point sets are "the same" when their distance-from-one-vertex
    profiles (scaled to unit shortest distance, rounded to PROFILE_DIGITS)
    and vertex counts are equal. This is a necessary test for congruence,
    not a sufficient one;
  * "every vertex sees the same profile" is a necessary test for vertex
    transitivity, not a sufficient one, and it says nothing about whether
    faces are regular. Uniformity is therefore NOT decided by this run.

Observer slots: human_interest null.

  python3 experiments/wythoff_residual.py [seed]
  python3 experiments/wythoff_residual.py --small [seed]   # drops H4; own run file
  python3 experiments/wythoff_residual.py --key-digits 6 [seed]   # dedup bound; own run file
"""
import itertools
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import emlib  # noqa: E402

NAME = "wythoff_residual"
KEY_DIGITS = 9
PROFILE_DIGITS = 6
LITERAL_BITS = (16, 32)
PHI = (1 + 5 ** 0.5) / 2

# Coxeter matrices off the diagonal, as {(i, j): m}; absent pairs commute (m = 2).
GROUPS = {
    "A4": {(0, 1): 3, (1, 2): 3, (2, 3): 3},
    "B4": {(0, 1): 4, (1, 2): 3, (2, 3): 3},
    "D4": {(0, 1): 3, (1, 2): 3, (1, 3): 3},
    "F4": {(0, 1): 3, (1, 2): 4, (2, 3): 3},
    "H4": {(0, 1): 5, (1, 2): 3, (2, 3): 3},
}
SMALL_GROUPS = ("A4", "B4", "D4", "F4")
ORDER = {"A4": 120, "B4": 384, "D4": 192, "F4": 1152, "H4": 14400}

# Pre-registered before the first run (2026-11-30). Source of each carried count.
EXPECTATIONS = {
    "E1": ("distinct C1 point sets over A4, B4, D4, F4, H4 = 46", 46,
           "carried: Wikipedia, 'Uniform 4-polytope' (46 nonprismatic Wythoffian)"),
    "E2": ("the 600-cell built from coordinates matches one H4 Wythoff orbit", True,
           "derived: the 600-cell is {3,3,5}"),
    "E3": ("neither the grand antiprism nor the snub 24-cell matches any C1 point set", True,
           "carried: Wikipedia, 'Uniform 4-polytope' (nonwythoffian construction)"),
    "E4": ("inscribed 24-cells in the 600-cell (coset construction) = 25", 25,
           "carried from memory, not read this session"),
    "E5": ("great decagons in the 600-cell = 72; completely orthogonal pairs = 36", (72, 36),
           "carried from memory, not read this session"),
    "E6": ("grand antiprism: 100 vertices, one profile at every vertex", (100, 1),
           "carried: Wikipedia, 'Grand antiprism' (100 vertices, uniform)"),
    "E7": ("snub 24-cell: 96 vertices, one profile at every vertex", (96, 1),
           "carried: Wikipedia, 'Uniform 4-polytope' (snub 24-cell, 96 vertices)"),
    "E8": ("every choice inside a family gives the same diminished point set", True,
           "proposed: the families are single orbits of the 600-cell's symmetry"),
    "E9": ("bi-24-diminished 600-cell (two disjoint 24-cells removed) is told apart "
           "from a uniform polytope by this run's instruments", True,
           "carried: Wikipedia, 'Uniform 4-polytope' lists it as nonuniform"),
    "E11": ("every C1 orbit's vertex count divides the group order, and every orbit "
            "reads one profile", True,
            "post-hoc: added 2026-11-30 after the key_digits=9 run was read "
            "(H4 orbits of 7212 / 7218 / 14532 points); kept beside the first run"),
    "E10": ("C2 is shorter than the literal code on every residual object, and costs "
            "every C1 object at most 1 extra bit", True, "proposed"),
}


# ---------- linear algebra ----------

def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def simple_roots(coxeter):
    """Unit simple roots from the Gram matrix G_ij = -cos(pi / m_ij), by Cholesky."""
    n = 4
    g = [[1.0 if i == j else -math.cos(math.pi / coxeter.get((min(i, j), max(i, j)), 2))
          for j in range(n)] for i in range(n)]
    low = [[0.0] * n for _ in range(n)]
    for i in range(n):
        for j in range(i + 1):
            s = g[i][j] - sum(low[i][k] * low[j][k] for k in range(j))
            low[i][j] = math.sqrt(s) if i == j else s / low[j][j]
    return low


def solve(a, b):
    """Gaussian elimination with partial pivoting, a square."""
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


def reflect(v, r):
    k = 2 * dot(v, r)
    return [x - k * y for x, y in zip(v, r)]


def key(v):
    return tuple(round(x, KEY_DIGITS) + 0.0 for x in v)


def set_key_digits(n):
    global KEY_DIGITS
    KEY_DIGITS = n


def orbit(seed_point, roots):
    seen = {key(seed_point): seed_point}
    frontier = [seed_point]
    while frontier:
        nxt = []
        for v in frontier:
            for r in roots:
                w = reflect(v, r)
                k = key(w)
                if k not in seen:
                    seen[k] = w
                    nxt.append(w)
        frontier = nxt
    return list(seen.values())


def wythoff(group, rings):
    roots = simple_roots(GROUPS[group])
    p = solve(roots, [0.5 if i in rings else 0.0 for i in range(4)])
    return orbit(p, roots)


# ---------- probes ----------

def profile(points, i):
    """Distances from vertex i to all others, scaled to unit shortest, as a sorted
    tuple of (distance, count)."""
    v = points[i]
    ds = [math.dist(v, w) for j, w in enumerate(points) if j != i]
    m = min(ds)
    out = {}
    for d in ds:
        k = round(d / m, PROFILE_DIGITS)
        out[k] = out.get(k, 0) + 1
    return tuple(sorted(out.items()))


def signature(points):
    return (len(points), profile(points, 0))


def profile_count(points, sample=None):
    """Number of distinct vertex profiles; every vertex, or the first `sample`."""
    idx = range(len(points)) if sample is None else range(min(sample, len(points)))
    return len({profile(points, i) for i in idx}), len(idx)


def shortest(points):
    return min(math.dist(a, b) for a, b in itertools.combinations(points, 2))


# ---------- the 600-cell as the binary icosahedral group ----------

def even_perms(v):
    out = []
    for p in itertools.permutations(range(4)):
        inv = sum(1 for a, b in itertools.combinations(range(4), 2) if p[a] > p[b])
        if inv % 2 == 0:
            out.append([v[p[k]] for k in range(4)])
    return out


def cell600():
    pts = {}
    for i in range(4):
        for s in (1, -1):
            v = [0.0] * 4
            v[i] = float(s)
            pts[key(v)] = v
    for signs in itertools.product((0.5, -0.5), repeat=4):
        pts[key(signs)] = list(signs)
    base = (PHI / 2, 0.5, 1 / (2 * PHI), 0.0)
    for signs in itertools.product((1, -1), repeat=3):
        v = [base[0] * signs[0], base[1] * signs[1], base[2] * signs[2], 0.0]
        for w in even_perms(v):
            pts[key(w)] = w
    return list(pts.values())


def qmul(a, b):
    a0, a1, a2, a3 = a
    b0, b1, b2, b3 = b
    return [a0 * b0 - a1 * b1 - a2 * b2 - a3 * b3,
            a0 * b1 + a1 * b0 + a2 * b3 - a3 * b2,
            a0 * b2 - a1 * b3 + a2 * b0 + a3 * b1,
            a0 * b3 + a1 * b2 - a2 * b1 + a3 * b0]


def qinv(a):
    return [a[0], -a[1], -a[2], -a[3]]


def inscribed_24_cells(verts):
    index = {key(v): i for i, v in enumerate(verts)}
    t = [i for i, v in enumerate(verts) if all(abs(abs(x) - 0.5) < 1e-9 for x in v)
         or sorted(abs(x) for x in v) == [0.0, 0.0, 0.0, 1.0]]
    conj = set()
    for g in verts:
        gi = qinv(g)
        conj.add(frozenset(index[key(qmul(qmul(g, verts[i]), gi))] for i in t))
    cosets = set()
    for sub in conj:
        for q in verts:
            cosets.add(frozenset(index[key(qmul(q, verts[i]))] for i in sub))
            cosets.add(frozenset(index[key(qmul(verts[i], q))] for i in sub))
    return len(t), len(conj), sorted(cosets, key=sorted)


def decagons(verts):
    c36 = math.cos(math.pi / 5)
    found = set()
    for i, j in itertools.combinations(range(len(verts)), 2):
        if abs(dot(verts[i], verts[j]) - c36) > 1e-9:
            continue
        a = verts[i]
        b = [y - c36 * x for x, y in zip(a, verts[j])]
        nb = math.sqrt(dot(b, b))
        b = [x / nb for x in b]
        ring = []
        for k, v in enumerate(verts):
            pa, pb = dot(v, a), dot(v, b)
            if abs(dot(v, v) - pa * pa - pb * pb) < 1e-9:
                ring.append(k)
        found.add(frozenset(ring))
    rings = sorted(found, key=sorted)
    pairs = []
    for x, y in itertools.combinations(range(len(rings)), 2):
        if all(abs(dot(verts[p], verts[q])) < 1e-9 for p in rings[x] for q in rings[y]):
            pairs.append((x, y))
    return rings, pairs


def _cell24():
    pts = [[0.0] * 4 for _ in range(8)]
    for i in range(4):
        pts[2 * i][i], pts[2 * i + 1][i] = 1.0, -1.0
    return pts + [list(s) for s in itertools.product((0.5, -0.5), repeat=4)]


P24 = _cell24()


def minus(verts, removed):
    return [v for i, v in enumerate(verts) if i not in removed]


# ---------- the code lengths (DERIVED, scheme declared) ----------

def bits(n):
    return math.log2(n) if n > 1 else 0.0


CODE = ("literal: N vertices x 4 coordinates x b bits, b in LITERAL_BITS. "
        "C1: log2(#groups) + log2(#non-empty ring sets) for an object a C1 code "
        "reaches, null otherwise. C2: 1 flag bit + C1, or 1 flag bit + C1(600-cell) "
        "+ log2(#families) + log2(#choices of the k-set inside the family). "
        "The code is one declared choice; another code moves every number.")


# ---------- run ----------

def run(small=False):
    groups = SMALL_GROUPS if small else tuple(GROUPS)
    ring_sets = [s for r in range(1, 5) for s in itertools.combinations(range(4), r)]
    c1 = []
    for g in groups:
        for rings in ring_sets:
            pts = wythoff(g, set(rings))
            sample = None if len(pts) <= 600 else 8
            pc, pn = profile_count(pts, sample)
            c1.append({"group": g, "rings": list(rings), "vertices": len(pts),
                       "shortest": shortest(pts) if len(pts) <= 2000 else
                       min(math.dist(pts[0], w) for w in pts[1:]),
                       "shortest_read_as": "all pairs" if len(pts) <= 2000 else
                       "from vertex 0 only",
                       "profiles_distinct": pc, "profiles_read_at": pn,
                       "_sig": signature(pts)})
    distinct = {}
    for e in c1:
        distinct.setdefault(e["_sig"], []).append(f'{e["group"]}{e["rings"]}')
    for e in c1:
        e["same_point_set_as"] = distinct[e["_sig"]]

    out = {"instrument": {"key_digits": KEY_DIGITS, "profile_digits": PROFILE_DIGITS,
                          "same_set_test": "vertex count + profile from vertex 0 "
                                           "(necessary, not sufficient)",
                          "transitivity_test": "one profile at every vertex read "
                                               "(necessary, not sufficient; faces not read)",
                          "groups": list(groups)},
           "c1_codes": [{k: v for k, v in e.items() if k != "_sig"} for e in c1],
           "c1_distinct_point_sets": len(distinct)}

    v600 = cell600()
    sig600 = signature(v600)
    out["cell600"] = {"vertices": len(v600), "matches_c1": distinct.get(sig600)}

    nt, nconj, cells24 = inscribed_24_cells(v600)
    rings, dpairs = decagons(v600)
    disjoint24 = [(a, b) for a, b in itertools.combinations(range(len(cells24)), 2)
                  if not (cells24[a] & cells24[b])]
    out["families"] = {"binary_tetrahedral_order": nt, "conjugate_subgroups": nconj,
                       "inscribed_24_cells": len(cells24),
                       "each_is_a_24_cell": all(
                           signature([v600[i] for i in c]) == signature(P24) for c in cells24),
                       "disjoint_24_cell_pairs": len(disjoint24),
                       "great_decagons": len(rings), "orthogonal_decagon_pairs": len(dpairs)}

    objects = {}

    def diminished(label, family, removals, choices):
        sigs = {signature(minus(v600, r)) for r in removals}
        pts = minus(v600, removals[0])
        pc, pn = profile_count(pts)
        objects[label] = {"family": family, "vertices": len(pts), "choices": choices,
                          "point_sets_over_all_choices": len(sigs),
                          "profiles_distinct": pc, "profiles_read_at": pn,
                          "shortest_over_600cell_edge": shortest(pts) / shortest(v600),
                          "matches_c1": distinct.get(signature(pts)), "_pts": pts}

    diminished("snub 24-cell (600-cell minus one 24-cell)", "24-cell",
               [set(c) for c in cells24], len(cells24))
    diminished("grand antiprism (600-cell minus an orthogonal decagon pair)", "decagon pair",
               [set(rings[a]) | set(rings[b]) for a, b in dpairs], len(dpairs))
    diminished("bi-24-diminished 600-cell (two disjoint 24-cells)", "24-cell",
               [set(cells24[a]) | set(cells24[b]) for a, b in disjoint24], len(disjoint24))

    n_rings = len(ring_sets)
    c1_bits = bits(len(groups)) + bits(n_rings)
    lengths = []
    for e in c1:
        lengths.append({"object": f'{e["group"]}{e["rings"]}', "vertices": e["vertices"],
                        "literal": {b: e["vertices"] * 4 * b for b in LITERAL_BITS},
                        "C1": c1_bits, "C2": 1 + c1_bits})
    for label, o in objects.items():
        lengths.append({"object": label, "vertices": o["vertices"],
                        "literal": {b: o["vertices"] * 4 * b for b in LITERAL_BITS},
                        "C1": c1_bits if o["matches_c1"] else None,
                        "C2": 1 + c1_bits + bits(2) + bits(o["choices"])})
    out["code"] = CODE
    out["description_lengths_bits"] = lengths
    out["residual_objects"] = {k: {kk: vv for kk, vv in v.items() if kk != "_pts"}
                               for k, v in objects.items()}

    snub = objects["snub 24-cell (600-cell minus one 24-cell)"]
    gap = objects["grand antiprism (600-cell minus an orthogonal decagon pair)"]
    bi = objects["bi-24-diminished 600-cell (two disjoint 24-cells)"]
    resid = [x for x in lengths if x["object"] in objects]
    observed = {
        "E1": len(distinct),
        "E2": bool(distinct.get(sig600)),
        "E3": not gap["matches_c1"] and not snub["matches_c1"],
        "E4": len(cells24),
        "E5": (len(rings), len(dpairs)),
        "E6": (gap["vertices"], gap["profiles_distinct"]),
        "E7": (snub["vertices"], snub["profiles_distinct"]),
        "E8": all(o["point_sets_over_all_choices"] == 1 for o in objects.values()),
        "E9": bi["profiles_distinct"] > 1,
        "E11": all(ORDER[e["group"]] % e["vertices"] == 0 and e["profiles_distinct"] == 1
                   for e in c1),
        "E10": all(x["C2"] < min(x["literal"].values()) for x in resid),
    }
    checks, nexts = {}, []
    for k, (text, want, source) in EXPECTATIONS.items():
        got = observed[k]
        if small and k in ("E1", "E2"):
            verdict = "not interpretable atm"
            why = "H4 dropped under --small"
        else:
            verdict = "holds" if got == want else "fails"
            why = None
        checks[k] = {"expectation": text, "expected": want, "observed": got,
                     "source": source, "verdict": verdict, "note": why}
        if verdict == "fails":
            nexts.append({"from": k, "mismatch": f"{text}: expected {want!r}, got {got!r}",
                          "status": "PROPOSED: new starting point, not yet run"})
    out["expectations"] = checks
    out["next_starting_points"] = nexts
    return out


AI_INTEREST = (
    "AI reading (Perplexity, written after the key_digits=9 run was read): where C1 "
    "stops depends on what C1 is allowed to hold. Ringed diagrams alone reach 45 "
    "distinct point sets; the carried count of 46 holds the snub 24-cell inside, as "
    "an alternation. The residual moves with the definition of the compression, not "
    "only with computation. C2 reaches the residual in about 13 bits against 6144 or "
    "more literal bits, but it also reaches the bi-24-diminished 600-cell, which the "
    "carried table calls nonuniform and which this run's probes cannot tell apart: "
    "C2 overgenerates, and the instrument does not see it.")


def main(argv):
    small = "--small" in argv
    args = [a for a in argv if a != "--small"]
    kd = None
    if "--key-digits" in args:
        i = args.index("--key-digits")
        kd = int(args[i + 1])
        del args[i:i + 2]
        set_key_digits(kd)
    seed = int(args[0]) if args else 0
    out = run(small)
    name = NAME + ("_small" if small else "") + (f"_key{kd}" if kd is not None else "")
    symbols = ["W" if x["C1"] is not None else "R" for x in out["description_lengths_bits"]]
    comp = emlib.compressibility(symbols, "one symbol per object, in run order: W = a C1 code "
                                 "reaches it, R = residual (C1 null)")
    params = {"small": small, "groups": list(out["instrument"]["groups"]),
              "literal_bits": list(LITERAL_BITS), "key_digits": KEY_DIGITS,
              "profile_digits": PROFILE_DIGITS}
    path = emlib.write_run(name, seed, params, out, None, AI_INTEREST, comp, None)
    print(path)
    for k, c in out["expectations"].items():
        print(k, c["verdict"], "| expected", c["expected"], "| observed", c["observed"])
    print("next starting points:", len(out["next_starting_points"]))


if __name__ == "__main__":
    main(sys.argv[1:])

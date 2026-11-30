"""aw. cell_reading -- Q16: an instrument that reads cells, and what C2 makes
once it can be seen.

CC0. Co-authored (JinnZ2, Perplexity). Stdlib only. Follows
experiments/wythoff_residual.py (av), whose E9 failed: distance profiles
could not tell the bi-24-diminished 600-cell from a uniform polytope.

  instrument  toolkit/cells.read: facets by a vertex-anchored search, 2-faces
              per facet, closure certificate (every 2-face in exactly two
              facets), Euler number, and the readings regular_face,
              one_profile, uniform_cell, uniform_reading (see the module).
  controls    every distinct C1 point set of av with at most VMAX vertices:
              each should read uniform. Above VMAX the reading is void, and
              the bound is logged beside it.
  C2 outputs  the 600-cell minus k disjoint inscribed 24-cells (k = 1..4),
              and minus k disjoint orthogonal decagon pairs (k = 1..KDEC),
              every choice, grouped by point-set signature; one member of
              each class is read.
  classes     uniform_reading; else 'equal edges, one profile' (the
              definition of a scaliform polytope with transitivity replaced
              by one_profile); else neither.

  python3 experiments/cell_reading.py [seed]
  python3 experiments/cell_reading.py --small [seed]
  python3 experiments/cell_reading.py --edges-nearest [seed]   # the first reading
      (edges as each vertex's two nearest in a face, no widening), kept because
      it broke: Euler -72 with closure on the 48-point set, and no closure on
      the 60-point set
"""
import itertools
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import emlib  # noqa: E402
import wythoff_residual as W  # noqa: E402
from toolkit import cells as C  # noqa: E402

NAME = "cell_reading"
VMAX = 720
KDEC = 3
SMALL = {"vmax": 200, "kdec": 2}

EXPECTATIONS = {
    "F1": ("every C1 control read closes (closure certificate) with Euler number 0", True,
           "derived: the boundary of a convex 4-polytope is a 3-sphere"),
    "F2": ("every C1 control reads uniform", True, "derived: Wythoff forms are uniform"),
    "F3": ("grand antiprism: 320 cells (300 tetrahedra, 20 pentagonal antiprisms), 720 "
           "faces, 500 edges, uniform", (320, 720, 500, True),
           "carried: Wikipedia, 'Grand antiprism' (REFERENCES R6)"),
    "F4": ("snub 24-cell: 144 cells (120 tetrahedra, 24 icosahedra), 480 faces, 432 "
           "edges, uniform", (144, 480, 432, True),
           "carried: Wikipedia, 'Uniform 4-polytope' (R6)"),
    "F5": ("bi-24-diminished 600-cell: 48 cells, 192 faces, 216 edges, not uniform",
           (48, 192, 216, False), "carried: Wikipedia, 'Uniform 4-polytope' (R6)"),
    "F6": ("among C2 outputs, only the snub 24-cell and the grand antiprism read uniform",
           True, "proposed"),
}


def cls(r):
    if r["uniform_reading"]:
        return "uniform"
    if r["closed"] and r["one_profile"] and len(r["edge_lengths"]) == 1:
        return "equal edges, one profile"
    return "neither"


def disjoint_ksets(sets, k):
    out = []
    for combo in itertools.combinations(range(len(sets)), k):
        if all(not (sets[a] & sets[b]) for a, b in itertools.combinations(combo, 2)):
            out.append(combo)
    return out


def run(small=False, edges="faces", widen_to=4):
    def R(pts):
        return C.read(pts, edges=edges, widen_to=widen_to)
    vmax = SMALL["vmax"] if small else VMAX
    kdec = SMALL["kdec"] if small else KDEC
    controls = []
    seen = set()
    ring_sets = [s for r in range(1, 5) for s in itertools.combinations(range(4), r)]
    for g in W.GROUPS:
        for rings in ring_sets:
            pts = W.wythoff(g, set(rings))
            sig = W.signature(pts)
            if sig in seen:
                continue
            seen.add(sig)
            row = {"code": f"{g}{list(rings)}", "vertices": len(pts)}
            if len(pts) > vmax:
                row.update({"reading": None, "bound": f"vertices > vmax = {vmax}"})
            else:
                t = time.perf_counter()
                r = R(pts)
                row.update({"reading": r, "class": cls(r),
                            "seconds": round(time.perf_counter() - t, 3)})
            controls.append(row)

    v = W.cell600()
    _, _, c24 = W.inscribed_24_cells(v)
    rings, pairs = W.decagons(v)
    dpair_sets = [set(rings[a]) | set(rings[b]) for a, b in pairs]
    c24_sets = [set(c) for c in c24]
    outputs = []
    for family, sets, kmax in (("24-cell", c24_sets, 4), ("decagon pair", dpair_sets, kdec)):
        for k in range(1, kmax + 1):
            choices = disjoint_ksets(sets, k)
            classes = {}
            for combo in choices:
                removed = set().union(*(sets[i] for i in combo))
                pts = W.minus(v, removed)
                classes.setdefault(W.signature(pts), []).append(combo)
            for sig, members in classes.items():
                removed = set().union(*(sets[i] for i in members[0]))
                pts = W.minus(v, removed)
                t = time.perf_counter()
                r = R(pts) if len(pts) >= 5 else None
                outputs.append({"family": family, "k": k, "choices_total": len(choices),
                                "choices_in_class": len(members), "vertices": len(pts),
                                "matches_c1": bool(sig in seen),
                                "reading": r, "class": cls(r) if r else None,
                                "seconds": round(time.perf_counter() - t, 3)})

    read_controls = [c for c in controls if c["reading"] is not None]

    def find(family, k):
        return [o for o in outputs if o["family"] == family and o["k"] == k]

    gap = find("decagon pair", 1)[0]["reading"]
    snub = find("24-cell", 1)[0]["reading"]
    bi = find("24-cell", 2)[0]["reading"]
    uniform_c2 = sorted({(o["family"], o["k"]) for o in outputs
                         if o["class"] == "uniform" and not o["matches_c1"]})
    observed = {
        "F1": all(c["reading"]["closed"] and c["reading"]["euler"] == 0 for c in read_controls),
        "F2": all(c["class"] == "uniform" for c in read_controls),
        "F3": (gap["cells"], gap["faces"], gap["edges"], gap["uniform_reading"]),
        "F4": (snub["cells"], snub["faces"], snub["edges"], snub["uniform_reading"]),
        "F5": (bi["cells"], bi["faces"], bi["edges"], bi["uniform_reading"]),
        "F6": uniform_c2 == [("24-cell", 1), ("decagon pair", 1)],
    }
    checks, nexts = {}, []
    for k, (text, want, source) in EXPECTATIONS.items():
        got = observed[k]
        verdict = "holds" if got == want else "fails"
        checks[k] = {"expectation": text, "expected": want, "observed": got,
                     "source": source, "verdict": verdict}
        if verdict == "fails":
            nexts.append({"from": k, "mismatch": f"{text}: expected {want!r}, got {got!r}",
                          "status": "PROPOSED: new starting point, not yet run"})
    return {"instrument": {"module": "toolkit/cells.py", "shells": 2, "edges": edges,
                           "widen_to": widen_to, "vmax": vmax,
                           "kdec": kdec, "digits": C.DIGITS,
                           "transitivity": "one_profile (necessary, not sufficient)"},
            "controls": controls, "c2_outputs": outputs,
            "c1_read": len(read_controls), "c1_void": len(controls) - len(read_controls),
            "expectations": checks, "next_starting_points": nexts}


AI_INTEREST = (
    "AI reading (Perplexity): the cell reader separates what the distance reader "
    "could not. The bi-24-diminished 600-cell closes, has equal edges and one profile, "
    "and its 48 cells are all 9-vertex solids with non-regular vertex sets: outside the "
    "uniform scope, C2 still produces polytopes with equal edges and one profile, which "
    "is the scaliform condition. The overreach of C2 reads as a compression of a "
    "different class.")


def main(argv):
    small = "--small" in argv
    nearest = "--edges-nearest" in argv
    args = [a for a in argv if a not in ("--small", "--edges-nearest")]
    seed = int(args[0]) if args else 0
    out = run(small, edges="nearest" if nearest else "faces",
              widen_to=None if nearest else 4)
    symbols = [{"uniform": "U", "equal edges, one profile": "S", "neither": "N", None: "0"}
               [o["class"]] for o in out["c2_outputs"]]
    comp = emlib.compressibility(symbols, "one symbol per C2 class in run order: U uniform, "
                                 "S equal edges + one profile, N neither, 0 not read")
    path = emlib.write_run(NAME + ("_small" if small else "") + ("_nearest" if nearest else ""),
                           seed,
                           {"small": small, "edges": out["instrument"]["edges"],
                            "widen_to": out["instrument"]["widen_to"],
                            "vmax": out["instrument"]["vmax"],
                            "kdec": out["instrument"]["kdec"]},
                           out, None, AI_INTEREST, comp, None)
    print(path)
    for k, c in out["expectations"].items():
        print(k, c["verdict"], "| expected", c["expected"], "| observed", c["observed"])
    for o in out["c2_outputs"]:
        print(o["family"], o["k"], o["vertices"], o["choices_in_class"], "/",
              o["choices_total"], o["class"], o["matches_c1"], o["seconds"])
    print("controls read", out["c1_read"], "void", out["c1_void"])


if __name__ == "__main__":
    main(sys.argv[1:])

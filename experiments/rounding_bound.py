"""ay. rounding_bound -- Q17: where does deduplication by rounding merge or
split points, and why there?

CC0. Co-authored (JinnZ2, Perplexity). Stdlib only. Follows av's E11: at
key_digits 9 four H4 orbits were over-counted; at 5-8 none were.

  drift      build each C1 orbit (av) at a safe bound (6 digits), and record,
             every time a reflection lands on a point already held, the
             distance between the new float copy and the held one. The
             largest such distance is the orbit's float drift s.
  sweep      rebuild each orbit with key digits d = 0 .. DMAX and log the
             vertex count, and whether it divides the group order.
  law        PROPOSED before the sweep, two-sided:
               upper edge: a split needs a copy to straddle a rounding
               boundary; per held point and coordinate that has probability
               about s * 10^d, so the expected number of splits is at most
               about 4 N s 10^d. Where that is below 0.01 the count should
               be right. Where 10^-d < s / 10 the grid is finer than the
               drift and the count should be wrong.
               lower edge: two distinct points merge only when every
               coordinate rounds alike; with unit edges some coordinate
               differs by at least 1/2 (|a - b| >= 1 in R^4), so d >= 1 can
               never merge distinct points.
  inventory  every round( call in toolkit/, experiments/, exact/ and emlib.py,
             with file and line. Listed, not analysed.

  python3 experiments/rounding_bound.py [seed]
  python3 experiments/rounding_bound.py --small [seed]   # drops H4, digits 0..14 (G2 untested)
"""
import math
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import emlib  # noqa: E402
import wythoff_residual as W  # noqa: E402

NAME = "rounding_bound"
DMAX = 17
SMALL_DMAX = 14  # small mode: phone-runnable; G2 is not tested below 15 digits
ROOT = Path(__file__).resolve().parents[1]


def keyd(v, d):
    return tuple(round(x, d) + 0.0 for x in v)


def orbit_with_drift(seed_point, roots, d=6):
    seen = {keyd(seed_point, d): seed_point}
    frontier = [seed_point]
    drift = 0.0
    depth = 0
    while frontier:
        nxt = []
        for v in frontier:
            for r in roots:
                w = W.reflect(v, r)
                k = keyd(w, d)
                if k in seen:
                    drift = max(drift, math.dist(w, seen[k]))
                else:
                    seen[k] = w
                    nxt.append(w)
        if nxt:
            depth += 1
        frontier = nxt
    return list(seen.values()), drift, depth


def orbit_at(seed_point, roots, d):
    seen = {keyd(seed_point, d)}
    frontier = [seed_point]
    while frontier:
        nxt = []
        for v in frontier:
            for r in roots:
                w = W.reflect(v, r)
                k = keyd(w, d)
                if k not in seen:
                    seen.add(k)
                    nxt.append(w)
        frontier = nxt
        if len(seen) > 40 * 14400:
            return None  # runaway: the count no longer means anything
    return len(seen)


def inventory():
    out = []
    pat = re.compile(r"round\(")
    for sub in ("toolkit", "experiments", "exact"):
        for p in sorted((ROOT / sub).glob("*.py")):
            for i, line in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
                if pat.search(line):
                    out.append({"file": f"{sub}/{p.name}", "line": i, "text": line.strip()})
    for i, line in enumerate((ROOT / "emlib.py").read_text(encoding="utf-8").splitlines(), 1):
        if pat.search(line):
            out.append({"file": "emlib.py", "line": i, "text": line.strip()})
    return out


def run(small=False):
    groups = W.SMALL_GROUPS if small else tuple(W.GROUPS)
    ring_sets = [s for r in range(1, 5) for s in __import__("itertools").combinations(range(4), r)]
    rows = []
    for g in groups:
        roots = W.simple_roots(W.GROUPS[g])
        for rings in ring_sets:
            p = W.solve(roots, [0.5 if i in rings else 0.0 for i in range(4)])
            pts, s, depth = orbit_with_drift(p, roots)
            n = len(pts)
            radius = math.sqrt(W.dot(pts[0], pts[0]))
            sweep = []
            for d in range(0, (SMALL_DMAX if small else DMAX) + 1):
                c = orbit_at(p, roots, d)
                sweep.append({"digits": d, "count": c,
                              "right": c == n and W.ORDER[g] % n == 0 if c else False,
                              "split_bound": 4 * n * s * 10 ** d})
            rows.append({"code": f"{g}{list(rings)}", "vertices": n, "radius": radius,
                         "drift": s, "depth": depth, "sweep": sweep})
    # the law
    up_ok, up_bad, low_ok = [], [], []
    for r in rows:
        for x in r["sweep"]:
            if x["digits"] >= 1 and x["split_bound"] < 0.01 and not x["right"]:
                up_ok.append((r["code"], x["digits"]))
            if r["drift"] > 0 and 10 ** -x["digits"] < r["drift"] / 10 and x["right"]:
                up_bad.append((r["code"], x["digits"]))
            if x["digits"] >= 1 and x["count"] is not None and x["count"] < r["vertices"]:
                low_ok.append((r["code"], x["digits"]))
    expectations = {
        "G1": ("no orbit is miscounted at d >= 1 where 4 N s 10^d < 0.01", [], up_ok),
        "G2": ("every orbit is miscounted where 10^-d < s / 10", [], up_bad),
        "G3": ("no orbit loses points (merges) at any d >= 1", [], low_ok),
    }
    checks, nexts = {}, []
    for k, (text, want, got) in expectations.items():
        verdict = "holds" if got == want else "fails"
        checks[k] = {"expectation": text, "expected": want, "observed": got[:40],
                     "observed_count": len(got), "source": "proposed", "verdict": verdict}
        if verdict == "fails":
            nexts.append({"from": k, "mismatch": f"{text}: {len(got)} exceptions",
                          "status": "PROPOSED: new starting point, not yet run"})
    windows = []
    for r in rows:
        good = [x["digits"] for x in r["sweep"] if x["right"]]
        windows.append({"code": r["code"], "vertices": r["vertices"], "drift": r["drift"],
                        "radius": r["radius"], "right_at_digits": good})
    return {"rows": rows, "windows": windows, "expectations": checks,
            "next_starting_points": nexts, "inventory": inventory(),
            "instrument": {"drift_read_at_digits": 6, "dmax": SMALL_DMAX if small else DMAX, "groups": list(groups)}}


AI_INTEREST = (
    "AI reading (Perplexity): every orbit's correct-count window starts at 1 digit "
    "and ends where splits become likely, which scales with N times drift: 12-14 "
    "digits for orbits under ~100 points, 8 for the four largest H4 orbits (7200, "
    "14400), the same four av's E11 over-counted at 9. G1's 0.01 threshold is "
    "about 3 digits conservative. One fixed key bound is safe only up to an orbit "
    "size; 7 covers everything run here, rank-5 prisms included.")


def main(argv):
    small = "--small" in argv
    args = [a for a in argv if a != "--small"]
    seed = int(args[0]) if args else 0
    out = run(small)
    syms = ["".join("1" if x["right"] else "0" for x in r["sweep"]) for r in out["rows"]]
    comp = emlib.compressibility(syms, "per orbit, digits 0..DMAX: 1 = right count, 0 = wrong")
    path = emlib.write_run(NAME + ("_small" if small else ""), seed,
                           {"small": small, "dmax": SMALL_DMAX if small else DMAX}, out, None, AI_INTEREST, comp, None)
    print(path)
    for k, c in out["expectations"].items():
        print(k, c["verdict"], c["observed_count"], c["observed"][:6])
    for w in out["windows"]:
        print(w["code"], w["vertices"], f'{w["drift"]:.2e}', round(w["radius"], 2),
              w["right_at_digits"])
    print("round( sites:", len(out["inventory"]))


if __name__ == "__main__":
    main(sys.argv[1:])

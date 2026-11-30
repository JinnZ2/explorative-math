"""Perplexity's replay of Kimi's Q1 archive with this repository's toolkit.
CC0. Stdlib only. Run from the repository root:
    python3 docs/outside/2026-11-30_kimi-q1-tesseract/replay.py
"""
import json
import math
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from toolkit import primitives as P, probes as Q, composers as C  # noqa: E402

HERE = Path(__file__).resolve().parent
run = json.loads((HERE / "as_received" / "q1_tesseract_angles_seed1.json").read_text())
planes = [(tuple(int(x) for x in k[len("plane ("):-1].split(",")), v)
          for k, v in run["outputs"]["angles"].items()]
H = P.hypercube(4)


def k(pa, tol=1e-6):
    return Q.rotational_symmetry(C.rotate_project(H, pa), k_max=24, rel_tol=tol)


def top(pa):
    return max(k(pa) or [0])


out = {"planes_in_order": [[list(p), v] for p, v in planes]}
out["k_listed_order"] = {"1e-6": k(planes), "1e-9": k(planes, 1e-9)}
out["k_reversed_order"] = k(planes[::-1])
r6 = [(p, round(v, 6)) for p, v in planes]
out["k_6_decimals"] = {"1e-6": k(r6), "1e-9": k(r6, 1e-9)}

sweeps = {}
for i, (p, v) in enumerate(planes):            # listed planes: angle moved in place
    s = []
    for step in range(-6, 7):
        pa = list(planes)
        pa[i] = (p, v + 0.05 * step)
        s.append(top(pa))
    sweeps[str(p)] = s
for p in [(0, 2), (2, 3)]:                      # other planes: rotation appended last
    sweeps[str(p) + " appended"] = [top(planes + [(p, 0.05 * s)]) for s in range(-6, 7)]
sweeps["(2, 3) prepended"] = [top([((2, 3), 0.05 * s)] + planes) for s in range(-6, 7)]
out["sweeps"] = sweeps
out["sweeps_match_archive"] = {p: sweeps[p] == run["outputs"]["single_plane_sweeps"][p]
                               for p in ["(0, 3)", "(0, 1)", "(1, 3)", "(1, 2)"]}
out["sweeps_match_archive"]["(0, 2) appended"] = (
    sweeps["(0, 2) appended"] == run["outputs"]["single_plane_sweeps"]["(0, 2)"])
out["sweeps_match_archive"]["(2, 3) appended"] = (
    sweeps["(2, 3) appended"] == run["outputs"]["single_plane_sweeps"]["(2, 3)"])

rng = random.Random(5)
changed = 0
for _ in range(200):                            # a last (2,3) rotation, any start
    pa = [(pp, rng.uniform(-math.pi, math.pi)) for pp in P.all_planes(4)]
    a = C.rotate_project(H, pa)
    b = C.rotate_project(H, pa + [((2, 3), rng.uniform(0, 2 * math.pi))])
    changed += max(abs(x - y) for u, w in zip(a, b) for x, y in zip(u, w)) > 1e-12
out["random_starts_where_last_23_rotation_moved_projection"] = [changed, 200]

rng = random.Random(1)
out["random_arm_k_gt_2"] = [sum(top([(pp, rng.uniform(0, 2 * math.pi))
                                     for pp in P.all_planes(4)]) > 2 for _ in range(500)), 500]
pert = {}
for sig in (1e-6, 1e-4):
    rng = random.Random(1)
    pert[str(sig)] = [sum(top([(p, v + rng.gauss(0, sig)) for p, v in planes]) > 2
                          for _ in range(200)), 200]
out["perturbation_gauss_each_angle_k_gt_2"] = pert

E4 = [[float(i == j) for j in range(4)] for i in range(4)]
img = P.rotate_many(E4, planes)
basis = [[img[j][i] for j in range(4)] for i in (0, 1)]
cox = json.loads((ROOT / "runs" / "coxeter_plane_seed0.json").read_text())
rec = [c for c in cox["outputs"]["cases"] if c["name"] == "tesseract"][0]["plane_basis"]
out["max_coord_diff_vs_coxeter_plane_seed0"] = max(abs(a - b) for u, w in zip(basis, rec)
                                                   for a, b in zip(u, w))
print(json.dumps(out, indent=1))

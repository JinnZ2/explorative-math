"""Perplexity's checks of Kimi's second follow-up (2026-11-30). CC0. Stdlib only.
Run from the repository root:
    python3 docs/outside/2026-11-30_kimi-q1-tesseract/followup/round2/checks.py
Prints JSON; writes nothing.
"""
import hashlib
import json
import math
import random
import sys
from itertools import combinations
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
sys.path.insert(0, str(ROOT))
from toolkit import primitives as P, probes as Q, composers as C  # noqa: E402

HERE = Path(__file__).resolve().parent
PKG = ROOT / "docs" / "outside" / "2026-11-30_kimi-q1-tesseract" / "as_received"
s0_bytes = (HERE / "as_received" / "q1_tesseract_angles_seed0.json").read_bytes()
s0 = json.loads(s0_bytes)
s1 = json.loads((PKG / "q1_tesseract_angles_seed1.json").read_text())
planes = [(tuple(int(x) for x in k[len("plane ("):-1].split(",")), v)
          for k, v in s1["outputs"]["angles"].items()]
H = P.hypercube(4)


def ks(pa):
    return Q.rotational_symmetry(C.rotate_project(H, pa), k_max=24, rel_tol=1e-6)


def arms(seed):
    """Kimi's stated scheme: one shared stream; random arm first, then gauss on the four angles."""
    rng = random.Random(seed)
    hits, best = 0, []
    for _ in range(2000):
        k = ks([(p, rng.uniform(0, math.pi)) for p in combinations(range(4), 2)])
        hits += max(k or [0]) > 2
        if max(k or [0]) > max(best or [0]):
            best = k
    pert = {}
    for sig in (1e-6, 1e-4, 1e-2, 0.1):
        pert[repr(sig)] = sum(max(ks([(p, v + rng.gauss(0, sig)) for p, v in planes]) or [0]) > 2
                              for _ in range(200))
    return {"random_arm_hits": hits, "random_arm_best": best, "perturbation_k_gt_2": pert}


o0 = s0["outputs"]
out = {
    "seed0_file": {"md5": hashlib.md5(s0_bytes).hexdigest(), "bytes": len(s0_bytes),
                   "sha256": hashlib.sha256(s0_bytes).hexdigest()},
    "seed0_defects": {
        "k_at_constructed": o0["k_at_constructed"],
        "sweep_rows_containing_8": sorted(p for p, row in o0["single_plane_sweeps"].items() if 8 in row),
        "outputs_angles": o0["angles"], "top_level_angles": s0["angles"],
        "params_seed": s0["params"]["seed"]},
    "seed0_vs_seed1_same": {k: o0[k] == s1["outputs"][k] for k in
                            ("random_arm", "perturbation_arm", "single_plane_sweeps", "max_k_observed")},
    "all_planes_equals_combinations": list(P.all_planes(4)) == list(combinations(range(4), 2)),
    "arms_Random0": arms(0),
    "arms_Random1": arms(1),
    "archived_perturbation": {k: v["k>2 count"] for k, v in s1["outputs"]["perturbation_arm"].items()},
    "archived_random_arm": s1["outputs"]["random_arm"],
}

# the prereg text, pasted separately by the user: hash and the random-arm prediction
pre = (HERE / "as_received" / "prereg.txt").read_bytes()
loop = json.loads((PKG / "LOOP_RECORD.json").read_text())
rng = random.Random(0)
readings = {}
for _ in range(2000):
    k = ks([(p, rng.uniform(0, math.pi)) for p in combinations(range(4), 2)])
    readings[str(k)] = readings.get(str(k), 0) + 1
out["prereg"] = {"characters": len(pre.decode("utf-8")), "sha256": hashlib.sha256(pre).hexdigest(),
                 "matches_loop_record": hashlib.sha256(pre).hexdigest() == loop["prereg_sha256"],
                 "with_trailing_newline_matches":
                     hashlib.sha256(pre + b"\n").hexdigest() == loop["prereg_sha256"],
                 "random_arm_readings_Random0": readings}
print(json.dumps(out, indent=1))

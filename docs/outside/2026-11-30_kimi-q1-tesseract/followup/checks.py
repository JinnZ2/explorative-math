"""Perplexity's checks of Kimi's follow-up answers (2026-11-30). CC0. Stdlib only.
Run from the repository root:
    python3 docs/outside/2026-11-30_kimi-q1-tesseract/followup/checks.py
Prints JSON; writes nothing.
"""
import hashlib
import json
import math
import re
import subprocess
import sys
import tempfile
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT))
from toolkit import primitives as P, probes as Q, composers as C  # noqa: E402

PKG = ROOT / "docs" / "outside" / "2026-11-30_kimi-q1-tesseract" / "as_received"
RESTART = ROOT / "docs" / "outside" / "2026-11-30_kimi-okcomputer" / "as_received" / "restart"
run = json.loads((PKG / "q1_tesseract_angles_seed1.json").read_text())
loop = json.loads((PKG / "LOOP_RECORD.json").read_text())
planes = [(tuple(int(x) for x in k[len("plane ("):-1].split(",")), v)
          for k, v in run["outputs"]["angles"].items()]
H = P.hypercube(4)


def top(pa):
    return max(Q.rotational_symmetry(C.rotate_project(H, pa), k_max=24, rel_tol=1e-6) or [0])


out = {}

# item 4: which sweep scheme reproduces the archived rows
arch = run["outputs"]["single_plane_sweeps"]
sweep = {}
for i, (p, v) in enumerate(planes):
    append = [top(planes + [(p, 0.05 * s)]) for s in range(-6, 7)]
    inplace = []
    for s in range(-6, 7):
        pa = list(planes)
        pa[i] = (p, v + 0.05 * s)
        inplace.append(top(pa))
    sweep[str(p)] = {"archive": arch[str(p)], "append_last": append,
                     "append_last_matches": append == arch[str(p)],
                     "in_place_matches": inplace == arch[str(p)]}
for p in [(0, 2), (2, 3)]:
    append = [top(planes + [(p, 0.05 * s)]) for s in range(-6, 7)]
    sweep[str(p)] = {"archive": arch[str(p)], "append_last_matches": append == arch[str(p)]}
out["item4_sweep_scheme"] = sweep

# items 5 and 6: what the archive itself records
out["item5_6_archive"] = {"params_seed": run["params"].get("seed"),
                          "perturb_sigmas": run["params"]["search"]["perturb_sigmas"],
                          "perturbation_arm": run["outputs"]["perturbation_arm"],
                          "random_arm": run["outputs"]["random_arm"],
                          "seed_fields_in_arms": [k for k in json.dumps(run["outputs"]).split('"')
                                                  if "seed" in k.lower()]}
p = 55 / 200
out["item5_binomial_sd_at_p_55_over_200"] = math.sqrt(200 * p * (1 - p))

# item 2: the hash is recorded; is any file here that hashes to it
target = loop["prereg_sha256"]
hits = []
for f in ROOT.rglob("*"):
    if f.is_file() and ".git" not in f.parts and f.stat().st_size < 5_000_000:
        if hashlib.sha256(f.read_bytes()).hexdigest() == target:
            hits.append(str(f.relative_to(ROOT)))
out["item2_files_matching_prereg_sha256"] = hits

# item 8: where the named functions are defined
where = {}
for name in ("hypercube", "rotate_many", "project", "all_planes", "coxeter_plane",
             "rotational_symmetry", "rotate_project", "write_run"):
    where[name] = sorted(str(f.relative_to(ROOT)) for f in [*(ROOT / "toolkit").glob("*.py"), ROOT / "emlib.py"]
                         if re.search(rf"^def {name}\b", f.read_text(), re.M))
out["item8_defined_in"] = where

# restart.py: the stated md5 and the stated discriminators
src = (RESTART / "restart.py").read_text()
with tempfile.TemporaryDirectory() as d:
    shutil.copytree(RESTART, Path(d) / "r", ignore=shutil.ignore_patterns("__pycache__"))
    st = subprocess.run([sys.executable, "restart.py", "selftest"], cwd=Path(d) / "r",
                        capture_output=True, text=True).stdout.strip().splitlines()[-1]
out["restart"] = {"md5": hashlib.md5((RESTART / "restart.py").read_bytes()).hexdigest(),
                  "selftest_last_line": st,
                  "fixtures_named": sorted(set(re.findall(r"R0\d", src))),
                  "mentions_declared_json": "declared" in src.lower(),
                  "mentions_PYTHONPATH_or_os_environ": ("PYTHONPATH" in src) or ("os.environ" in src),
                  "schema_version": re.search(r'SCHEMA_VERSION = "([^"]+)"', src).group(1)}
print(json.dumps(out, indent=1))

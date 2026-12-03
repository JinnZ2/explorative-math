"""bb. spherical_anchor -- the four unmatched 6D 5-cell chains against the
spherical simplicial helix (REFERENCES R5, carried).

CC0. Co-authored. Stdlib only. Status: PROPOSED. Falsifier and verdict rule were
committed before this ran: docs/prereg/prereg_m1_m3_2026-12-03.json.

  D  every 5 consecutive vertices a regular 4-simplex, one isometry per step
     (recomputed from the logged turns and shares, spherical_helix.read)
  E  eq 5.1, n = 5, theta = half a plane's turn, dihedral angle the chain's own
     (helix_setting.eq51); residual in the bounded form, tol 1e-9

  MATCH      D holds and E holds on all three planes
  NO_MATCH   D fails; or E fails on a plane and the chain is in the setting
             (points span = n)
  UNDECIDED  D holds, E fails somewhere, chain outside the setting (span 6, n 5)

Controls: the logged 5D chain N=24 (1,7,12) (in the setting, must be MATCH) and
the same chain with its first turn moved 1 -> 2 (E must fail).

Nothing is interpreted. Observer slots null.

  python3 experiments/spherical_anchor.py [seed]
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import emlib  # noqa: E402
import helix_setting as HS  # noqa: E402
import spherical_helix as SH  # noqa: E402

NAME = "spherical_anchor"
TOL = 1e-9
N = 5


def read_one(label, n_close, turns, shares):
    d = SH.read(label, n_close, turns, shares, N - 1)
    span = SH.rank(SH.orbit(n_close, turns, shares))
    e = HS.eq51(n_close, turns, N, d["edge_over_radius"])
    D = bool(d["every_window_is_a_regular_simplex"] and d["step_is_one_isometry"])
    in_setting = span == N
    E = e["holds_on_every_plane"]
    if D and E:
        verdict, why = "MATCH", "D holds; E holds on every plane"
    elif not D:
        verdict, why = "NO_MATCH", "D fails"
    elif E is None:
        verdict, why = "UNDECIDED", "dihedral angle undefined, E not computable"
    elif in_setting:
        verdict, why = "NO_MATCH", "E fails on a plane; chain is in the setting"
    else:
        verdict, why = "UNDECIDED", ("D holds; E fails on a plane; chain outside the setting "
                                     "(span %d, n %d)" % (span, N))
    return {"chain": label, "n_to_close": n_close, "turns": list(turns),
            "radius_squared_shares": list(shares), "points_span": span, "n": N,
            "in_setting": in_setting,
            "D_every_window_regular": d["every_window_is_a_regular_simplex"],
            "D_largest_relative_edge_spread": d["largest_relative_edge_spread"],
            "D_step_is_one_isometry": d["step_is_one_isometry"],
            "edge_over_radius": d["edge_over_radius"],
            "dihedral_deg": e["dihedral_deg"], "w": e["w"],
            "E_planes": [{"turn": p["turn"], "turn_deg": p["turn_deg"],
                          "residual": p["residual_bounded_form"], "holds": p["holds"]}
                         for p in e["planes"]],
            "E_largest_abs_residual": e["largest_abs_residual"],
            "E_holds_on_every_plane": E,
            "verdict": verdict, "reason": why}


def run(seed=0):
    r6 = emlib.load_run(emlib.RUNS / "corkscrew6_seed0.json")["outputs"]["chains"]
    unmatched = {(r["n"], tuple(r["turns"]))
                 for r in emlib.load_run(emlib.RUNS / "coxeter_exponents_seed0.json")
                 ["outputs"]["chains"] if r["verdict"] == "no match"}
    surv = []
    for c in r6["chains_using_all_three_planes"]["4"]["listed"]:
        if (c["n"], (c["p"], c["q"], c["r"])) in unmatched:
            surv.append(read_one("6D 5-cells N=%d (%d, %d, %d)" % (c["n"], c["p"], c["q"], c["r"]),
                                 c["n"], (c["p"], c["q"], c["r"]), c["radius_squared_shares"]))
    hs = emlib.load_run(emlib.RUNS / "helix_setting_seed0.json.gz")["outputs"]
    src = next(x for x in hs["slack"]["5"]["listed"] if x["n"] == 24)
    pos = read_one("control +: 5D 5-cells N=24 (1, 7, 12)", 24, tuple(src["turns"]),
                   src["radius_squared_shares"])
    t = list(src["turns"])
    t[0] = 2
    neg = read_one("control -: N=24 (2, 7, 12), shares kept", 24, tuple(t),
                   src["radius_squared_shares"])
    controls_ok = (pos["verdict"] == "MATCH") and (neg["E_holds_on_every_plane"] is False)
    return {"bound": {"seed": seed, "tol": TOL, "n": N, "preregistration":
                      "docs/prereg/prereg_m1_m3_2026-12-03.json",
                      "carried": "eq 5.1 from REFERENCES R5, body read by extraction, not fetched"},
            "survivors": surv, "control_positive": pos, "control_negative": neg,
            "controls_ok": controls_ok,
            "prediction": "UNDECIDED for all four",
            "prediction_held": all(x["verdict"] == "UNDECIDED" for x in surv),
            "summary": {x["chain"]: x["verdict"] for x in surv}}


def main(argv):
    seed = int(argv[0]) if argv else 0
    out = run(seed)
    comp = emlib.compressibility([x["verdict"][0] for x in out["survivors"]],
                                 "per survivor: first letter of the verdict")
    p = emlib.write_run(NAME, seed, {"sources": ["runs/corkscrew6_seed0.json",
                                                 "runs/coxeter_exponents_seed0.json",
                                                 "runs/helix_setting_seed0.json.gz"],
                                     "status_before_run": "PROPOSED"},
                        out, None, None, comp, None)
    print(p)
    for x in out["survivors"] + [out["control_positive"], out["control_negative"]]:
        print(x["chain"], "|", x["verdict"], "|", x["reason"])
        print("   D", x["D_every_window_is_regular"] if False else x["D_every_window_regular"],
              x["D_step_is_one_isometry"], "| dihedral", round(x["dihedral_deg"], 6),
              "| residuals", [("%.3e" % q["residual"]) for q in x["E_planes"]])
    print("controls_ok", out["controls_ok"], "| prediction held", out["prediction_held"])


if __name__ == "__main__":
    main(sys.argv[1:])

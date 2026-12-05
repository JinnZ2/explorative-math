"""bc. field_inverse_tools -- three readers for field/hexsheet sheets, each gated
on planted data before it is applied.

CC0. Co-authored. Stdlib only. CONSTRUCTED toy (field/hexsheet.py): numbers are
readings of the model, not findings about any material. Status: PROPOSED.
Gates, tolerances and the interpretation of (a) were committed before this ran:
docs/prereg/prereg_m1_m3_2026-12-03.json.

  a  rule readout   relaxed positions + per-cell field value -> linear rule
                    (alpha, intercept, r); NO_RULE where |r| < 0.3. With the
                    field unknown too, alpha * value is identifiable only as a
                    product (DERIVED): not attempted, VOID.
  b  difference     adapted sheet against the ideal reference sheet, one row per
     table          cell, never called error; binned by field value.
  c  nonlinear      alpha * s * tanh(v / s) fitted by a grid over s (alpha by
     rule           least squares at each s), residuals per cell, the linear
                    baseline beside it. Nonlinear chosen only if rms_nl <
                    0.8 * rms_lin and s is not on the grid's upper bound.

A reader that fails its gate is NOT_GATED and its application reads VOID.
Observer slots null.

  python3 experiments/field_inverse_tools.py [seed]
"""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import emlib  # noqa: E402
from field import hexsheet as H  # noqa: E402

NAME = "field_inverse_tools"
RADIUS, SWEEPS, RATE = 6, 2000, 0.15
R_NO_RULE = 0.3
S_GRID = [0.1 * (200.0 ** (i / 79.0)) for i in range(80)]     # 0.1 .. 20
S_BOUND = S_GRID[-1]
NL_RATIO = 0.8


def interior(sheet):
    s = set(sheet)
    return [c for c in sheet if all((c[0] + dq, c[1] + dr) in s for dq, dr in H.NEIGHBOURS)]


def spacing(c, pos):
    d = [math.hypot(pos[(c[0] + dq, c[1] + dr)][0] - pos[c][0],
                    pos[(c[0] + dq, c[1] + dr)][1] - pos[c][1]) for dq, dr in H.NEIGHBOURS]
    return sum(d) / 6.0 - 1.0


def pairs(sheet, field, pos):
    cs = interior(sheet)
    return [field[c] for c in cs], [spacing(c, pos) for c in cs]


def rms(res):
    return math.sqrt(sum(r * r for r in res) / len(res))


# ---- a
def rule_readout(sheet, field, pos):
    v, y = pairs(sheet, field, pos)
    r = H.pearson(v, y)
    if r is None or abs(r) < R_NO_RULE:
        return {"verdict": "NO_RULE", "r": r, "alpha": None, "intercept": None, "n": len(v)}
    a = H.slope(v, y)
    mv, my = sum(v) / len(v), sum(y) / len(y)
    return {"verdict": "RULE", "r": r, "alpha": a, "intercept": my - a * mv, "n": len(v)}


# ---- b
def difference_table(sheet, field, pos, alpha=None):
    rows = []
    cs = set(interior(sheet))
    resp = {r["cell"][0:2].__repr__(): r for r in H.responses(sheet, field, pos)}
    for c in sheet:
        ix = H.ideal_xy(c)
        r = resp[repr(list(c))]
        rows.append({"cell": list(c), "interior": c in cs, "field_value": field[c],
                     "ideal_xy": ix, "adapted_xy": list(pos[c]),
                     "displacement": [pos[c][0] - ix[0], pos[c][1] - ix[1]],
                     "size_response": r["size_response"], "shape_response": r["shape_response"]})
    xs = sorted({round(r["ideal_xy"][0], 9) for r in rows})
    cols = []
    for x in xs:
        grp = [r for r in rows if round(r["ideal_xy"][0], 9) == x and r["interior"]]
        if grp:
            cols.append({"x": x, "n": len(grp),
                         "mean_field": sum(r["field_value"] for r in grp) / len(grp),
                         "mean_dx": sum(r["displacement"][0] for r in grp) / len(grp),
                         "mean_size_response": sum(r["size_response"] for r in grp) / len(grp),
                         "mean_shape_response": sum(r["shape_response"] for r in grp) / len(grp)})
    return {"rows": rows, "by_column_of_the_sheet": cols,
            "max_abs_displacement": max(abs(q) for r in rows for q in r["displacement"]),
            "max_abs_size_response_interior": max(abs(r["size_response"]) for r in rows
                                                  if r["interior"]),
            "max_abs_shape_response_interior": max(abs(r["shape_response"]) for r in rows
                                                   if r["interior"])}


# ---- c
def _fit_s(v, y, s):
    f = [s * math.tanh(x / s) for x in v]
    den = sum(a * a for a in f)
    alpha = sum(a * b for a, b in zip(f, y)) / den if den else 0.0
    return alpha, rms([alpha * a - b for a, b in zip(f, y)])


def nonlinear_fit(sheet, field, pos):
    v, y = pairs(sheet, field, pos)
    r = H.pearson(v, y)
    if r is None or abs(r) < R_NO_RULE:
        return {"verdict": "NO_RULE", "r": r, "n": len(v)}
    den = sum(a * a for a in v)
    al = sum(a * b for a, b in zip(v, y)) / den
    lin_res = [al * a - b for a, b in zip(v, y)]
    best = min(S_GRID, key=lambda s: _fit_s(v, y, s)[1])
    lo, hi = best / 1.1, best * 1.1                      # golden refinement
    for _ in range(60):
        m1, m2 = lo + (hi - lo) * 0.382, lo + (hi - lo) * 0.618
        if _fit_s(v, y, m1)[1] < _fit_s(v, y, m2)[1]:
            hi = m2
        else:
            lo = m1
    s = (lo + hi) / 2
    if best >= S_BOUND * 0.999:
        s = best
    a_nl, rms_nl = _fit_s(v, y, s)
    nl_res = [a_nl * s * math.tanh(a / s) - b for a, b in zip(v, y)]
    at_bound = best >= S_BOUND * 0.999
    chosen = (not at_bound) and rms_nl < NL_RATIO * rms(lin_res)
    return {"verdict": "NONLINEAR" if chosen else "LINEAR", "r": r, "n": len(v),
            "linear": {"alpha": al, "rms_residual": rms(lin_res),
                       "max_abs_residual": max(abs(q) for q in lin_res)},
            "nonlinear": {"alpha": a_nl, "s": None if at_bound else s,
                          "s_on_grid_upper_bound": at_bound, "grid": [S_GRID[0], S_BOUND],
                          "rms_residual": rms_nl,
                          "max_abs_residual": max(abs(q) for q in nl_res)},
            "rms_ratio_nonlinear_over_linear": rms_nl / rms(lin_res),
            "residuals": [{"cell": list(c), "field_value": a, "spacing": b,
                           "linear_residual": lr, "nonlinear_residual": nr}
                          for c, a, b, lr, nr in zip(interior(sheet), v, y, lin_res, nl_res)]}


# ---- planted data
def planted(rule, alpha, slope, sat=None):
    sheet = H.cells(RADIUS)
    field = H.gradient_field(sheet, slope) if slope else H.uniform_field(sheet, 0.0)
    pos, bound = H.relax(sheet, field, alpha, SWEEPS, RATE, rule, sat)
    return sheet, field, pos, bound


def noise_pos(sheet, seed, sd=0.02):
    g = random.Random(seed)
    return {c: [H.ideal_xy(c)[0] + g.gauss(0, sd), H.ideal_xy(c)[1] + g.gauss(0, sd)]
            for c in sheet}


def gate_a():
    cases = []
    for al in (0.005, 0.01, 0.02):
        for sl in (0.5, 1.0):
            sh, f, p, _ = planted("linear", al, sl)
            r = rule_readout(sh, f, p)
            rel = abs(r["alpha"] - al) / al if r["alpha"] is not None else None
            cases.append({"alpha": al, "slope": sl, "readout": r, "relative_error": rel,
                          "pass": rel is not None and rel <= 0.05})
    sh = H.cells(RADIUS)
    f = H.gradient_field(sh, 0.5)
    nz = [rule_readout(sh, f, noise_pos(sh, k))["verdict"] for k in range(40)]
    n_no = nz.count("NO_RULE")
    return {"planted": cases, "planted_pass": all(c["pass"] for c in cases),
            "noise_no_rule": n_no, "noise_trials": 40, "noise_pass": n_no >= 38}


def gate_b():
    sh, f, p, _ = planted("linear", 0.01, 0.0)
    t0 = difference_table(sh, f, p)
    # amendment 1: below 1e-12 (float rounding), not exactly 0.0
    zero = t0["max_abs_displacement"] < 1e-12 and t0["max_abs_size_response_interior"] < 1e-12 \
        and t0["max_abs_shape_response_interior"] < 1e-12
    out = {"zero_field": {"max_abs_displacement": t0["max_abs_displacement"],
                          "max_abs_size_response_interior": t0["max_abs_size_response_interior"],
                          "max_abs_shape_response_interior": t0["max_abs_shape_response_interior"],
                          "pass": zero}}
    sh = H.cells(RADIUS)
    al, v = 0.01, 3.0
    f = H.uniform_field(sh, v)
    pos, _ = H.relax(sh, f, al, SWEEPS, RATE, "linear", None)
    t = difference_table(sh, f, pos)
    inn = [r for r in t["rows"] if r["interior"]]
    dev = max(abs(r["size_response"] - al * v) for r in inn)
    shp = max(r["shape_response"] for r in inn)
    out["uniform_field"] = {"value": v, "alpha": al, "max_abs_size_response_minus_alpha_v": dev,
                            "max_shape_response": shp, "pass": dev < 1e-6 and shp < 1e-6}
    out["pass"] = out["zero_field"]["pass"] and out["uniform_field"]["pass"]
    return out


def gate_c():
    sh, f, p, _ = planted("saturating", 0.02, 2.0, 1.0)
    r = nonlinear_fit(sh, f, p)
    rec = {"verdict": r["verdict"]}
    ok = False
    if r["verdict"] == "NONLINEAR":
        ea = abs(r["nonlinear"]["alpha"] - 0.02) / 0.02
        es = abs(r["nonlinear"]["s"] - 1.0) / 1.0
        rec.update({"alpha": r["nonlinear"]["alpha"], "s": r["nonlinear"]["s"],
                    "alpha_relative_error": ea, "s_relative_error": es,
                    "rms_ratio": r["rms_ratio_nonlinear_over_linear"]})
        ok = ea <= 0.10 and es <= 0.25 and r["rms_ratio_nonlinear_over_linear"] <= 0.5
    rec["pass"] = ok
    if r["verdict"] == "NONLINEAR":
        rec["observed_alpha_times_s"] = r["nonlinear"]["alpha"] * r["nonlinear"]["s"]
        rec["planted_alpha_times_s"] = 0.02 * 1.0
    lin = []
    for al, sl in ((0.005, 0.5), (0.01, 0.5), (0.01, 1.0), (0.02, 0.5), (0.02, 1.0)):
        sh, f, p, _ = planted("linear", al, sl)
        q = nonlinear_fit(sh, f, p)
        lin.append({"alpha": al, "slope": sl, "verdict": q["verdict"],
                    "rms_ratio": q.get("rms_ratio_nonlinear_over_linear")})
    sh = H.cells(RADIUS)
    f = H.gradient_field(sh, 2.0)
    nz = [nonlinear_fit(sh, f, noise_pos(sh, k))["verdict"] for k in range(40)]
    return {"planted_saturating": rec, "planted_linear": lin,
            "planted_linear_nonlinear_selected": sum(1 for x in lin if x["verdict"] == "NONLINEAR"),
            "noise_no_rule": nz.count("NO_RULE"), "noise_trials": 40,
            "pass": rec["pass"] and all(x["verdict"] != "NONLINEAR" for x in lin)
            and nz.count("NO_RULE") >= 38}


def apply(gates):
    apps = []
    for rule, sat, slope, al in (("linear", None, 0.5, 0.01), ("saturating", 1.5, 0.5, 0.01),
                                 ("saturating", 1.5, 2.0, 0.01)):
        sh, f, p, bound = planted(rule, al, slope, sat)
        rec = {"rule": rule, "saturation": sat, "slope": slope, "alpha": al,
               "relaxation_bound": bound}
        rec["a"] = rule_readout(sh, f, p) if gates["a"]["pass"] else "VOID: not gated"
        rec["b"] = ({k: v for k, v in difference_table(sh, f, p).items() if k != "rows"}
                    if gates["b"]["pass"] else "VOID: not gated")
        rec["c"] = ({k: v for k, v in nonlinear_fit(sh, f, p).items() if k != "residuals"}
                    if gates["c"]["pass"] else "VOID: not gated")
        apps.append(rec)
    return apps


def run(seed=0):
    g = {"a": gate_a(), "b": gate_b(), "c": gate_c()}
    g["a"]["pass"] = g["a"]["planted_pass"] and g["a"]["noise_pass"]
    status = {k: ("GATED" if g[k]["pass"] else "NOT_GATED") for k in g}
    return {"constructed": True,
            "bound": {"seed": seed, "radius": RADIUS, "sweeps": SWEEPS, "rate": RATE,
                      "r_no_rule": R_NO_RULE, "s_grid": [S_GRID[0], S_BOUND, len(S_GRID)],
                      "nonlinear_ratio": NL_RATIO, "estimator": "interior cells, mean distance "
                      "to the six neighbours minus 1, against the cell's field value",
                      "preregistration": "docs/prereg/prereg_m1_m3_2026-12-03.json"},
            "gates": g, "gate_status": status,
            "field_unknown_too": "VOID: alpha * value identifiable only as a product (DERIVED)",
            "applications": apply(g)}


def main(argv):
    seed = int(argv[0]) if argv else 0
    out = run(seed)
    comp = emlib.compressibility([k + ("g" if v == "GATED" else "n")
                                  for k, v in out["gate_status"].items()],
                                 "per tool: letter, g gated / n not gated")
    p = emlib.write_run(NAME, seed, {"status_before_run": "PROPOSED", "constructed": True},
                        out, None, None, comp, None)
    print(p)
    print("gate status", out["gate_status"])
    ga, gc = out["gates"]["a"], out["gates"]["c"]
    print("a planted", [(c["alpha"], c["slope"], round(c["relative_error"], 4)) for c in ga["planted"]],
          "noise NO_RULE", ga["noise_no_rule"], "/", ga["noise_trials"])
    print("b", out["gates"]["b"]["zero_field"], out["gates"]["b"]["uniform_field"])
    print("c saturating", gc["planted_saturating"], "linear selected nonlinear",
          gc["planted_linear_nonlinear_selected"], "noise NO_RULE", gc["noise_no_rule"])
    for a in out["applications"]:
        print(a["rule"], a["slope"], "| a", a["a"] if isinstance(a["a"], str) else
              {k: a["a"][k] for k in ("verdict", "alpha", "r")})
        if not isinstance(a["c"], str):
            print("    c", a["c"]["verdict"], "lin", a["c"].get("linear"), "nl", a["c"].get("nonlinear"))
        if not isinstance(a["b"], str):
            print("    b max|size|", a["b"]["max_abs_size_response_interior"])


if __name__ == "__main__":
    main(sys.argv[1:])

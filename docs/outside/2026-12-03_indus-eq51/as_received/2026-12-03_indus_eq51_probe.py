#!/usr/bin/env python3
"""eq51_probe -- independent evaluation of R5 eq 5.1 on the four 6D survivors.

WO-I2. New file. Reads logged chain parameters only (no import of the repo's
experiments/helix_setting.py or toolkit/); the equation, the dihedral, the
tolerance and the verdict rule are implemented here from the carried text.

  eq 5.1   tan(n theta) = (1 + sec(2 pi / w)) tan(theta)
           n = simplex vertex count, 2 pi / w = the simplex's dihedral angle,
           theta = half of a plane's turn.

  dihedral  cos d = c / (1 + (n - 2) c),  c = 1 - (edge/radius)^2 / 2
  cleared   cos d sin(n th) cos th - (1 + cos d) sin th cos(n th) = 0
            (the direct tan form multiplied by cos d cos(n th) cos th)

VERDICT
  MATCH      every non-vacuous plane has |cleared residual| < 1e-9
  NO_MATCH   at least one non-vacuous plane has |cleared residual| >= 1e-9
  UNDECIDED  the premise fails: n != span of the chain's points (not a
             spherical simplicial helix in that dimension), or the dihedral
             is undefined, or no non-vacuous plane exists
  VACUOUS    a plane with theta = 90 deg (2p = N): tan is unbounded, so the
             cleared form is 0 there for odd n by construction. Excluded.

Stdlib + numpy (SVD for the span). Usage: python3 eq51_probe.py <repo-root>
"""
import itertools
import json
import math
import sys
from pathlib import Path

import numpy as np

TOL = 1e-9          # on the cleared residual; see the margin report below
SING = 1e-12        # cos below this: the direct tan form is undefined

SURVIVORS = [(18, (1, 5, 8)), (24, (1, 7, 12)), (28, (1, 8, 13)), (28, (5, 9, 12))]
CONTROLS = [(4, (1, 2)), (12, (1, 3, 5))]   # both Coxeter-matched, from the 13


def load(root):
    runs = Path(root) / "runs"
    ce = json.load(open(runs / "coxeter_exponents_seed0.json"))["outputs"]["chains"]
    r4 = {(c["n_tetrahedra_to_close"], c["p"], c["q"]): c for c in
          json.load(open(runs / "corkscrew_seed0.json"))["outputs"]["tetrahedra_chain"]["r4"]["closed_chains"]}
    r6 = json.load(open(runs / "corkscrew6_seed0.json"))["outputs"]["chains"]["chains_using_all_three_planes"]
    out = {}
    for c in ce:
        key = (c["n"], tuple(c["turns"]))
        m = c["simplex_m"]
        if c["dimension"] == 4:
            src = r4[(c["n"], c["turns"][0], c["turns"][1])]
            shares = [src["r1_squared_share"], 1.0 - src["r1_squared_share"]]
        else:
            src = next(x for x in r6[str(m)]["listed"]
                       if (x["n"], x["p"], x["q"], x["r"]) == (c["n"], *c["turns"]))
            shares = src["radius_squared_shares"]
        out[key] = {"dimension": c["dimension"], "simplex_m": m, "n": c["n"],
                    "turns": tuple(c["turns"]), "coxeter": c["verdict"],
                    "edge_over_radius": src["edge_over_radius"], "shares": shares}
    return out


def span(shares, n, turns):
    """Numerical rank of the orbit's points. Each plane is one complex
    coordinate; a plane is two real ones."""
    planes = [math.sqrt(s) for s in shares]
    rows = []
    for k in range(n):
        row = []
        for r, p in zip(planes, turns):
            a = 2.0 * math.pi * p * k / n
            row += [r * math.cos(a), r * math.sin(a)]
        rows.append(row)
    s = np.linalg.svd(np.array(rows), compute_uv=False)
    return int((s > s[0] * 1e-9).sum())


def dihedral(edge_over_radius, n):
    c = 1.0 - edge_over_radius ** 2 / 2.0
    den = 1.0 + (n - 2) * c
    if abs(den) < 1e-12:
        return None, c
    cd = max(-1.0, min(1.0, c / den))
    return math.acos(cd), c


def evaluate(chain):
    n, turns = chain["n"], chain["turns"]
    nv = chain["simplex_m"] + 1          # simplex vertex count
    d, c = dihedral(chain["edge_over_radius"], nv)
    sp = span(chain["shares"], n, turns)
    rec = {"n": n, "turns": list(turns), "simplex_vertices_n": nv,
           "coxeter": chain["coxeter"], "edge_over_radius": round(chain["edge_over_radius"], 12),
           "pairwise_cosine": round(c, 12), "span": sp,
           "setting_ok": nv == sp, "planes": []}
    if d is None:
        rec["verdict"] = "UNDECIDED"
        rec["why"] = "dihedral undefined (denominator 0)"
        return rec
    rec["dihedral_deg"] = math.degrees(d)
    rec["w"] = 360.0 / math.degrees(d) if math.degrees(d) > 1e-12 else None
    sec_term = 1.0 + 1.0 / math.cos(d)
    rec["one_plus_sec"] = sec_term
    holds, margins = [], []
    for p in turns:
        th = math.pi * p / n
        n_th = nv * th
        sin_t, cos_t = math.sin(th), math.cos(th)
        sin_nt, cos_nt = math.sin(n_th), math.cos(n_th)
        cleared = math.cos(d) * sin_nt * cos_t - (1.0 + math.cos(d)) * sin_t * cos_nt
        direct = (None if abs(cos_t) < SING or abs(cos_nt) < SING
                  else math.tan(n_th) - sec_term * math.tan(th))
        vac = 2 * p == n
        row = {"turn": p, "theta_deg": 180.0 * p / n, "vacuous_theta_90": vac,
               "cleared_residual": cleared, "direct_tan_residual": direct,
               "holds": (not vac) and abs(cleared) < TOL}
        if not vac:
            holds.append(row["holds"])
            margins.append(abs(cleared))
        rec["planes"].append(row)
    rec["largest_abs_cleared"] = max((abs(x["cleared_residual"]) for x in rec["planes"]), default=None)
    rec["n_non_vacuous_planes"] = len(holds)
    rec["arithmetic"] = ("MATCH" if all(holds) else "NO_MATCH") if holds else "UNDECIDED"
    if not rec["setting_ok"]:
        rec["verdict"] = "UNDECIDED"
        rec["why"] = "premise fails: n=%d but the points span %d" % (nv, sp)
    elif not holds:
        rec["verdict"] = "UNDECIDED"
        rec["why"] = "no non-vacuous plane"
    else:
        rec["verdict"] = rec["arithmetic"]
        rec["why"] = "cleared residual vs tol"
    rec["smallest_nonholding_margin"] = min([m for m, h in zip(margins, holds) if not h], default=None)
    rec["largest_holding_margin"] = max([m for m, h in zip(margins, holds) if h], default=None)
    return rec


def main():
    root = sys.argv[1] if len(sys.argv) > 1 else "."
    chains = load(root)
    print("eq51_probe -- R5 eq 5.1, independent implementation")
    print("tolerance: |cleared residual| < %g ; direct tan form undefined where |cos| < %g" % (TOL, SING))
    print("rule: MATCH iff every non-vacuous plane holds AND the premise n == span holds")
    print()
    groups = [("SURVIVOR", SURVIVORS), ("CONTROL", CONTROLS)]
    for label, keys in groups:
        for k in keys:
            if k not in chains:
                print("%-8s %-18s MISSING from the logged run" % (label, str(k)))
                continue
            r = evaluate(chains[k])
            print("%-8s N=%-3d turns=%-14s n=%d span=%d setting_ok=%s coxeter=%s"
                  % (label, r["n"], str(r["turns"]), r["simplex_vertices_n"], r["span"],
                     r["setting_ok"], r["coxeter"]))
            if "dihedral_deg" in r:
                print("         edge/r=%.12f  c=%.12f  dihedral=%.6f deg  w=%.6f  (1+sec)=%.6f"
                      % (r["edge_over_radius"], r["pairwise_cosine"], r["dihedral_deg"],
                         r["w"] if r["w"] is not None else float("nan"), r["one_plus_sec"]))
            for p in r["planes"]:
                print("         turn %-2d theta=%8.3f deg  cleared=%+.6e  direct=%s%s"
                      % (p["turn"], p["theta_deg"], p["cleared_residual"],
                         "undefined" if p["direct_tan_residual"] is None
                         else "%+.6e" % p["direct_tan_residual"],
                         "   [VACUOUS theta=90]" if p["vacuous_theta_90"] else
                         ("   holds" if p["holds"] else "   does NOT hold")))
            print("         arithmetic=%s  FINAL=%s  (%s)"
                  % (r["arithmetic"], r["verdict"], r["why"]))
            print()
    print("--- separation check (verdict is not an artefact of the threshold) ---")
    hs, nh = [], []
    for k in SURVIVORS + CONTROLS:
        if k not in chains:
            continue
        r = evaluate(chains[k])
        if r.get("largest_holding_margin") is not None:
            hs.append(r["largest_holding_margin"])
        if r.get("smallest_nonholding_margin") is not None:
            nh.append(r["smallest_nonholding_margin"])
    print("largest |residual| among HOLDING planes : %s" % ("%.3e" % max(hs) if hs else "none"))
    print("smallest |residual| among FAILING planes : %s" % ("%.3e" % min(nh) if nh else "none"))
    if hs and nh:
        print("gap between the two classes: %.3e  (tol %g sits inside it)" % (min(nh) - max(hs), TOL))
    print()
    print("--- all 17 logged chains, same rule (supporting table) ---")
    for k, ch in chains.items():
        r = evaluate(ch)
        print("  N=%-3d turns=%-14s n=%d span=%d setting_ok=%-5s coxeter=%-8s -> %s"
              % (r["n"], str(r["turns"]), r["simplex_vertices_n"], r["span"],
                 r["setting_ok"], r["coxeter"], r["verdict"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())

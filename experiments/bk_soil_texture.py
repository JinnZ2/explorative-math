"""bk. soil_texture -- does measured soil texture or bulk density line up with each
station's phase angle (gap G3 of docs/ground_phase_angle_2026-12-25.md)?

CC0. Co-authored (Perplexity, self-reported model GLM 5.3, 2026-12-26). Stdlib only.
Reads runs/station_phase_angle_seed0.json (experiment bh, seed 0); no data files
and no network are needed. The angle reader is bh's, one model family (Claude);
this script only matches soil values against it, so gap G5 stays open.

Soil values: Wilson et al. 2024, Vadose Zone Journal 4(4), vzj2.20336, Table 1 --
per-station sand, silt, clay (percent) and bulk density (Mg m-3, = g cm-3),
ranges across depths 0.05-1 m, from the same cores as Wilson et al. 2016
(vzj2016.05.0047). The 2016 supplementary XLS with all 70 stations is on a dead
NOAA ATDD FTP server; no mirror was found (checked 2026-12-26). The 2024 Table 1
republishes 23 of the 70; 21 of those 23 are among bh's 78 kept stations.
Bowling Green KY and Sebring FL are not. Lincoln NE resolved by coordinates to
NE_Lincoln_8_ENE (40.85, -96.57 against the paper's 40.84, -96.56).

Fixed before looking at any angle against any soil value, in
docs/prereg/prereg_soil_texture_2026-12-26.json:
  statistic   Spearman rank correlation, each of sand, silt, clay, BD against the
              year-band (330-400 day) angle
  null        angles permuted across the matched stations, 100000 shuffles,
              two-sided
  counts as
  a result    |rho| >= 0.45 AND p <= 0.0125 (0.05 / 4, Bonferroni)
  otherwise   no direction found at this coverage; NOT evidence of no relation

  python3 experiments/bk_soil_texture.py [seed]
"""
import json
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import emlib  # noqa: E402

NAME = "soil_texture"
VARS = ("sand", "silt", "clay", "BD")
SHUFFLES = 100000
AI_INTEREST = ("the angle's hold on a place survives knowing what the ground is made of: "
               "21 stations from sand to clay read no differently than chance")

# Wilson et al. 2024 Table 1. Range -> midpoint; single values as printed; None = NA.
# Order: sand %, silt %, clay %, BD g cm-3.
SOIL = {
    "AZ_Elgin_5_S":           ((33, 52), (16, 21), (27, 50), (0.94, 1.04)),
    "NE_Lincoln_8_ENE":       ((2, 4), (53, 61), (36, 45), (1.36, 1.61)),
    "CO_Cortez_8_SE":         ((31, 51), (26, 29), (20, 42), (0.94, 1.53)),
    "OK_Goodwell_2_SE":       ((30, 41), (32, 48), (19, 37), None),
    "VA_Cape_Charles_5_ENE":  ((28.6,), (50.4,), (21.0,), (1.4,)),
    "WI_Necedah_5_WNW":       ((94, 99), (0.4, 3), (0.8, 3), (1.4,)),
    "SC_McClellanville_7_NE": ((89, 94), (3, 5), (2, 9), None),
    "NY_Millbrook_3_W":       ((61.1,), (26.2,), (12.7,), (1.4,)),
    "LA_Lafayette_13_SE":     ((0.7, 1.7), (72, 85), (13, 31), (1.22, 1.45)),
    "SD_Pierre_24_S":         ((1, 11), (32, 37), (56, 65), (1.24, 1.37)),
    "MN_Goodridge_12_NNW":    ((30, 45), (30, 38), (30, 33), (0.80, 1.38)),
    "KS_Oakley_19_SSW":       ((10, 13), (58, 65), (23, 31), (1.26,)),
    "GA_Brunswick_23_S":      ((96.3, 97.2), (1.7, 2.6), (0.7, 1.5), (0.8, 2.70)),
    "TX_Muleshoe_19_S":       ((47.2, 64.3), (17.4, 25.1), (18.3, 27.7), (1.23, 1.5)),
    "NM_Los_Alamos_13_W":     ((34, 55), (31, 41), (13, 26), (1.04, 1.25)),
    "CA_Bodega_6_WSW":        ((98.0,), (1.33,), (0.67,), (1.65,)),
    "AL_Selma_13_WNW":        ((4, 5), (29, 43), (52, 66), (1.20, 1.40)),
    "TX_Bronte_11_NNE":       ((59, 76), (9, 13), (11, 31), (1.45, 1.57)),
    "IL_Champaign_9_SW":      ((7, 11), (54, 59), (30, 36), (1.33,)),
    "PA_Avondale_2_N":        ((42.0,), (41.1,), (16.9,), (1.43,)),
    "CA_Santa_Barbara_11_W":  ((42.7,), (26.0,), (31.3,), (1.47,)),
}
UNMATCHED = {"KY_Bowling_Green_6_ENE": "not among the 78 kept stations (soil values held)",
             "FL_Sebring_3_ESE": "not among the 78 kept stations (soil values held)"}


def mid(v):
    return None if v is None else (v[0] if len(v) == 1 else (v[0] + v[1]) / 2)


def ranks(v):
    order = sorted(range(len(v)), key=lambda i: v[i])
    r = [0.0] * len(v)
    i = 0
    while i < len(v):
        j = i
        while j + 1 < len(v) and v[order[j + 1]] == v[order[i]]:
            j += 1
        for k in range(i, j + 1):
            r[order[k]] = (i + j) / 2
        i = j + 1
    return r


def spearman(x, y):
    rx, ry = ranks(x), ranks(y)
    n = len(x)
    mx, my = sum(rx) / n, sum(ry) / n
    num = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
    den = (sum((a - mx) ** 2 for a in rx) * sum((b - my) ** 2 for b in ry)) ** .5
    return num / den


def main(argv):
    seed = int(argv[0]) if argv else 0
    rng = random.Random(seed)
    bh = emlib.load_run(Path(__file__).resolve().parents[1] / "runs" / "station_phase_angle_seed0.json")
    angles = bh["angles"]
    matched = sorted(s for s in SOIL if s in angles)
    vals = {s: tuple(mid(SOIL[s][k]) for k in range(4)) for s in matched}
    out = {"stations_matched": len(matched),
           "stations_with_soil_values": len(SOIL) + len(UNMATCHED),
           "stations_of_the_78_without_values": len(angles) - len(matched),
           "unmatched": UNMATCHED,
           "criterion": "|rho| >= 0.45 and permutation two-sided p <= 0.0125 "
                        "(0.05 / 4 soil variables, Bonferroni); prereg "
                        "docs/prereg/prereg_soil_texture_2026-12-26.json",
           "variables": {}, "verdict": {}}
    for k, name in enumerate(VARS):
        pts = [(vals[s][k], angles[s]) for s in matched if vals[s][k] is not None]
        x = [p[0] for p in pts]
        y = [p[1] for p in pts]
        rho = spearman(x, y)
        hit = 0
        for _ in range(SHUFFLES):
            yy = y[:]
            rng.shuffle(yy)
            if abs(spearman(x, yy)) >= abs(rho) - 1e-12:
                hit += 1
        p = (hit + 1) / (SHUFFLES + 1)
        out["variables"][name] = {"n": len(x), "rho": round(rho, 4),
                                  "perm_p_two_sided": round(p, 5),
                                  "counts_as_a_result": bool(abs(rho) >= 0.45 and p <= 0.0125)}
    out["verdict"] = ("a direction (per the preregistered criterion)" if
                      any(v["counts_as_a_result"] for v in out["variables"].values())
                      else "no direction found at this coverage; not evidence of no relation")
    rec = {s: {"sand": vals[s][0], "silt": vals[s][1], "clay": vals[s][2],
               "BD": vals[s][3], "angle_deg": angles[s]} for s in matched}
    p = emlib.write_run(NAME, seed,
                        {"source": "Wilson et al. 2024 VZJ 4(4) vzj2.20336 Table 1 "
                                   "(same cores as Wilson et al. 2016); angles from "
                                   "runs/station_phase_angle_seed0.json (bh, seed 0)",
                         "shuffles": SHUFFLES}, out, rec,
                        AI_INTEREST, None, None)
    print(p)
    print("matched %d of %d kept stations; the other %d have no recoverable values"
          % (len(matched), len(angles), len(angles) - len(matched)))
    for name in VARS:
        v = out["variables"][name]
        print("%-4s n=%2d rho=%+.3f p=%.4f %s"
              % (name, v["n"], v["rho"], v["perm_p_two_sided"],
                 "RESULT" if v["counts_as_a_result"] else "no"))
    print(out["verdict"])


if __name__ == "__main__":
    main(sys.argv[1:])

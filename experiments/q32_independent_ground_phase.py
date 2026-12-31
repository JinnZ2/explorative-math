#!/usr/bin/env python3
"""
Q32 independent verification of ground-phase angle on NOAA USCRN daily01 (2014-2023).

Written from scratch solely from the prose definition in
docs/ground_phase_angle_2026-12-25.md and NOAA USCRN HEADERS.txt, without
opening toolkit/uscrn.py, toolkit/spectrum.py, or any prior ground-phase script.

Authoring agent: Perplexity (Repository Manager Teammate)
Model: Gemini 4 Neon (self-report)
License: CC0 (co-authored)
"""

import argparse
import cmath
import glob
import json
import math
import os
import statistics
from datetime import date, timedelta

BANDS = [
    ("330-400d", 330.0, 400.0),
    ("90-190d", 90.0, 190.0),
    ("40-90d", 40.0, 90.0),
    ("20-40d", 20.0, 40.0),
]

MISSING_THRESHOLD = -9000.0
MIN_RUN_DAYS = 4 * 365  # 1460 days (4 years)


def build_calendar(start_year=2014, end_year=2023):
    d0 = date(start_year, 1, 1)
    d1 = date(end_year, 12, 31)
    return [(d0 + timedelta(days=i)).strftime("%Y%m%d") for i in range((d1 - d0).days + 1)]


def load_uscrn_daily(data_dir):
    """Load (SOIL_TEMP_20_DAILY, SOIL_TEMP_100_DAILY) per station from CRND0103-*.txt."""
    files = sorted(glob.glob(os.path.join(data_dir, "CRND0103-*.txt")))
    stations = {}
    for fp in files:
        base = os.path.basename(fp)
        parts = base[:-4].split("-", 2)
        if len(parts) < 3:
            continue
        st = parts[2]
        recs = stations.setdefault(st, {})
        with open(fp, "r", encoding="utf-8", errors="replace") as fh:
            for line in fh:
                cols = line.split()
                if len(cols) < 28:
                    continue
                t20 = float(cols[25])
                t100 = float(cols[27])
                if t20 > MISSING_THRESHOLD and t100 > MISSING_THRESHOLD:
                    recs[cols[1]] = (t20, t100)
    return stations


def longest_unbroken_run(recs, cal, max_gap_days=9):
    """
    Find longest run of valid (20 cm, 100 cm) days bridging short missing-day
    gaps up to max_gap_days via linear interpolation.
    Returns (xs, ys, n_days, n_interp_days) or None if < MIN_RUN_DAYS.
    """
    valid_idx = [i for i, d in enumerate(cal) if d in recs]
    if len(valid_idx) < MIN_RUN_DAYS:
        return None
    best = (0, 0)
    s = 0
    for k in range(1, len(valid_idx)):
        if valid_idx[k] - valid_idx[k - 1] - 1 > max_gap_days:
            span = valid_idx[k - 1] - valid_idx[s] + 1
            if span > best[1] - best[0]:
                best = (valid_idx[s], valid_idx[k - 1] + 1)
            s = k
    span = valid_idx[-1] - valid_idx[s] + 1
    if span > best[1] - best[0]:
        best = (valid_idx[s], valid_idx[-1] + 1)
    i0, i1 = best
    n = i1 - i0
    if n < MIN_RUN_DAYS:
        return None
    xs = [None] * n
    ys = [None] * n
    n_interp = 0
    for i in range(i0, i1):
        d = cal[i]
        if d in recs:
            xs[i - i0], ys[i - i0] = recs[d]
    last = 0
    for i in range(1, n):
        if xs[i] is not None:
            if i > last + 1:
                g = i - last
                n_interp += g - 1
                for j in range(1, g):
                    frac = j / g
                    xs[last + j] = xs[last] + frac * (xs[i] - xs[last])
                    ys[last + j] = ys[last] + frac * (ys[i] - ys[last])
            last = i
    return xs, ys, n, n_interp


def band_transfer_angles(xs, ys, window="hann"):
    """
    Exact-length DFT cross-spectral transfer function H(f) = sum(Y * conj(X)) / sum(|X|^2)
    over each period band. With r = exp(-a - i b):
      a = -ln(|H|),  b = -arg(H),  angle = atan2(b, a) in degrees.
    """
    n = len(xs)
    mx = sum(xs) / n
    my = sum(ys) / n
    if window == "hann":
        w = [0.5 * (1.0 - math.cos(2.0 * math.pi * i / (n - 1))) for i in range(n)]
    elif window == "rect":
        w = [1.0] * n
    else:
        raise ValueError(f"Unknown window: {window}")

    xw = [(xs[i] - mx) * w[i] for i in range(n)]
    yw = [(ys[i] - my) * w[i] for i in range(n)]

    angles = []
    cohs = []
    for _label, p_lo, p_hi in BANDS:
        k_lo = max(1, math.ceil(n / p_hi))
        k_hi = math.floor(n / p_lo)
        sxy = 0.0j
        sxx = 0.0
        syy = 0.0
        for k in range(k_lo, k_hi + 1):
            ang = -2.0 * math.pi * k / n
            c = math.cos(ang)
            s = math.sin(ang)
            wr, wi = 1.0, 0.0
            xr = xi = yr = yi = 0.0
            for i in range(n):
                xv = xw[i]
                yv = yw[i]
                xr += xv * wr
                xi += xv * wi
                yr += yv * wr
                yi += yv * wi
                nwr = wr * c - wi * s
                wi = wr * s + wi * c
                wr = nwr
            sxy += complex(yr, yi) * complex(xr, -xi)
            sxx += xr * xr + xi * xi
            syy += yr * yr + yi * yi
        h = sxy / sxx
        a = -math.log(abs(h))
        b = -cmath.phase(h)
        angles.append(math.degrees(math.atan2(b, a)))
        cohs.append(abs(sxy) / math.sqrt(sxx * syy))
    return angles, cohs


def parse_logged_angles(log_path):
    """Parse 78 station 4-band angles from docs/raw_logs_2026-12-24/lean_all_results.txt."""
    logged = {}
    with open(log_path, "r", encoding="utf-8") as fh:
        for line in fh:
            toks = line.strip().split()
            if len(toks) >= 5 and len(toks[0]) > 5 and toks[0][2] == "_":
                try:
                    logged[toks[0]] = [float(toks[i]) for i in range(1, 5)]
                except ValueError:
                    pass
    return logged


def main():
    ap = argparse.ArgumentParser(description="Q32 independent ground-phase verification")
    ap.add_argument("--data", required=True, help="Directory with CRND0103-*.txt files")
    ap.add_argument("--ref-log", default="docs/raw_logs_2026-12-24/lean_all_results.txt")
    ap.add_argument("--max-gap", type=int, default=9)
    ap.add_argument("--out-json", default="")
    args = ap.parse_args()

    cal = build_calendar(2014, 2023)
    stations = load_uscrn_daily(args.data)
    logged = parse_logged_angles(args.ref_log) if os.path.exists(args.ref_log) else {}

    kept = {}
    for st, recs in sorted(stations.items()):
        run = longest_unbroken_run(recs, cal, max_gap_days=args.max_gap)
        if run is None:
            continue
        xs, ys, n_days, n_interp = run
        ang, coh = band_transfer_angles(xs, ys, window="hann")
        is_steady = (max(ang) - min(ang)) <= 4.0
        is_near45 = is_steady and all(abs(v - 45.0) <= 3.0 for v in ang)
        kept[st] = {
            "years": round(n_days / 365.25, 2),
            "days": n_days,
            "interp_days": n_interp,
            "angles_deg": [round(v, 4) for v in ang],
            "coherence": [round(v, 4) for v in coh],
            "median_deg": round(statistics.median(ang), 4),
            "steady": is_steady,
            "near_45": is_near45,
        }
        if st in logged:
            kept[st]["logged_deg"] = logged[st]
            kept[st]["diff_deg"] = [round(ang[i] - logged[st][i], 4) for i in range(4)]

    band_medians = [
        round(statistics.median(v["angles_deg"][i] for v in kept.values()), 2)
        for i in range(4)
    ]
    coh_medians = [
        round(statistics.median(v["coherence"][i] for v in kept.values()), 3)
        for i in range(4)
    ]
    steady_count = sum(1 for v in kept.values() if v["steady"])
    near45_count = sum(1 for v in kept.values() if v["near_45"])

    common = sorted(set(kept) & set(logged))
    max_abs_diff = [
        round(max(abs(kept[st]["diff_deg"][i]) for st in common), 4)
        for i in range(4)
    ] if common else []
    med_abs_diff = [
        round(statistics.median(abs(kept[st]["diff_deg"][i]) for st in common), 4)
        for i in range(4)
    ] if common else []

    summary = {
        "total_station_names_in_dir": len(stations),
        "stations_with_any_20_100": sum(1 for r in stations.values() if r),
        "max_gap_days": args.max_gap,
        "kept_count": len(kept),
        "steady_count": steady_count,
        "near_45_count": near45_count,
        "band_medians_deg": band_medians,
        "coherence_medians": coh_medians,
        "compared_to_logged_count": len(common),
        "median_abs_diff_deg": med_abs_diff,
        "max_abs_diff_deg": max_abs_diff,
        "stations": kept,
    }

    print(f"Kept: {len(kept)} | Steady: {steady_count} | Near 45: {near45_count}")
    print(f"Band medians (deg):  {band_medians}")
    print(f"Coherence medians:   {coh_medians}")
    if common:
        print(f"Compared ({len(common)}): median |diff|={med_abs_diff} deg, max |diff|={max_abs_diff} deg")

    if args.out_json:
        with open(args.out_json, "w", encoding="utf-8") as fh:
            json.dump(summary, fh, indent=2)


if __name__ == "__main__":
    main()

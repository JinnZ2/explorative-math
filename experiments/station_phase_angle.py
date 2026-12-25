"""bh. station_phase_angle -- the angle of the temperature wave between 20 and 100 cm at
every NOAA U.S. Climate Reference Network station, 2014-2023.

CC0. Co-authored (Claude, 2026-12-25). Stdlib only. Observer slot human_interest null.
The data files are NOT in this repo and this script does not fetch them; the commands
are in docs/ground_phase_angle_2026-12-25.md.

angle = arg(propagation constant) = atan2(phase lag, attenuation); toolkit/uscrn.py.
45 is the REFERENCE (uniform ground, diffusion only), not a target.

Fixed before the first reading (2026-12-24):
  kept     longest run with no gap over 10 days, at least 4 years, 95% of its days there
  steady   the angles at four bands of periods within 4 degrees of each other
  near 45  steady, and all four within 3 degrees of 45
Control beside every station: the same reader on a CONSTRUCTED uniform ground (true
angle 45) driven by that station's own 20 cm series, rounded to 0.1 C like the files.

Then, on the stations kept:
  luck       steady places when each band's angles are dealt to random stations
  halves     first half of the years against the second half
  power      slope of |propagation constant| with frequency, x 90 degrees
             (the two agree for a propagation constant (i w)^p)
  relation   ln(amplitude ratio) per half turn of lag: pi / tan(angle); pi at 45
  towns      two stations in one town, separate sensors, against strangers
  moisture   mean soil moisture, and 100 cm against 20 cm, against the angle (ranks)
  eight      attenuation and lag at eight narrower bands, year down to 10 days.
             Added in this port, AFTER the first result was seen: how many places are
             still within 4 degrees when read at the first six, and at all eight

  python3 experiments/station_phase_angle.py --data DIR [seed] [--small]

--small: ten named stations (100 files), own run file, luck / halves over those only.
"""
import math
import random
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import emlib  # noqa: E402
from toolkit import spectrum as S  # noqa: E402
from toolkit import uscrn as U  # noqa: E402

NAME = "station_phase_angle"
SMALL = ("AK_Kenai_29_ENE", "GA_Newton_11_SW", "GA_Newton_8_W", "IL_Shabbona_5_NNE",
         "KS_Oakley_19_SSW", "MN_Goodridge_12_NNW", "OR_Corvallis_10_SSW",
         "VA_Cape_Charles_5_ENE", "WI_Necedah_5_WNW", "WA_Darrington_21_NNE")
EIGHT = ((330, 400), (90, 190), (60, 90), (40, 60), (28, 40), (20, 28), (14, 20), (10, 14))
AI_INTEREST = ("places that keep one angle at every period from a year to three weeks; and the "
               "Newton GA pair, two stations in one town, 5.5 degrees apart")


def spread(v):
    return max(v) - min(v)


def is_steady(angles):
    return spread(angles) <= U.STEADY_DEG


def is_near_45(angles):
    return is_steady(angles) and all(abs(a - 45) <= U.NEAR_45_DEG for a in angles)


def read_one(folder, name):
    rows = U.read_station(folder, name)
    x, y, why = U.long_run(rows)
    if x is None:
        return None, why
    b = U.read_bands(x, y)
    n = len(x)
    k = max(b[0]["phase_lag"], .02)
    cut = n // 10
    made = U.made_up_ground(x, k)
    made_angles = [None if q is None else q["angle"] for q in U.read_bands(x[cut:], made[cut:])]
    out = {"years": n / U.YEAR, "days": n, "angle": [q["angle"] for q in b],
           "coherence": [q["coherence"] for q in b], "phase_lag_year": b[0]["phase_lag"],
           "uniform_ground_reads": made_angles, "swing_20cm": spread(x),
           "halves": None, "power_angle": None, "uniform_ground_power": None,
           "moisture_20_50_100": None}
    if n >= 2190:
        h = n // 2
        out["halves"] = [statistics.fmean(q["angle"] for q in U.read_bands(x[i:i + h], y[i:i + h])[1:])
                         for i in (0, h)]
        out["power_angle"] = U.power_angle(x, y)
        out["uniform_ground_power"] = U.power_angle(x, U.made_up_ground(x, .2))
    wet = [[r[2][j] for r in rows if r[2][j] is not None] for j in (2, 3, 4)]
    if min(map(len, wet)) > 500:
        out["moisture_20_50_100"] = [statistics.fmean(w) for w in wet]
    e = U.read_bands(x, y, EIGHT)
    out["eight_bands"] = {k: [q[k] for q in e] for k in ("attenuation", "phase_lag", "angle", "coherence")}
    return out, ""


def town(name):
    parts = name.split("_")
    cut = next(i for i, c in enumerate(parts[1:], 1) if c.isdigit())
    return "_".join(parts[:cut])


def drawn_again(v, rng, draws):
    m = [statistics.median(rng.choices(v, k=len(v))) for _ in range(draws)]
    return [S.percentile(m, 5), S.percentile(m, 95)]


def against(v, w, rng, draws):
    """Rank correlation and the share of random dealings at least as strong."""
    a, b = S.ranks(v), S.ranks(w)
    c = S.correlation(a, b)
    hits = 0
    for _ in range(draws):
        rng.shuffle(a)
        hits += abs(S.correlation(a, b)) >= abs(c)
    return {"places": len(v), "rank_correlation": c, "as_strong_by_luck": hits / draws}


def summarise(kept, seed, draws=2000):
    rng = random.Random(seed)
    names = sorted(kept)
    A = [kept[k]["angle"] for k in names]
    cols = list(zip(*A))
    steady = [is_steady(a) for a in A]
    mean = {k: statistics.fmean(kept[k]["angle"]) for k in names}
    dealt = []
    for _ in range(draws):
        deck = [rng.sample(c, len(c)) for c in cols]
        dealt.append(sum(is_steady(r) for r in zip(*deck)))
    made = [[a for a in (kept[k]["uniform_ground_reads"][j] for k in names) if a is not None]
            for j in range(4)]
    out = {"kept": len(names), "steady": sum(steady), "near_45": sum(map(is_near_45, A)),
           "steady_dealt_at_random": {"mean": statistics.fmean(dealt), "most": max(dealt),
                                      "draws": draws},
           "middle_angle_by_band": [statistics.median(c) for c in cols],
           "middle_angle_drawn_again_5_95": [drawn_again(c, rng, draws) for c in cols],
           "uniform_ground_middle_by_band": [statistics.median(m) if m else None for m in made],
           "uniform_ground_stations_read_by_band": [len(m) for m in made],
           "below_45_at_all_four": sum(all(a < 45 for a in r) for r in A),
           "above_45_at_all_four": sum(all(a > 45 for a in r) for r in A)}
    fine = [kept[k]["eight_bands"]["angle"] for k in names]
    out["narrower_bands"] = {"bands_days": [list(b) for b in EIGHT]}
    for m in (6, 8):
        cut = [f[:m] for f in fine]
        c = list(zip(*cut))
        dealt = [sum(is_steady(r) for r in zip(*[rng.sample(v, len(v)) for v in c])) for _ in range(draws)]
        still = [k for k, f in zip(names, cut) if is_steady(f)]
        out["narrower_bands"][f"first_{m}"] = {
            "within_4_deg": len(still), "of_the_steady": sum(is_steady(kept[k]["angle"]) for k in still),
            "dealt_at_random_mean": statistics.fmean(dealt), "dealt_most": max(dealt), "names": still}
    for label, want in (("steady", True), ("others", False)):
        q = [k for k, s in zip(names, steady) if s is want and kept[k]["halves"]]
        if len(q) < 3:
            out["halves_" + label] = out["power_" + label] = None
            continue
        h = [kept[k]["halves"] for k in q]
        out["halves_" + label] = {
            "places": len(q), "correlation": S.correlation([a for a, _ in h], [b for _, b in h]),
            "middle_difference": statistics.median(abs(a - b) for a, b in h),
            "spread_of_places_sd": statistics.pstdev([v for r in h for v in r])}
        p = [kept[k]["power_angle"] for k in q]
        m = [mean[k] for k in q]
        out["power_" + label] = {"places": len(q), "correlation": S.correlation(m, p),
                                 "middle_angle": statistics.median(m),
                                 "middle_from_power": statistics.median(p),
                                 "middle_gap": statistics.median(abs(a - b) for a, b in zip(m, p))}
    per_half = [math.pi / math.tan(math.radians(a[0])) for a in A]
    all_four = [statistics.median(math.pi / math.tan(math.radians(v)) for v in a) for a in A]
    out["ln_amplitude_ratio_per_half_turn"] = {
        "reference": math.pi,
        "year": {"middle": statistics.median(per_half), "drawn_again_5_95": drawn_again(per_half, rng, draws)},
        "all_four_bands": {"middle": statistics.median(all_four),
                           "drawn_again_5_95": drawn_again(all_four, rng, draws)}}
    towns = {}
    for k in names:
        towns.setdefault(town(k), []).append(k)
    pairs = [v for v in towns.values() if len(v) == 2]
    out["towns"] = None
    if pairs:
        d = [abs(mean[a] - mean[b]) for a, b in pairs]
        allm = list(mean.values())
        stranger = [statistics.median(abs(a - b) for a, b in zip(s[::2], s[1::2]))
                    for s in (rng.sample(allm, 2 * len(d)) for _ in range(5 * draws))] \
            if len(allm) >= 2 * len(d) else []
        mid = statistics.median(d)
        out["towns"] = {"pairs": [{"stations": v, "angles": [mean[v[0]], mean[v[1]]], "apart": x}
                                  for v, x in zip(pairs, d)],
                        "middle_apart": mid,
                        "strangers_middle_apart": statistics.median(stranger) if stranger else None,
                        "strangers_this_close": sum(s <= mid for s in stranger) / len(stranger)
                        if stranger else None}
    wet = [k for k in names if kept[k]["moisture_20_50_100"]]
    out["moisture"] = None
    if len(wet) >= 8:
        M = [kept[k]["moisture_20_50_100"] for k in wet]
        L = [mean[k] for k in wet]
        out["moisture"] = {
            "wetter_below_100_against_20": against([math.log(m[2] / m[0]) for m in M], L, rng, draws),
            "wetter_below_100_against_50": against([math.log(m[2] / m[1]) for m in M], L, rng, draws),
            "plain_moisture": against([statistics.fmean(m) for m in M], L, rng, draws)}
    return out


def run(folder, seed=0, small=False):
    names = [n for n in SMALL] if small else U.station_names(folder)
    if not names:
        raise U.NoData(f"no CRND0103-2020-*.txt files in {folder}; see "
                       "docs/ground_phase_angle_2026-12-25.md, 'Fetch the data'")
    kept, left = {}, {}
    for n in names:
        r, why = read_one(folder, n)
        if r is None:
            left[n] = why
        else:
            kept[n] = r
    if not kept:
        raise U.NoData(f"no station in {folder} has 4 unbroken years; are all ten years there?")
    reasons = {}
    for w in left.values():
        reasons[w] = reasons.get(w, 0) + 1
    return {"bound": {"years": [U.FIRST, U.LAST], "depths_cm": [20, 100],
                      "bands_days": [list(b) for b in U.BANDS], "power_bands_days": [list(b) for b in U.POWER_BANDS],
                      "steady_within_deg": U.STEADY_DEG, "near_45_within_deg": U.NEAR_45_DEG,
                      "sampling": "every station with a 2020 file; none drawn" if not small else "ten named stations"},
            "stations_looked_at": len(names), "left_out": reasons, "left_out_names": left,
            "summary": summarise(kept, seed), "stations": kept}


def main(argv):
    small = "--small" in argv
    argv = [a for a in argv if a != "--small"]
    if "--data" not in argv or argv.index("--data") + 1 >= len(argv):
        raise SystemExit("usage: station_phase_angle.py --data DIR [seed] [--small]")
    i = argv.index("--data")
    folder = argv[i + 1]
    rest = argv[:i] + argv[i + 2:]
    seed = int(rest[0]) if rest else 0
    try:
        out = run(folder, seed, small)
    except U.NoData as e:
        raise SystemExit(str(e))
    names = sorted(out["stations"])
    sym = ["n" if is_near_45(out["stations"][k]["angle"]) else
           "s" if is_steady(out["stations"][k]["angle"]) else "." for k in names]
    comp = emlib.compressibility(sym, "stations by name: n steady near 45, s steady elsewhere, . other")
    p = emlib.write_run(NAME + ("_small" if small else ""), seed,
                        {"source": "NOAA USCRN daily01, CRND0103, 2014-2023, fetched 2026-12-25; not in this repo",
                         "small": small}, out,
                        {k: statistics.fmean(out["stations"][k]["angle"]) for k in names},
                        None if small else AI_INTEREST, comp, None)
    s = out["summary"]
    print(p)
    print("%d stations, %d kept; left out %s" % (out["stations_looked_at"], s["kept"], out["left_out"]))
    print("steady %d, near 45 %d; dealt at random %.1f (most %d)"
          % (s["steady"], s["near_45"], s["steady_dealt_at_random"]["mean"], s["steady_dealt_at_random"]["most"]))
    for m in (6, 8):
        q = s["narrower_bands"][f"first_{m}"]
        print("within 4 degrees at %d narrower bands: %d (%d of them steady), dealt at random %.1f, most %d"
              % (m, q["within_4_deg"], q["of_the_steady"], q["dealt_at_random_mean"], q["dealt_most"]))
    print("middle angle", " ".join("%.1f" % a for a in s["middle_angle_by_band"]))
    for k in ("halves_steady", "halves_others", "power_steady", "power_others",
              "ln_amplitude_ratio_per_half_turn", "towns", "moisture"):
        print(k, s[k])


if __name__ == "__main__":
    main(sys.argv[1:])

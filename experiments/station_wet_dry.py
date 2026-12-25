"""bi. station_wet_dry -- does a place's angle move between wet and dry?
Temperature wave from 20 to 100 cm, periods 21 to 64 days, NOAA USCRN 2014-2023.

CC0. Co-authored (Claude, 2026-12-25). Stdlib only. human_interest null. Data not in
this repo; commands in docs/ground_phase_angle_2026-12-25.md.

Fixed before the first reading (2026-12-24):
  windows   128 days, one every 32, straight-line-and-bend taken off, Hann window
  thawed    20 cm never under 1 C in the window; 95% of days present
  split     in each of 12 season slots, years ordered by their mean moisture at 20, 50
            and 100 cm; wetter half against drier half, so summer never meets autumn
  moves     |wet minus dry| larger than in 95 of 100 random splits of the same windows
Control: a CONSTRUCTED uniform ground fed the same 20 cm series.

Added in this port, AFTER the first result was seen, so labelled apart: a second kind of
luck. A wet year stays wet through many overlapping windows, so dealing windows one by
one makes luck look smaller than it is. `whole_years`: each year gets one random number
used in every slot, and the split follows it.

  python3 experiments/station_wet_dry.py --data DIR [seed] [--small]
"""
import cmath
import math
import random
import statistics
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import emlib  # noqa: E402
from toolkit import spectrum as S  # noqa: E402
from toolkit import uscrn as U  # noqa: E402
from experiments import station_phase_angle as SP  # noqa: E402

NAME = "station_wet_dry"
N = 128
BINS = range(2, 7)
HANN = S.hann(N)
WAVES = [[cmath.exp(-2j * math.pi * k * i / N) * HANN[i] for i in range(N)] for k in BINS]


def _basis():
    x = [-1 + 2 * i / (N - 1) for i in range(N)]
    out = []
    for p in ([1.0] * N, x, [a * a for a in x]):
        for q in out:
            c = sum(a * b for a, b in zip(p, q))
            p = [a - c * b for a, b in zip(p, q)]
        m = math.sqrt(sum(a * a for a in p))
        out.append([a / m for a in p])
    return out


BASIS = _basis()


def bins(series):
    """Fourier bins 2..6 of one window, parabola removed, Hann window."""
    for q in BASIS:
        c = sum(a * b for a, b in zip(series, q))
        series = [a - c * b for a, b in zip(series, q)]
    return [sum(a * w for a, w in zip(series, ws)) for ws in WAVES]


def windows(rows, phase_lag_year):
    """[(season slot, mean moisture, cross spectrum real, cross spectrum made-up,
    power of the upper series, year)] for every window that qualifies."""
    t0, end = rows[0][0], rows[-1][0] + 1
    n = end - t0
    both = [(r[0], r[1][2], r[1][4]) for r in rows if r[1][2] is not None and r[1][4] is not None]
    if len(both) < 1000:
        return []
    present = [0] * n
    for d, _, _ in both:
        present[d - t0] = 1
    days = [b[0] for b in both]
    up = U.fill(days, [b[1] for b in both], t0, end)
    low = U.fill(days, [b[2] for b in both], t0, end)
    made = U.made_up_ground(up, max(.15, 1 / min(1 / phase_lag_year, 7)))
    wet = {r[0] - t0: r[2][2:5] for r in rows}
    out = []
    for y in range(U.FIRST, U.LAST + 1):
        for s in range(12):                     # slot s starts on day 1 + 32 s of the year
            a = date(y, 1, 1).toordinal() - t0 + 32 * s
            if a < 0 or a + N > n or sum(present[a:a + N]) < .95 * N or min(up[a:a + N]) < 1:
                continue
            m = [[wet[i][j] for i in range(a, a + N) if i in wet and wet[i][j] is not None]
                 for j in range(3)]
            if sum(map(len, m)) < .8 * 3 * N or not any(m):
                continue
            f, g, h = (bins(v[a:a + N]) for v in (up, low, made))
            out.append((s, statistics.fmean(statistics.fmean(v) for v in m if v),
                        sum(q * p.conjugate() for p, q in zip(f, g)),
                        sum(q * p.conjugate() for p, q in zip(f, h)),
                        sum(abs(p) ** 2 for p in f), y))
    return out


def reading(ws, which):
    r = sum(w[which] for w in ws) / sum(w[4] for w in ws)
    return U.angle(-math.log(abs(r)), -cmath.phase(r))


def split(ws, keys):
    """Drier half and wetter half inside each season slot with 4 windows or more."""
    dry, wet = [], []
    for s in sorted({w[0] for w in ws}):
        i = sorted((k, j) for j, (w, k) in enumerate(zip(ws, keys)) if w[0] == s)
        if len(i) < 4:
            continue
        h = len(i) // 2
        dry += [ws[j] for _, j in i[:h]]
        wet += [ws[j] for _, j in i[-h:]]
    return dry, wet


def luck(ws, rng, draws, whole_years=False):
    """Wet minus dry when the halves are dealt at random, `draws` times."""
    slots = {}
    for w in ws:
        slots.setdefault(w[0], []).append(w)
    slots = [v for v in slots.values() if len(v) >= 4]
    years = sorted({w[5] for w in ws})
    out = []
    for _ in range(draws):
        if whole_years:
            key = {y: rng.random() for y in years}
        c0 = c1 = 0j
        p0 = p1 = 0.0
        for v in slots:
            if whole_years:
                v.sort(key=lambda w: key[w[5]])
            else:
                rng.shuffle(v)
            h = len(v) // 2
            for w in v[:h]:
                c0 += w[2]
                p0 += w[4]
            for w in v[-h:]:
                c1 += w[2]
                p1 += w[4]
        a, b = c0 / p0, c1 / p1
        out.append(U.angle(-math.log(abs(b)), -cmath.phase(b))
                   - U.angle(-math.log(abs(a)), -cmath.phase(a)))
    return out


def one(rows, phase_lag_year, rng, draws=2000):
    ws = windows(rows, phase_lag_year)
    if len(ws) < 16:
        return None
    dry, wet = split(ws, [w[1] for w in ws])
    if len(dry) + len(wet) < 16:
        return None
    a, b = reading(wet, 2), reading(dry, 2)
    c, d = reading(wet, 3), reading(dry, 3)
    dealt = luck(ws, rng, draws)
    lim = S.percentile([abs(v) for v in dealt], 95)
    by_year = S.percentile([abs(v) for v in luck(ws, rng, draws, True)], 95)
    return {"wet": a, "dry": b, "wet_minus_dry": a - b, "luck_allows": lim,
            "luck_sd": statistics.pstdev(dealt), "moves": abs(a - b) > lim,
            "luck_allows_whole_years": by_year, "moves_whole_years": abs(a - b) > by_year,
            "uniform_ground_wet_minus_dry": c - d, "uniform_ground_reads": (c + d) / 2,
            "moisture_wet": statistics.fmean(w[1] for w in wet),
            "moisture_dry": statistics.fmean(w[1] for w in dry), "windows": len(dry) + len(wet)}


def at_least(k, n, p=.05):
    """Chance of k or more out of n when each has chance p (places taken as separate)."""
    return sum(math.comb(n, j) * p ** j * (1 - p) ** (n - j) for j in range(k, n + 1))


def run(folder, seed=0, small=False):
    names = list(SP.SMALL) if small else U.station_names(folder)
    if not names:
        raise U.NoData(f"no CRND0103-2020-*.txt files in {folder}")
    res = {}
    for n in names:
        rows = U.read_station(folder, n)
        x, y, why = U.long_run(rows)
        if x is None:
            continue
        q = one(rows, max(U.read_bands(x, y, U.BANDS[:1])[0]["phase_lag"], .02),
                random.Random(f"{seed} {n}"))
        if q:
            res[n] = q
    if not res:
        raise U.NoData(f"no station in {folder} has enough thawed wet and dry windows")
    v = list(res.values())
    diff = [r["wet_minus_dry"] for r in v]
    rng = random.Random(seed)
    mv = [r for r in v if r["moves"]]
    return {"bound": {"window_days": N, "every_days": 32, "periods_days": [N / 6, N / 2],
                      "random_splits": 2000, "sampling": "every qualifying window"},
            "summary": {
                "places": len(v), "moves": len(mv), "moves_expected_by_luck": .05 * len(v),
                "as_many_by_luck": at_least(len(mv), len(v)),
                "moves_whole_years": sum(r["moves_whole_years"] for r in v),
                "as_many_by_luck_whole_years": at_least(sum(r["moves_whole_years"] for r in v), len(v)),
                "wetter_toward_0": sum(d < 0 for d in diff), "wetter_toward_90": sum(d > 0 for d in diff),
                "movers_toward_0": sum(r["wet_minus_dry"] < 0 for r in mv),
                "movers_toward_90": sum(r["wet_minus_dry"] > 0 for r in mv),
                "middle_wet_minus_dry": statistics.median(diff),
                "middle_drawn_again_5_95": SP.drawn_again(diff, rng, 2000),
                "middle_size_of_change": statistics.median(map(abs, diff)),
                "smallest_change_luck_would_not_give_middle": statistics.median(r["luck_allows"] for r in v),
                "uniform_ground_reads_middle": statistics.median(r["uniform_ground_reads"] for r in v),
                "uniform_ground_largest_wet_minus_dry": max(abs(r["uniform_ground_wet_minus_dry"]) for r in v)},
            "stations": res}


def main(argv):
    small = "--small" in argv
    argv = [a for a in argv if a != "--small"]
    if "--data" not in argv or argv.index("--data") + 1 >= len(argv):
        raise SystemExit("usage: station_wet_dry.py --data DIR [seed] [--small]")
    i = argv.index("--data")
    folder, rest = argv[i + 1], argv[:i] + argv[i + 2:]
    seed = int(rest[0]) if rest else 0
    try:
        out = run(folder, seed, small)
    except U.NoData as e:
        raise SystemExit(str(e))
    st = out["stations"]
    sym = ["m" if r["moves"] else "." for r in st.values()]
    p = emlib.write_run(NAME + ("_small" if small else ""), seed,
                        {"source": "NOAA USCRN daily01, CRND0103, 2014-2023, fetched 2026-12-25; not in this repo",
                         "small": small}, out,
                        {k: [r["wet"], r["dry"]] for k, r in st.items()}, None,
                        emlib.compressibility(sym, "stations by name: m the angle moves, . it does not"), None)
    print(p)
    print(out["summary"])


if __name__ == "__main__":
    main(sys.argv[1:])

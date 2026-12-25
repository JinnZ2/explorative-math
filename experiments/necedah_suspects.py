"""bj. necedah_suspects -- one place whose yearly temperature wave loses height faster
than it runs late (attenuation / phase lag 1.26, uniform ground 1): which surroundings,
put in one at a time, give that number?

CC0. Co-authored (Claude, 2026-12-25). Stdlib only. human_interest null. Station
WI_Necedah_5_WNW, NOAA USCRN 2014-2023; data not in this repo, commands in
docs/ground_phase_angle_2026-12-25.md.

  A  attenuation / phase lag by depth pair and by year (harmonic fit: year, half year)
  B  suspects stepped by hand from the measured 20 cm temperature, ten side by side:
     freezing, drying with depth, water sinking or rising, wetter ground from 2-6 m
  C  uniform ground, carried heat, and a change of ground at some depth, each learned on
     2014-2018 and judged on 2019-2023, not shown to it
  D  what a wet floor would do to the angle at six periods, exact, no data

  python3 experiments/necedah_suspects.py --data DIR [--small]

--small: B with four suspects and 3 years; C from one start each; own run file.
The first stepping (2026-12-24) used too long a time step and blew up: VOID, no
numbers kept. `stability` below must stay under .5 and is checked before stepping.
"""
import cmath
import math
import statistics
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import emlib  # noqa: E402
from toolkit import spectrum as S  # noqa: E402
from toolkit import uscrn as U  # noqa: E402

NAME = "necedah_suspects"
STATION = "WI_Necedah_5_WNW"
SUSPECTS = [("uniform sand", {}), ("freezing, 5% water", {"ice": .05}),
            ("freezing, 10% water", {"ice": .10}),
            ("drier with depth, as its sensors say", {"dry": 1}),
            ("rain sinking .3 m a year", {"flow": .3}),
            ("water rising .3 m a year", {"flow": -.3}),
            ("wetter ground from 2 m down", {"floor": 2.}),
            ("wetter ground from 3 m down", {"floor": 3.}),
            ("wetter ground from 4 m down", {"floor": 4.}),
            ("wetter ground from 6 m down", {"floor": 6.})]
SMALL_SUSPECTS = (0, 5, 7, 9)
LEAF = 334000000.0          # J/m3, heat of freezing water


def harmonic(days, series, harmonics=2):
    """Complex yearly swing of each series: a cos + b sin -> a + i b."""
    w = [2 * math.pi * d / U.YEAR for d in days]
    cols = [[1.0] * len(w)]
    for k in range(1, harmonics + 1):
        cols += [[math.cos(k * v) for v in w], [math.sin(k * v) for v in w]]
    out = []
    for s in series:
        c = S.lstsq(cols, s)
        out.append(complex(c[1], c[2]))
    return out


def by_depth(rows):
    full = [r for r in rows if None not in r[1]]

    def pairs(sel, harmonics):
        z = harmonic([r[0] for r in sel], [[r[1][j] for r in sel] for j in range(5)], harmonics)
        lag = S.unwrap([cmath.phase(v) for v in z])
        ln = [math.log(abs(v)) for v in z]
        return z, lag, ln
    z, lag, ln = pairs(full, 2)
    out = {"days": len(full), "swing_C": [abs(v) for v in z],
           "late_days": [(v - lag[0]) / 2 / math.pi * U.YEAR for v in lag],
           "attenuation_over_lag": {f"{U.DEPTHS_CM[i]}-{U.DEPTHS_CM[i + 1]} cm":
                                    (ln[i] - ln[i + 1]) / (lag[i + 1] - lag[i]) for i in range(4)},
           "by_year_20_to_100_cm": {}}
    for y in range(U.FIRST, U.LAST + 1):
        a, b = date(y, 1, 1).toordinal(), date(y + 1, 1, 1).toordinal()
        sel = [r for r in full if a <= r[0] < b]
        if len(sel) < 300:
            out["by_year_20_to_100_cm"][str(y)] = None
            continue
        _, g, h = pairs(sel, 1)
        out["by_year_20_to_100_cm"][str(y)] = (h[2] - h[4]) / (g[4] - g[2])
    return out


def series(rows):
    """Daily series at 20, 50, 100 cm (straight lines across gaps) and a missing flag."""
    t0, end = rows[0][0], rows[-1][0] + 1
    X = []
    for j in (2, 3, 4):
        q = [(r[0], r[1][j]) for r in rows if r[1][j] is not None]
        X.append(U.fill([d for d, _ in q], [v for _, v in q], t0, end))
    whole = {r[0] for r in rows if None not in r[1][2:5]}
    return list(range(t0, end)), X, [d not in whole for d in range(t0, end)]


def step_one(top, what, layers=200, dz=.1, h=1800.0):
    """One suspect, stepped from the 20 cm series. Temperatures at 50 and 100 cm, daily."""
    z = [i * dz for i in range(layers)]
    lam, cap = [2.0] * layers, [1.5e6] * layers
    if "dry" in what:
        lam = [2.0 * S.interp(v, [0, .3, .8], [1.15, 1, .9]) for v in z]
        cap = [c + 4.2e6 * S.interp(v, [0, .3, .8], [.03, 0, -.009]) for c, v in zip(cap, z)]
    if "floor" in what:
        for i, v in enumerate(z):
            if v >= what["floor"] - .2:
                lam[i], cap[i] = 2.6, 2.9e6
    stability = max(a / b for a, b in zip(lam, cap)) * h / dz ** 2
    if stability >= .5:
        raise ValueError(f"time step too long: {stability:.2f} must be under .5")
    link = [2 / (1 / a + 1 / b) for a, b in zip(lam, lam[1:])]
    q = what.get("flow", 0) / 3.156e7 * 4.2e6 / 2 / dz * h
    up = [h * k / dz ** 2 + q for k in link[:-1]]            # weight of the layer above
    dn = [h * k / dz ** 2 - q for k in link[1:]]             # weight of the layer below
    inner, ice = cap[1:-1], LEAF * what.get("ice", 0)
    upc, dnc = [a / c for a, c in zip(up, inner)], [b / c for b, c in zip(dn, inner)]
    mid = [1 - a - b for a, b in zip(upc, dnc)]
    u = [statistics.fmean(top)] * layers
    per_day, n, a50, a100 = int(86400 / h), len(top), [], []
    for day in range(n):
        x0, x1 = top[day], top[min(day + 1, n - 1)]
        for j in range(per_day):
            u[0] = x0 + (x1 - x0) * j / per_day
            if ice:
                new = [c + (a * (p - c) + b * (r - c)) / (k + ice if -1 < c < 0 else k)
                       for p, c, r, a, b, k in zip(u, u[1:], u[2:], up, dn, inner)]
            else:
                new = [a * p + m * c + b * r for p, c, r, a, m, b in zip(u, u[1:], u[2:], upc, mid, dnc)]
            u[1:-1] = new
            u[-1] = u[-2]
            if j == 0:
                a50.append(u[3])
                a100.append(u[8])
    return a50, a100, stability


def suspects(t, X, small):
    skip = 1460
    if small:
        n = 1460 + 3 * 365
        t, X = t[:n], [x[:n] for x in X]
    keep = range(skip + 1, len(t))
    days = [t[i] for i in keep]

    def ratio(low):
        a, b = harmonic(days, [[X[0][i] for i in keep], [low[i] for i in keep]])
        m = b / a
        return {"attenuation_over_lag": -math.log(abs(m)) / abs(cmath.phase(m)), "swing_left": abs(m)}
    out = [dict(ratio(X[2]), suspect="MEASURED, the same years")]
    stab = 0.0
    for i in (SMALL_SUSPECTS if small else range(len(SUSPECTS))):
        name, what = SUSPECTS[i]
        _, low, s = step_one(X[0], what)
        stab = max(stab, s)
        out.append(dict(ratio(low), suspect=name))
    return {"stability": stab, "stability_limit": .5, "years_read": len(days) / U.YEAR, "rows": out}


def transfer(kind, p, w, z):
    """Lower temperature / 20 cm temperature at angular frequency w, z m below 20 cm.
    p[0] ln diffusivity (mm2/s); carried: p[1] speed, 1e-7 m/s, + down;
    floor: p[1] ln depth below 20 cm, p[2] ln(thermal inertia below / above)."""
    a = math.exp(p[0]) * 1e-6
    w = w or 1e-12
    if kind == "uniform":
        return cmath.exp(-cmath.sqrt(1j * w / a) * z)
    if kind == "carried":
        q = p[1] * 1e-7
        return cmath.exp((q - cmath.sqrt(q * q + 4j * w * a)) / 2 / a * z)
    D, r = math.exp(p[1]), math.exp(p[2])
    m, G = cmath.sqrt(1j * w / a), (1 - r) / (1 + r)
    return ((cmath.exp(-m * z) + G * cmath.exp(m * (z - 2 * D)) if (m * (2 * D - z)).real < 700
             else cmath.exp(-m * z)) / (1 + G * cmath.exp(-2 * m * D)))


BOXES = {"uniform": ([-3], [3]), "carried": ([-3, -20], [3, 20]),
         "floor": ([-3, math.log(.8), math.log(.05)], [3, math.log(15), math.log(50)])}


def fit(cost_vec, p, lo, hi, rounds=30):
    """Damped Gauss-Newton with one-sided differences, kept inside a box."""
    r = cost_vec(p)
    c, lam = sum(v * v for v in r), 1e-3
    for _ in range(rounds):
        J = []
        for j in range(len(p)):
            s = 1e-4 if p[j] + 1e-4 <= hi[j] else -1e-4
            q = list(p)
            q[j] += s
            J.append([(a - b) / s for a, b in zip(cost_vec(q), r)])
        g = [sum(a * b for a, b in zip(u, r)) for u in J]
        A = [[sum(a * b for a, b in zip(u, v)) for v in J] for u in J]
        moved = False
        for _ in range(8):
            M = [[A[i][j] + (lam * A[i][i] + 1e-12 if i == j else 0) for j in range(len(p))]
                 for i in range(len(p))]
            d = S.solve(M, [-v for v in g])
            q = [min(max(a + b, l), u) for a, b, l, u in zip(p, d, lo, hi)]
            r2 = cost_vec(q)
            c2 = sum(v * v for v in r2)
            if c2 < c:
                gain, p, r, c, lam, moved = c - c2, q, r2, c2, max(lam / 5, 1e-9), True
                break
            lam *= 5
        if not moved or gain < 1e-7 * c:
            break
    return p, c


def held_out(t, X, miss, small):
    n = len(t)
    cutoff = date(2019, 1, 1).toordinal()
    learn = [i for i in range(200, n) if t[i] < cutoff and not miss[i]]
    judge = [i for i in range(n - 200) if t[i] >= cutoff and not miss[i]]
    X = [[v - statistics.fmean([x[i] for i in learn]) for v in x] for x in X]
    F, _ = S.rfft_pair(X[0], [0.0] * n)
    w = [2 * math.pi * k / n / 86400 for k in range(len(F))]

    def predict(kind, p):
        both = S.irfft_pair([a * transfer(kind, p, v, .3) for a, v in zip(F, w)],
                            [a * transfer(kind, p, v, .8) for a, v in zip(F, w)], n)
        out = []
        for s in both:
            m = statistics.fmean([s[i] for i in learn])
            out.append([v - m for v in s])
        return out

    def misses(kind, p, idx):
        s = predict(kind, p)
        return [s[j][i] - X[j + 1][i] for j in (0, 1) for i in idx]
    starts = {"uniform": [[0.]], "carried": [[0., 0.]],
              "floor": [[0., math.log(d), math.log(r)] for d in (1, 2, 4) for r in (.5, 2, 4)]}
    out = []
    for kind in ("uniform", "carried", "floor"):
        lo, hi = BOXES[kind]
        st = starts[kind]
        if len(st) > 1:           # the three starts that miss least before any fitting
            st = sorted(st, key=lambda p: sum(v * v for v in misses(kind, p, learn)))[:1 if small else 3]
        p, c = min((fit(lambda q: misses(kind, q, learn), list(s), lo, hi) for s in st), key=lambda a: a[1])
        e = misses(kind, p, judge)
        k = len(judge)
        row = {"place": kind, "diffusivity_mm2_s": math.exp(p[0]),
               "miss_C_unseen_years_50cm": math.sqrt(sum(v * v for v in e[:k]) / k),
               "miss_C_unseen_years_100cm": math.sqrt(sum(v * v for v in e[k:]) / k)}
        if kind == "carried":
            row["carried_down_m_a_year"] = p[1] * 1e-7 * 3.156e7
        if kind == "floor":
            row["floor_below_surface_m"] = math.exp(p[1]) + .2
            row["thermal_inertia_below_over_above"] = math.exp(p[2])
        out.append(row)
    return {"learned_on": "2014-2018", "judged_on": "2019-2023", "rows": out}


def floor_angles():
    periods = (365, 140, 75, 50, 34, 24)
    w = [2 * math.pi / p / 86400 for p in periods]
    rows = []
    for d in (1.5, 2, 3, 4.2, 5):
        for g in (1.6, 2.8):
            L = [-cmath.log(transfer("floor", [math.log(1.26), math.log(d - .2), math.log(g)], v, .8)) for v in w]
            rows.append({"floor_m": d, "thermal_inertia_ratio": g,
                         "angle": [U.angle(v.real, v.imag) for v in L],
                         "from_power": 90 * S.line_slope([math.log(v) for v in w], [math.log(abs(v)) for v in L])})
    return {"periods_days": list(periods), "rows": rows}


def run(folder, small=False):
    rows = U.read_station(folder, STATION)
    if len(rows) < 3000:
        raise U.NoData(f"{STATION}: ten years of files are needed in {folder}, found {len(rows)} days")
    t, X, miss = series(rows)
    return {"bound": {"station": STATION, "small": small, "layer_m": .1, "layers": 200, "time_step_s": 1800},
            "A_by_depth_and_year": by_depth(rows), "B_suspects": suspects(t, X, small),
            "C_held_out": held_out(t, X, miss, small), "D_floor_angles": floor_angles()}


def main(argv):
    small = "--small" in argv
    argv = [a for a in argv if a != "--small"]
    if "--data" not in argv or argv.index("--data") + 1 >= len(argv):
        raise SystemExit("usage: necedah_suspects.py --data DIR [--small]")
    try:
        out = run(argv[argv.index("--data") + 1], small)
    except U.NoData as e:
        raise SystemExit(str(e))
    p = emlib.write_run(NAME + ("_small" if small else ""), 0,
                        {"source": "NOAA USCRN daily01, CRND0103, 2014-2023, fetched 2026-12-25; not in this repo",
                         "small": small}, out,
                        {f"floor {r['floor_m']} m, ratio {r['thermal_inertia_ratio']}": r["angle"]
                         for r in out["D_floor_angles"]["rows"]}, None, None, None)
    print(p)
    a = out["A_by_depth_and_year"]
    print(a["attenuation_over_lag"], a["by_year_20_to_100_cm"])
    for r in out["B_suspects"]["rows"]:
        print("%-40s %.2f  swing left %.3f" % (r["suspect"], r["attenuation_over_lag"], r["swing_left"]))
    for r in out["C_held_out"]["rows"]:
        print(r)


if __name__ == "__main__":
    main(sys.argv[1:])

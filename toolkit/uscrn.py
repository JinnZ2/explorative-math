"""uscrn -- read NOAA U.S. Climate Reference Network daily files (product daily01)
and turn two soil temperature series into an angle. CC0. Co-authored (Claude,
2026-12-25). Stdlib only. Nothing here touches the network; how to fetch the files is
written in docs/ground_phase_angle_2026-12-25.md. The raw files are not in this repo.

File name CRND0103-<year>-<station>.txt, one day a line, 28 fields split by blanks
(NOAA's README.txt, numbered from 1 there, from 0 here):
  1 local date   8 mean air temperature   9 rain
  18-22 soil moisture at 5, 10, 20, 50, 100 cm   23-27 soil temperature, same depths
missing = -9999.0 or -99.000 -> None here.

THE ANGLE. Between two depths the lower temperature is the upper one times a transfer
function r(w) = exp(-a - i b): a = ln(amplitude above / amplitude below), the
attenuation; b = the phase lag in radians. a + i b is (depth gap) x (the complex
propagation constant of the temperature wave), and

  angle = atan2(b, a) = arg(propagation constant), degrees

  only loss 0;  plain diffusion in one uniform ground 45 at every frequency;
  only carried along 90. 45 is the REFERENCE for uniform ground, not a target:
  a place's difference from it is that place's RESPONSE, not an error.
The working notes call this angle the "lean"; the report defines it once.
"""
import math
from datetime import date
from pathlib import Path

from toolkit import spectrum as S

DEPTHS_CM = (5, 10, 20, 50, 100)
FIRST, LAST = 2014, 2023
YEAR = 365.2425
BANDS = ((330, 400), (90, 190), (40, 90), (20, 40))                    # periods, days
POWER_BANDS = ((330, 400), (90, 190), (60, 90), (40, 60), (28, 40), (20, 28))
STEADY_DEG, NEAR_45_DEG = 4.0, 3.0


class NoData(Exception):
    pass


def _num(s):
    v = float(s)
    return None if v < -90 else v


def station_names(folder, year=2020):
    """Stations that have a file for `year`, sorted."""
    head = f"CRND0103-{year}-"
    return sorted(p.name[len(head):-4] for p in Path(folder).glob(head + "*.txt"))


def read_station(folder, name, first=FIRST, last=LAST):
    """Rows (day number, [5 soil temperatures], [5 soil moistures], air, rain),
    in date order. [] when the folder holds no file for the station."""
    rows = []
    for y in range(first, last + 1):
        p = Path(folder) / f"CRND0103-{y}-{name}.txt"
        if not p.exists():
            continue
        for line in p.read_text(encoding="ascii", errors="replace").splitlines():
            f = line.split()
            if len(f) < 28:
                continue
            d = date(int(f[1][:4]), int(f[1][4:6]), int(f[1][6:8])).toordinal()
            rows.append((d, [_num(x) for x in f[23:28]], [_num(x) for x in f[18:23]],
                         _num(f[8]), _num(f[9])))
    return rows


def fill(days, values, start, stop):
    """Daily series start..stop-1, straight lines across missing days, ends held."""
    out, j, n = [], 0, len(days)
    for d in range(start, stop):
        while j + 1 < n and days[j + 1] <= d:
            j += 1
        if d <= days[0]:
            out.append(values[0])
        elif j + 1 >= n:
            out.append(values[-1])
        else:
            out.append(values[j] + (values[j + 1] - values[j])
                       * (d - days[j]) / (days[j + 1] - days[j]))
    return out


def long_run(rows, upper=2, lower=4, min_days=1460, max_gap=10, share=0.95):
    """Longest stretch with both depths and no gap over max_gap days, as two daily
    series. Returns (series_up, series_low, "") or (None, None, reason)."""
    if not rows:
        return None, None, "no file"
    ok = [(d, t[upper], t[lower]) for d, t, *_ in rows
          if t[upper] is not None and t[lower] is not None]
    if len(ok) < min_days:
        return None, None, "under 4 years at both depths"
    runs, cur = [], [ok[0]]
    for a, b in zip(ok, ok[1:]):
        if b[0] - a[0] > max_gap:
            runs.append(cur)
            cur = []
        cur.append(b)
    runs.append(cur)
    best = max(runs, key=len)
    span = best[-1][0] - best[0][0] + 1
    if span < min_days or len(best) < share * span:
        return None, None, "no unbroken run of 4 years"
    d = [r[0] for r in best]
    return (fill(d, [r[1] for r in best], d[0], d[-1] + 1),
            fill(d, [r[2] for r in best], d[0], d[-1] + 1), "")


def spectra(x, y):
    """Hann-windowed one-sided spectra of two daily series, means taken off."""
    n = len(x)
    h, mx, my = S.hann(n), sum(x) / n, sum(y) / n
    return S.rfft_pair([(a - mx) * w for a, w in zip(x, h)],
                       [(b - my) * w for b, w in zip(y, h)])


def angle(attenuation, lag):
    return math.degrees(math.atan2(lag, attenuation))


def band(X, Y, n, lo, hi):
    """One band of periods lo..hi days. attenuation (ln of the amplitude ratio),
    phase lag (radians), angle (degrees), coherence, spectral bins, and the
    power-weighted mean frequency (cycles a day)."""
    ks = [k for k in range(len(X)) if 1 / hi <= k / n <= 1 / lo]
    if not ks:
        return None
    pw = [abs(X[k]) ** 2 for k in ks]
    c = sum(Y[k] * X[k].conjugate() for k in ks)
    pa, pb = sum(pw), sum(abs(Y[k]) ** 2 for k in ks)
    r = c / pa
    a, b = -math.log(abs(r)), -math.atan2(r.imag, r.real)
    return {"attenuation": a, "phase_lag": b, "angle": angle(a, b),
            "coherence": abs(c) / math.sqrt(pa * pb), "bins": len(ks),
            "frequency": sum(k / n * p for k, p in zip(ks, pw)) / pa}


def read_bands(x, y, bands=BANDS):
    X, Y = spectra(x, y)
    return [band(X, Y, len(x), lo, hi) for lo, hi in bands]


def power_angle(x, y):
    """Slope of ln|a + i b| against ln(frequency) over six bands, times 90 degrees.
    For a propagation constant (i w)^p both this and `angle` give 90 p."""
    b = read_bands(x, y, POWER_BANDS)
    return 90 * S.line_slope([math.log(q["frequency"]) for q in b],
                             [math.log(math.hypot(q["attenuation"], q["phase_lag"])) for q in b])


def made_up_ground(x, yearly, p=0.5, rounding=1):
    """The upper series carried down through a CONSTRUCTED ground whose propagation
    constant is yearly*sqrt(2)*(i f/f_year)^p. p = 0.5: plain diffusion, 45 degrees.
    Values rounded to 0.1 C like the files. The transform treats the series as if it
    closed on itself, so callers drop the first tenth."""
    n, m = len(x), sum(x) / len(x)
    X, _ = S.rfft_pair([a - m for a in x], [0.0] * n)
    H = []
    for k in range(len(X)):
        g = 0 if k == 0 else math.sqrt(2) * yearly * (1j * k / n * YEAR) ** p
        H.append(X[k] * (1 if k == 0 else math.e ** (-g)))
    z, _ = S.irfft_pair(H, [0j] * len(H), n)
    return [round(a + m, rounding) for a in z]

"""bg. diffusion_phase -- a steady turning at the edge of something that only spreads:
where the attenuation (e) and the phase lag (pi) are the same number.

CC0. Co-authored (Claude, 2026-12-25). Stdlib only. CONSTRUCTED: no material here.
Observer slots null. Known physics and mathematics, run to check it, not claimed new:
heat conduction under a periodic surface, Ekman's layer, equal-angle spirals, i^i.

  A  diffusion equation stepped by hand, periodic surface; each layer trades with its
     neighbours; no e and no pi in the ground's rule. Half a year late, what is left?
  B  the same with heat carried along (advection)
  C  steady wind on a rotating sea with one eddy viscosity (Ekman), solved as a
     tridiagonal balance of forces. Current running exactly backwards, what is left?
  D  the angle arg(propagation constant) for five kinds of place, three frequencies
  E  the relation at 45: phase lag = tan(angle) x ln(amplitude ratio), and what
     follows from it
  F  control for the reader used on the stations: made-up grounds with a KNOWN angle
     (p x 90, propagation constant (i w)^p) read by toolkit.uscrn, no station data

  python3 experiments/diffusion_phase.py [seed] [--small]

--small: layers twice as thick and 5 years instead of 8, own run file.
Report: docs/ground_phase_angle_2026-12-25.md
"""
import cmath
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import emlib  # noqa: E402
from toolkit import spectrum as S  # noqa: E402
from toolkit import uscrn as U  # noqa: E402

NAME = "diffusion_phase"
YEAR_S = 365 * 86400


def stepped_ground(carry=0.0, years=8, dz=0.1, depth=30.0, alpha=0.5e-6):
    """Amplitude and phase lag of the yearly swing in every layer, last year of `years`.
    carry: heat carried downward, m/s (minus = up)."""
    n = int(round(depth / dz))
    steps = int(YEAR_S / (0.4 * dz * dz / alpha))
    dt = YEAR_S / steps
    k, q = dt * alpha / dz ** 2, dt * carry / 2 / dz
    up, mid, dn = k + q, 1 - 2 * k, k - q       # weights of the layer above, itself, below
    T = [0.0] * n
    acc = [0j] * n
    for i in range(years * steps):
        T[0] = math.cos(2 * math.pi * i / steps)
        T[1:-1] = [up * a + mid * b + dn * c for a, b, c in zip(T, T[1:], T[2:])]
        T[-1] = T[-2]
        if i >= (years - 1) * steps:
            w = cmath.exp(-2j * math.pi * (i % steps) / steps)
            acc = [s + v * w for s, v in zip(acc, T)]
    acc = [2 * a / steps for a in acc]
    lag = [-v for v in S.unwrap([cmath.phase(a) for a in acc])]
    return [i * dz for i in range(n)], [abs(a) for a in acc], lag


def ground_reading(carry, years, dz):
    z, amp, lag = stepped_ground(carry, years, dz)
    ln = [math.log(a) for a in amp]
    lo, hi = int(round(.5 / dz)), int(round(6 / dz))
    fade = -S.line_slope(z[lo:hi], ln[lo:hi])
    turn = S.line_slope(z[lo:hi], lag[lo:hi])
    out = {"carried_m_per_year": carry * YEAR_S, "attenuation_per_m": fade,
           "phase_lag_per_m": turn, "ratio": fade / turn, "angle": U.angle(fade, turn)}
    if carry == 0:
        d = S.interp(math.pi, lag, z)
        out["half_period_late"] = {"depth_m": d, "amplitude_left": math.exp(S.interp(d, z, ln))}
    return out


def ekman(n=4000, dz=0.1, f=1e-4, nu=0.05):
    """Speed left where the current runs opposite to the surface current."""
    m = 1j * f * dz * dz / nu
    a = [-(2 + m)] * n
    d = [0j] * n
    a[0], d[0] = -(1 + m / 2), complex(-dz)
    for k in range(1, n):
        r = 1 / a[k - 1]
        a[k] -= r
        d[k] -= r * d[k - 1]
    u = [0j] * n
    u[-1] = d[-1] / a[-1]
    for k in range(n - 2, -1, -1):
        u[k] = (d[k] - u[k + 1]) / a[k]
    top = 1500
    lag = [cmath.phase(u[0]) - v for v in S.unwrap([cmath.phase(x) for x in u[:top]])]
    k = S.interp(math.pi, lag, list(range(top)))
    left = math.exp(S.interp(k, list(range(top)), [math.log(abs(x / u[0])) for x in u[:top]]))
    return {"depth_m": k * dz, "speed_left": left}


def angle_by_makeup():
    w0, a = 2 * math.pi / U.YEAR / 86400, 1e-6

    def carried(v):
        return lambda w: (-v + cmath.sqrt(v * v + 4j * w * a)) / 2 / a
    kinds = (("only loss, nothing carried or stored", lambda w: 1 + 0j),
             ("diffusion", lambda w: cmath.sqrt(1j * w / a)),
             ("diffusion with loss to the sides (loss rate = one year's turning)",
              lambda w: cmath.sqrt((1j * w + w0) / a)),
             ("diffusion, carried along at 1.6 m a year", carried(5e-8)),
             ("diffusion, carried along at 63 m a year", carried(2e-6)),
             ("only carried along", lambda w: 1j * w / 2e-6))
    return [{"kind": n, "angle_at_1_10_100_a_year": [U.angle(g(w0 * k).real, g(w0 * k).imag)
                                                     for k in (1, 10, 100)]} for n, g in kinds]


def relation():
    n, end = 200000, 40.0
    s, prev = 0.0, 1 + 0j
    for i in range(1, n + 1):
        t = end * i / n
        p = cmath.exp((-1 + 1j) * t)
        s += abs(p - prev)
        prev = p
    return {"rule": "phase lag = tan(angle) * ln(amplitude above / amplitude below)",
            "at_45": {"amplitude_ratio_half_turn": math.exp(math.pi),
                      "amplitude_ratio_one_radian": math.e,
                      "left_after_quarter_turn": math.exp(-math.pi / 2),
                      "i_to_the_i": (1j ** 1j).real,
                      "path_into_centre_from_1_summed": s, "sqrt_2": math.sqrt(2)},
            "half_turn_nothing_lost": cmath.exp(1j * math.pi).real,
            "half_turn_diffusion": cmath.exp(-(1 + 1j) * math.pi).real,
            "left_after_half_turn_by_angle": {str(d): math.exp(-math.pi / math.tan(math.radians(d)))
                                              for d in (40.4, 45, 48.8)}}


def made_up_surface(n, seed):
    """Yearly swing plus day-to-day weather with memory. CONSTRUCTED."""
    rng, w, out = random.Random(seed), 0.0, []
    for i in range(n):
        w = 0.9 * w + rng.gauss(0, 1)
        out.append(round(10 + 12 * math.cos(2 * math.pi * i / U.YEAR) + w, 1))
    return out


def reader_control(seed, years, exponents=(41 / 90, 0.5, 48 / 90)):
    out = []
    for p in exponents:
        x = made_up_surface(int(years * U.YEAR), seed)
        z = U.made_up_ground(x, 0.2, p)
        cut = len(x) // 10
        b = U.read_bands(x[cut:], z[cut:])
        out.append({"true_angle": 90 * p, "read_at_four_bands": [q["angle"] for q in b],
                    "read_from_power": U.power_angle(x[cut:], z[cut:])})
    return out


def run(seed=0, small=False):
    years, dz = (5, .2) if small else (8, .1)
    return {"bound": {"layer_m": dz, "years_stepped": years, "last_year_read": True,
                      "slopes_read_between_m": [.5, 6], "small": small},
            "e_to_minus_pi": math.exp(-math.pi),
            "A_ground": ground_reading(0.0, years, dz),
            "B_carried": [ground_reading(q, years, dz) for q in (1e-8, 3e-8, 1e-7, -3e-8)],
            "C_ekman": ekman(),
            "D_angle_by_makeup": angle_by_makeup(),
            "E_relation": relation(),
            "F_reader_control": reader_control(seed, 10)}


def main(argv):
    small = "--small" in argv
    rest = [a for a in argv if a != "--small"]
    seed = int(rest[0]) if rest else 0
    out = run(seed, small)
    angles = {"stepped_ground": out["A_ground"]["angle"],
              "carried": [b["angle"] for b in out["B_carried"]],
              "reader_control": [c["read_at_four_bands"] for c in out["F_reader_control"]]}
    p = emlib.write_run(NAME + ("_small" if small else ""), seed, {"small": small}, out,
                        angles, None, None, None)
    print(p)
    g = out["A_ground"]
    print("ground: half a period late at %.2f m, left %.5f | e^-pi %.5f | ratio %.4f"
          % (g["half_period_late"]["depth_m"], g["half_period_late"]["amplitude_left"],
             out["e_to_minus_pi"], g["ratio"]))
    for b in out["B_carried"]:
        print("carried %+.2f m a year: attenuation / phase lag %.3f" % (b["carried_m_per_year"], b["ratio"]))
    print("Ekman: %.1f m, left %.5f" % (out["C_ekman"]["depth_m"], out["C_ekman"]["speed_left"]))
    for d in out["D_angle_by_makeup"]:
        print("%-66s" % d["kind"], " ".join("%5.1f" % a for a in d["angle_at_1_10_100_a_year"]))
    for c in out["F_reader_control"]:
        print("reader: true %.1f read" % c["true_angle"], " ".join("%.1f" % a for a in c["read_at_four_bands"]),
              "| from power %.1f" % c["read_from_power"])


if __name__ == "__main__":
    main(sys.argv[1:])

"""bf. growth_in_place -- one growth rule, four surroundings: what of the surroundings
is left in the equation once they are taken out, and can the surroundings, read beside
the grower, name a change of rate sooner than more looks at the grower alone?

CC0. Co-authored (Claude, 2026-12-25). Stdlib only. CONSTRUCTED: nothing here is a
finding about a real organism or material. Observer slots null.

The rule, the same everywhere: dx/dt = x s, with s what reaches it. x0 = .001, s0 = 1.
  open     s stays 1                                         exponential growth
  closed   a stock, eaten, never refilled                    logistic equation
  fed      a stock, eaten, refilled from outside at rate f   substrate-limited, then
                                                             straight-line growth
  opening  growing lets in more supply, from a finite store  positive feedback; with an
                                                             endless store a finite-time
                                                             singularity dx/dt = k x^a

Detection part: over 2 time units with 1% noise, is the growth rate changing? Named by
the sign of a noise-weighted slope at 2.2 standard errors; right / wrong / no answer
over `trials` draws. Same number of looks in total in rows 1, 3, 4, 5.

  python3 experiments/growth_in_place.py [seed] [--small]

Report: docs/ground_phase_angle_2026-12-25.md
"""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import emlib  # noqa: E402
from toolkit import spectrum as S  # noqa: E402

NAME = "growth_in_place"
DT, T_END = 0.001, 30.0
SIZES = (.003, .01, .03, .1, .3, 1, 3, 10)
PLACES = ("open", "closed", "fed", "opening")
PLANS = {"size x24": [(24, "size", None)],
         "size x48": [(48, "size", None)],
         "size x12 + surroundings x12": [(12, "size", None), (12, "supply", None)],
         "size x12 + surroundings felt at a tenth x12": [(12, "size", None), (12, "weak", None)],
         "size x12 + some other place's surroundings x12": [(12, "size", None),
                                                            (12, "supply", "open")]}


def grow(place, h=40.0, eat=1.0, store=60.0, feed=0.3, dt=DT):
    x, s, R, xs, ss = 1e-3, 1.0, store, [], []
    for _ in range(int(T_END / dt)):
        xs.append(x)
        ss.append(s)
        e = eat * x * s
        if place == "open":
            ds = 0.0
        elif place == "closed":
            ds = -e
        elif place == "fed":
            ds = feed * (1 - s) - e
        else:
            ds = (h * x if R > 0 else 0.0) - e
            if R > 0:
                R -= h * x * dt
        x += x * s * dt
        s = max(s + ds * dt, 0.0)
        if x > 1e6:
            break
    return xs, ss


def slope_se(t, y, degree):
    """Leading derivative coefficient of a polynomial fit and its standard error."""
    m = sum(t) / len(t)
    cols = [[(a - m) ** d for a in t] for d in range(degree, -1, -1)]
    g = [[sum(a * b for a, b in zip(p, q)) for q in cols] for p in cols]
    c = S.solve(g, [sum(a * b for a, b in zip(p, y)) for p in cols])
    res = sum((v - sum(k * q[i] for k, q in zip(c, cols))) ** 2 for i, v in enumerate(y))
    inv = S.solve(g, [1.0] + [0.0] * degree)[0]
    return c[0] * degree, math.sqrt(inv * res / (len(t) - degree - 1)) * degree


def one_trial(runs, place, change, plan, rng, noise=0.01):
    if place == "open":
        end = 4.0
    else:
        s = runs[place][1]
        end = next(i for i, v in enumerate(s) if abs(v - 1) >= change) * DT
    start = max(end - 2.0, 0.0)
    num = den = 0.0
    for n, what, other in plan:
        t = [rng.uniform(start, end) for _ in range(n)]
        xs, ss = runs[other or place]
        y = []
        for u in t:
            i = min(int(u / DT), len(xs) - 2)
            src = xs if what == "size" else ss
            v = src[i] + (src[i + 1] - src[i]) * (u / DT - i)
            if what == "weak":
                v = 0.9 + 0.1 * v
            y.append(math.log(v * (1 + noise * rng.gauss(0, 1))))
        k, se = slope_se(t, y, 2 if what == "size" else 1)
        num += k / se ** 2
        den += 1 / se ** 2
    z = num / math.sqrt(den)
    return 0 if abs(z) < 2.2 else (1 if z > 0 else -1)


def run(seed=0, trials=400):
    runs = {p: grow(p) for p in PLACES}
    table = []
    for p in PLACES:
        xs, ss = runs[p]
        row = {}
        for v in SIZES:
            i = next((i for i, x in enumerate(xs) if x >= v), None)
            row[str(v)] = None if i is None else ss[i]
        table.append({"place": p, "growth_rate_at_size": row, "largest": max(xs)})
    xs, ss = grow("opening", eat=0.0, store=1e9)
    mid = [i for i, x in enumerate(xs) if 3 < x < 3e3]
    a = S.line_slope([math.log(xs[i]) for i in mid], [math.log(xs[i] * ss[i]) for i in mid])
    rng = random.Random(seed)
    named = []
    for how, plan in PLANS.items():
        rows = []
        for place, sign in (("closed", -1), ("opening", 1)):
            for c in (.03, .1, .3):
                o = [one_trial(runs, place, c, plan, rng) for _ in range(trials)]
                rows.append({"place": place, "rate_changed": c,
                             "right": o.count(sign) / trials, "wrong": o.count(-sign) / trials,
                             "no_answer": o.count(0) / trials})
        o = [one_trial(runs, "open", 0, plan, rng) for _ in range(trials)]
        named.append({"looks": how, "rows": rows, "false_alarm_open": 1 - o.count(0) / trials})
    return {"bound": {"dt": DT, "t_end": T_END, "trials": trials, "noise": 0.01,
                      "window": "2 time units, about 7 times bigger over it",
                      "sampling": "looks drawn evenly at random over the window, seeded"},
            "growth": table,
            "closed_ceiling": {"largest": max(runs["closed"][0]), "start_plus_stock": 1.001},
            "finite_time_singularity": {"exponent_a": a, "derived": 1.5,
                                        "time_reached_1e6": (len(xs) - 1) * DT},
            "detection": named}


def main(argv):
    small = "--small" in argv
    rest = [a for a in argv if a != "--small"]
    seed = int(rest[0]) if rest else 0
    trials = 60 if small else 400
    out = run(seed, trials)
    sym = [str(min(9, int(10 * r["right"]))) for d in out["detection"] for r in d["rows"]]
    comp = emlib.compressibility(sym, "share named right, in tenths (9 = .9 and up), "
                                 "per looks plan, place, change")
    p = emlib.write_run(NAME + ("_small" if small else ""), seed, {"trials": trials, "small": small},
                        out, None, None, comp, None)
    print(p)
    for g in out["growth"]:
        print("%-8s" % g["place"], " ".join("  -  " if v is None else "%5.2f" % v
                                            for v in g["growth_rate_at_size"].values()),
              "| largest %.4g" % g["largest"])
    print(out["finite_time_singularity"])
    for d in out["detection"]:
        print("%-48s" % d["looks"], " ".join("%3.0f/%2.0f" % (100 * r["right"], 100 * r["wrong"])
                                             for r in d["rows"]),
              "| false alarm %.0f" % (100 * d["false_alarm_open"]))


if __name__ == "__main__":
    main(sys.argv[1:])

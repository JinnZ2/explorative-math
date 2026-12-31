"""monotile_battery -- the hat and the spectre through the 20 families and 12 principles of
JinnZ2/Rosetta-Shape-Core, beside five control floors. CC0. Co-authored. Stdlib only. EXPERIMENTAL.

Predictions and every numeric line were committed first: docs/prereg/prereg_monotile_2026-12-29.json.
A family whose equation needs something a tile does not have is NOT_APPLICABLE; nothing is made
up to feed it. Verdicts are HOLDS / BREAKS / NOT_APPLICABLE / NOT_RUN.

  python3 experiments/monotile_battery.py [--small]
"""
import math
import sys
import time
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import emlib  # noqa: E402
from exact import monotile as M  # noqa: E402
from toolkit import tilings as T  # noqa: E402

PHI = (1 + math.sqrt(5)) / 2
NA = {
    "F06": "no learner, no weights, no error signal",
    "F07": "no mass and no central body",
    "F10": "no field and no spin",
    "F13": "no reagents and no rate",
    "F16": "nothing here has states to integrate",
}


def floors(small):
    R = 21 if small else 34
    cell = T.periodic_spectre_cell()
    out = [T.hat_floor(3 if small else 4), T.spectre_floor(4 if small else 5)]
    if cell:
        out.append(T.periodic_spectre_floor(cell, R))
    out += [T.hexagon_floor(R), T.kite_floor(R), T.penrose_floor(9 if small else 10), T.random_floor(R)]
    return out, cell


def read_floor(f, cfg):
    o = {"tiles_built": len(f.centres), "reach": f.reach}
    Rb = min(cfg["R_big"], f.reach)
    Rh = Rb / 2
    big = [c for c in f.centres if abs(c) <= Rb]
    half = [c for c in f.centres if abs(c) <= Rh]
    graph = bool(f.polys) and f.name != "penrose"

    # --- F01a, P11, P04, P06: peaks
    pk = T.bragg_peaks(big, Rb)
    k, v = pk[0]
    kh, vh = T.climb(half, k, 0.05 * 15 / Rh)
    o["peaks"] = {"R": [Rh, Rb], "N": [len(half), len(big)],
                  "strongest": [{"k": [q.real, q.imag], "abs_k": abs(q), "I_over_N2": w} for q, w in pk],
                  "I_over_N2_small_window": vh, "ratio_big_to_small": v / vh,
                  "width_times_R": [T.half_width(half, kh, Rh) * Rh, T.half_width(big, k, Rb) * Rb]}
    line, s = [], 0.12
    while s * abs(k) <= 14:
        q = k * s
        w = T.amp(big, q)
        if w > 0.01:
            line.append((s, w))
        s += 0.35 / (Rb * abs(k))
    others = []
    for s, w in line:
        if abs(s - 1) * abs(k) > 5 / Rb and (not others or (s - others[-1][0]) * abs(k) > 5 / Rb or w > others[-1][1]):
            if others and (s - others[-1][0]) * abs(k) <= 5 / Rb:
                others.pop()
            others.append((s, w))
    if others:
        s, w = max(others, key=lambda t: t[1])
        st = 0.2 / (Rb * abs(k))
        while st > 1e-6:
            for d in (st, -st):
                x = T.amp(big, k * (s + d))
                if x > w:
                    s, w = s + d, x
                    break
            else:
                st /= 2
        m, n = min(((m, round(s * m)) for m in range(1, 7)), key=lambda t: abs(s - t[1] / t[0]))
        o["peaks"]["second_on_line"] = {"ratio": s, "I_over_N2": w, "nearest_small_fraction": [n, m],
                                        "miss": abs(s - n / m), "miss_allowed": 1 / (4 * Rb * abs(k)),
                                        "peaks_on_line": len(others)}
    # --- F17, F19
    ks = [0.5 * 1.25 ** i for i in range(7)]
    vals, slope = T.small_k_slope(big, Rb, ks)
    o["structure_factor"] = {"k": ks, "S": vals, "slope": slope}
    cv = T.count_variance(f.centres, min(f.reach, Rb + 4), list(range(2, 9)), cfg["samples"])
    o["count_variance"] = {"rows": cv, "exponent": T.fit_line([math.log(r) for r, _, _ in cv],
                                                               [math.log(max(x, 1e-9)) for _, _, x in cv])[0]}
    # --- P01
    b, n = T.best_shift(f, Rb, Rb / 2)
    o["shift"] = {"tiles_tested": n, "shifts_tested": len(b), "tmax": Rb / 2,
                  "best": [{"share": s, "t": [t.real, t.imag], "abs_t": abs(t)} for s, t in b[:5]]}
    # --- F03, P05, P10
    idx = f.disc(cfg["R_count"] if f.polys else 10)
    o["neighbourhoods"] = {f"ring{d}": T.neighbourhood_types(f, idx, d) for d in (1, 2)}
    if f.polys:
        cert = M.patch_certificate([list(p) for p in f.polys])
        o["certificate"] = cert
    if not graph:
        return o
    # --- networks
    Rg = cfg["R_graph"]
    small_ids = f.disc(Rg)
    cnt = f.disc(cfg["R_count"])
    inn = set(cnt)
    deg = Counter(len(f.nbr[i]) for i in cnt)
    mean = sum(d * c for d, c in deg.items()) / len(cnt)
    tri = trip = 0
    for i in cnt:
        nb = list(f.nbr[i])
        trip += len(nb) * (len(nb) - 1) // 2
        tri += sum(1 for a in range(len(nb)) for c in range(a) if nb[c] in f.nbr[nb[a]])
    nodes = {i: f.centres[i] for i in cnt}
    pc, err = T.percolation(nodes, {i: [j for j in f.nbr[i] if j in inn] for i in cnt}, cfg["R_count"], cfg["orders"])
    o["network"] = {"degree": dict(sorted(deg.items())), "mean_degree": mean, "max_degree": max(deg),
                    "clustering": tri / trip, "site_percolation": pc, "standard_error": err, "one_over_k": 1 / mean}
    links = [(i, j, L) for i in cnt for j, L in f.nbr[i].items() if j in inn and i < j]
    o["heat_seam_limited"] = T.conductivity(nodes, links, cfg["R_count"])
    o["springs"] = T.stiffness(nodes, [(i, j, 1.0) for i, j, _ in links], cfg["R_count"])
    R = cfg["R_count"]
    vs = {k: p for k, p in f.pos.items() if abs(p) <= R}
    seams = [(a, b, 1 / abs(f.pos[a] - f.pos[b])) for (a, b) in f.edges if a in vs and b in vs]
    o["seam_flow"] = T.conductivity(vs, seams, R, skin=1.2)
    o["seam_length_per_area"] = sum(1 / g for _, _, g in seams) / (math.pi * R * R)
    o["detour"] = T.seam_detour(f, R, cfg["sources"])
    t, curve = T.ising_half_temperature(f.nbr, small_ids, cfg["temps"], cfg["sweeps"])
    o["ising"] = {"T_half": t, "curve": curve}
    got, curves = T.kuramoto_half_coupling(f.nbr, small_ids, cfg["Ks"], cfg["kseeds"], steps=cfg["ksteps"])
    o["kuramoto"] = {"K_half_by_seed": got, "K": cfg["Ks"], "curves": curves,
                     "K_half": sum(got) / len(got) if got else None}
    # --- F09 exact turning of one tile, in twelfths of a turn
    p = f.polys[0]
    ang = [math.degrees(T.cmath.phase(f.pos[b] - f.pos[a])) for a, b in zip(p, p[1:] + p[:1])]
    turns = [((b - a + 180) % 360) - 180 for a, b in zip(ang, ang[1:] + ang[:1])]
    o["turning"] = {"multiples_of_30": [round(x / 30) for x in turns], "worst_miss_deg": max(abs(x - 30 * round(x / 30)) for x in turns),
                    "sum_deg": 30 * sum(round(x / 30) for x in turns)}
    return o


def growth():
    """Tile counts by exact substitution bookkeeping, far past the patches built."""
    kids = {k: Counter() for k in "HTPF"}
    names = [r[0] if len(r) == 1 else r[2] if len(r) == 4 else r[4] for r in M.PATCH_RULES]
    for k, ch in M.SUPER_CHILDREN.items():
        kids[k].update(names[c] for c in ch)
    hats = {"H": (4, 1), "T": (1, 0), "P": (2, 0), "F": (2, 0)}
    cur = Counter({"H": 1})
    hat = []
    for _ in range(12):
        hat.append((sum(hats[k][0] * n for k, n in cur.items()), sum(hats[k][1] * n for k, n in cur.items())))
        nx = Counter()
        for k, n in cur.items():
            for c, m in kids[k].items():
                nx[c] += n * m
        cur = nx
    cur, spec = Counter({"Delta": 1}), []
    for _ in range(12):
        spec.append((sum(n * (2 if k == "Gamma" else 1) for k, n in cur.items()), cur.get("Gamma", 0)))
        nx = Counter()
        for k, n in cur.items():
            for c in M.SUPER_RULES[k]:
                if c:
                    nx[c] += n
        cur = nx
    r15 = 4 + math.sqrt(15)
    return {"hat_counts": hat, "spectre_counts": spec,
            "hat_ratio": hat[-1][0] / hat[-2][0], "phi^4": PHI ** 4,
            "hat_plain_to_reflected": (hat[-1][0] - hat[-1][1]) / hat[-1][1],
            "spectre_ratio": spec[-1][0] / spec[-2][0], "4+sqrt15": r15,
            "spectre_even_to_odd": (spec[-1][0] - spec[-1][1]) / spec[-1][1],
            "log_phi_of_spectre_ratio": math.log(r15) / math.log(PHI),
            "metatile_children": {k: dict(v) for k, v in kids.items()}}


def float_drift(level_hat, level_spec):
    """F14: the same construction in floating point against the exact one, worst miss in edge lengths."""
    ex = M.hat_patch(level_hat)
    m = M._initial_metatiles()
    fl = {k: ([(float(x), float(y)) for x, y in o], [((t[0], tuple(map(float, t[1])), tuple(map(float, t[2]))), s)
              for t, s in ch]) for k, (o, ch) in m.items()}

    def fdiv(p, q):
        n = M.e_norm(q)
        c = M.e_mul(p, M.e_conj(q))
        return (c[0] / n, c[1] / n)
    keep = M.e_div, M.Fraction
    try:
        M.e_div, M.Fraction = fdiv, float
        ms = [fl]
        for _ in range(level_hat):
            ms.append(M._supertiles(ms[-1]))
    finally:
        M.e_div, M.Fraction = keep
    out = []

    def walk(n, name, t):
        for ct, child in ms[n][name][1]:
            tt = M.t_mul(t, ct)
            out.append(tt) if n == 0 else walk(n - 1, child, tt)
    walk(level_hat, "H", (False, (1.0, 0.0), (0.0, 0.0)))
    base = M.t_apply(out[0], M.HAT[0])
    worst = 0
    for t, tt in zip(ex, out):
        for j in (0, 7):
            p = M.e_sub(M.t_apply(tt, M.HAT[j]), base)
            d = (2 * p[0] - t["eis"][j][0], 2 * p[1] - t["eis"][j][1])
            worst = max(worst, math.sqrt(abs(M.e_norm(d))))
    # spectre: walk every outline in floats from one tile, across the patch by shared vertices
    sp = M.spectre_patch(level_spec)
    unit = [T.cmath.exp(1j * math.pi * k / 6) for k in range(12)]
    pos, nb = {}, {}
    for t in sp:
        a = t["addr"]
        for p, q in zip(a, a[1:] + a[:1]):
            k = M.UNIT.index(M.a_sub(q, p))
            nb.setdefault(p, []).append((q, unit[k]))
            nb.setdefault(q, []).append((p, -unit[k]))
    s = sp[0]["addr"][0]
    pos[s] = T.at(s)
    stack, w2 = [s], 0
    while stack:
        p = stack.pop()
        for q, d in nb[p]:
            if q not in pos:
                pos[q] = pos[p] + d
                w2 = max(w2, abs(pos[q] - T.at(q)))
                stack.append(q)
    return {"hat_worst_miss": worst, "hats": len(ex), "spectre_worst_miss": w2, "spectres": len(sp)}


def one_shape(level):
    """P12: the hat patch's addresses with other edge lengths."""
    tiles = M.address_hats(M.hat_patch(level))
    a = tiles[0]["addr"]
    st = [M.a_sub(q, p) for p, q in zip(a, a[1:] + a[:1])]
    asum = tuple(sum(s[i] for s in st) for i in range(4))
    out = {"edge_sum_a_class": asum[:2], "edge_sum_b_class": asum[2:]}
    polys = [M.ccw(t) for t in tiles]
    loop = T._boundary([list(p) for p in polys])
    for nm, (x, y) in {"hat (1, sqrt3)": (1, T.S3), "Tile(1, 1)": (1, 1), "turtle (sqrt3, 1)": (T.S3, 1),
                       "Tile(1, 0)": (1, 0), "Tile(0, 1)": (0, 1)}.items():
        ar = {round(T.poly_area([T.at(p, x, y) for p in q]), 9) for q in polys}
        out[nm] = {"tile_areas_seen": sorted(ar), "formula": T.S3 * (2 * x * x + T.S3 * x * y + y * y),
                   "patch_area_minus_sum": T.poly_area([T.at(p, x, y) for p in loop]) - sum(
                       T.poly_area([T.at(p, x, y) for p in q]) for q in polys)}
    return out


def verdicts(name, o, ref):
    """The lines written in the pre-registration, applied. ref = the hexagon's readings."""
    v = {}

    def put(k, ok, why):
        v[k] = {"verdict": "HOLDS" if ok else "BREAKS", "reading": why}
    p = o["peaks"]
    put("F01", 0.8 <= p["ratio_big_to_small"] <= 1.25,
        f"strongest peak {p['strongest'][0]['I_over_N2']:.3f} of N^2, big window / small window {p['ratio_big_to_small']:.2f}")
    v["P11"] = dict(v["F01"])
    w = p["width_times_R"]
    if v["F01"]["verdict"] == "BREAKS" and p["strongest"][0]["I_over_N2"] < 0.02:
        v["P04"] = {"verdict": "NOT_APPLICABLE", "reading": "no peak to measure"}
    else:
        put("P04", abs(w[0] / w[1] - 1) <= 0.15, f"width x size {w[0]:.2f} and {w[1]:.2f}")
    s = p.get("second_on_line")
    if s and v["P04"]["verdict"] != "NOT_APPLICABLE":
        put("P06", s["miss"] <= s["miss_allowed"], f"second peak on the line at {s['ratio']:.4f} times the first "
            f"(nearest n/m {s['nearest_small_fraction'][0]}/{s['nearest_small_fraction'][1]}, {s['peaks_on_line']} peaks on the line)")
    else:
        v["P06"] = {"verdict": "NOT_APPLICABLE", "reading": "no second peak on the line"}
    put("F17", abs(o["structure_factor"]["slope"] + 5 / 3) <= 0.15, f"slope {o['structure_factor']['slope']:.2f}")
    put("F19", o["count_variance"]["exponent"] < 1.5, f"exponent {o['count_variance']['exponent']:.2f}")
    b = o["shift"]["best"]
    put("P01", b[0]["share"] >= 0.999, f"best shift lands {b[0]['share']:.3f} of the tiles, |t| = {b[0]['abs_t']:.2f}") if b else \
        put("P01", False, "no shift lands even one tested tile")
    r1, r2 = o["neighbourhoods"]["ring1"], o["neighbourhoods"]["ring2"]
    put("F03", r1["types"] < 0.05 * r1["tiles_read"], f"{r1['types']} types in {r1['tiles_read']} tiles, {r1['bits_per_tile']:.2f} bits")
    put("P05", r1["types"] < r2["types"] < 0.2 * r2["tiles_read"], f"{r1['types']} types at ring 1, {r2['types']} at ring 2")
    put("P10", r2["bits_per_tile_in_reach"] < r1["bits_per_tile_in_reach"] or r1["bits_per_tile"] == 0,
        f"{r1['bits_per_tile_in_reach']:.3f} then {r2['bits_per_tile_in_reach']:.3f} bits per tile in reach")
    if "certificate" in o:
        c = o["certificate"]
        put("P02", c["tiles_without_gap_or_overlap"], f"{c['tiles']} tiles, {c['loops']} loop left after cancelling")
        put("F20", c["euler_V_minus_E_plus_F"] == 1, f"V - E + F = {c['euler_V_minus_E_plus_F']}")
    else:
        for k in ("P02", "F20"):
            v[k] = {"verdict": "NOT_APPLICABLE", "reading": "points only, no tiles"}
    if "network" not in o:
        for k in ("F02", "F05", "F08", "F09", "F11", "F12", "F15", "P07"):
            v[k] = {"verdict": "NOT_RUN", "reading": "point control only, as pre-registered"}
        return v
    n = o["network"]
    a, b2 = n["max_degree"] > 4 * n["mean_degree"], abs(n["site_percolation"] * n["mean_degree"] - 1) < 0.15
    put("F12", a and b2, f"mean {n['mean_degree']:.2f} neighbours, max {n['max_degree']}, fills through at {n['site_percolation']:.3f} against 1/<k> = {n['one_over_k']:.3f}")
    v["F12"]["hubs"], v["F12"]["threshold_formula"] = a, b2
    h = o["heat_seam_limited"]
    put("F05", h["anisotropy"] < 0.05, f"anisotropy {h['anisotropy']:.3f}, {h['mean'] / ref['heat_seam_limited']['mean']:.2f} x the hexagon")
    q = o["seam_flow"]
    put("F02", q["anisotropy"] < 0.05, f"anisotropy {q['anisotropy']:.3f}, {q['mean'] / ref['seam_flow']['mean']:.2f} x the hexagon")
    put("P07", max(q["kirchhoff_residual"], h["kirchhoff_residual"]) < 1e-8, f"residual {max(q['kirchhoff_residual'], h['kirchhoff_residual']):.0e}")
    e = o["springs"]
    put("F11", e["axial_mismatch"] <= 0.1 and e["shear_mismatch"] <= 0.1,
        f"C11 {e['C11']:.3f}, C66 {e['C66']:.3f}, mismatches {e['axial_mismatch']:.3f} and {e['shear_mismatch']:.3f}")
    d = o["detour"]
    put("F15", d["spread_over_direction"] <= 0.05, f"detour {d['detour']:.3f}, spread over direction {d['spread_over_direction']:.3f}")
    t, tr = o["ising"]["T_half"], ref["ising"]["T_half"]
    put("F08", t is not None and abs(t / tr - 1) <= 0.15, f"half magnetised at T = {t:.2f}, hexagon {tr:.2f}")
    put("F09", o["turning"]["sum_deg"] == 360 and o["turning"]["worst_miss_deg"] < 1e-6, f"turning {o['turning']['sum_deg']} degrees")
    return v


def main(argv):
    small = "--small" in argv
    cfg = dict(R_big=14 if small else 30, R_count=10 if small else 17, R_graph=8 if small else 10,
               samples=120 if small else 400, orders=20 if small else 80, sources=4 if small else 10,
               temps=[2 + 0.25 * i for i in range(13)], sweeps=150 if small else 500,
               Ks=[0.4 * i for i in range(1, 13)], kseeds=1 if small else 3, ksteps=200 if small else 400)
    t0 = time.time()
    fl, cell = floors(small)
    out, clock = {}, {}
    for f in fl:
        t = time.time()
        out[f.name] = read_floor(f, cfg)
        clock[f.name] = round(time.time() - t, 1)
        print(f.name, clock[f.name], "s", flush=True)
    out["growth"] = growth()
    out["float_drift"] = float_drift(3, 3 if small else 4)
    out["one_shape"] = one_shape(2 if small else 3)
    out["control_A_cell"] = cell
    g, d, s = out["growth"], out["float_drift"], out["one_shape"]
    table = {f.name: verdicts(f.name, out[f.name], out["hexagon"]) for f in fl}
    for nm in ("hat", "spectre"):
        v = table[nm]
        r = g[f"{nm}_ratio"]
        v["F04"] = {"verdict": "BREAKS", "reading": f"count grows {r:.4f} times per step at every step, no ceiling"}
        lim = g["phi^4"] if nm == "hat" else g["4+sqrt15"]
        k = math.log(r) / math.log(PHI)
        v["P09"] = {"verdict": "HOLDS" if abs(k - round(k)) < 1e-6 else "BREAKS",
                    "reading": f"growth limit {lim:.6f}, phi to the power {k:.4f}"}
        m = d[f"{nm}_worst_miss"]
        v["F14"] = {"verdict": "HOLDS" if m < 1e-6 else "BREAKS", "reading": f"float build misses the exact one by {m:.0e}"}
        v["P08"] = {"verdict": "HOLDS", "reading": "every vertex is four whole numbers (construction refuses anything else)"}
    v = table["hat"]
    ok = s["edge_sum_a_class"] == (0, 0) and s["edge_sum_b_class"] == (0, 0) and all(
        abs(x["patch_area_minus_sum"]) < 1e-6 and len(x["tile_areas_seen"]) == 1 for x in s.values() if isinstance(x, dict))
    v["P12"] = {"verdict": "HOLDS" if ok else "BREAKS", "reading": "one address set stays a closed ledger for every edge length tried"}
    for nm in table:
        for k, why in NA.items():
            table[nm][k] = {"verdict": "NOT_APPLICABLE", "reading": why}
        for k in ("F18", "P03"):
            table[nm][k] = {"verdict": "NOT_APPLICABLE", "reading": "nothing moves on a flat floor; read in the lift (monotile_lift)"}
        for k in ("F04", "P09", "F14", "P08", "P12"):
            table[nm].setdefault(k, {"verdict": "NOT_RUN", "reading": "asked of the two monotiles only"})
        table[nm] = dict(sorted(table[nm].items()))
    out["verdicts"] = table
    hat = fl[0]
    order = sorted(hat.disc(cfg["R_big"]), key=lambda i: (round(hat.centres[i].imag), hat.centres[i].real))
    sym = "".join("ABCDEFabcdef"[hat.types[i][1] // 2 + 6 * hat.types[i][0]] for i in order)
    path = emlib.write_run("monotile_battery" + ("_small" if small else ""), 0,
                           dict(cfg, prereg="docs/prereg/prereg_monotile_2026-12-29.json", unit="sqrt(tile area)"),
                           out, {"hat_turning_deg": [30 * x for x in out["hat"]["turning"]["multiples_of_30"]],
                                 "spectre_turning_deg": [30 * x for x in out["spectre"]["turning"]["multiples_of_30"]]},
                           None, emlib.compressibility(sym, "hat orientation and handedness, one letter a tile, read in rows"),
                           None, strict_json=True)
    print(path, round(time.time() - t0, 1), "s", clock)
    return out


if __name__ == "__main__":
    main(sys.argv[1:])

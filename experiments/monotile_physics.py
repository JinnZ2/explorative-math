"""monotile_physics -- magnetics, sound, optics, polarity, gravity and growth on the two floors. CC0. Co-authored.

    python3 experiments/monotile_physics.py [--small]        (stdlib only; full about 80 s on 4 cores)

Predictions: docs/prereg/prereg_monotile_physics_2026-12-29.json. Models, not measurements.
"""
import argparse
import cmath
import math
import random
import sys
import time
from collections import Counter, defaultdict
from itertools import product
from multiprocessing import Pool
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import emlib                              # noqa: E402
from exact import monotile as M           # noqa: E402
from toolkit import tilings as T          # noqa: E402

S3 = math.sqrt(3)
XI = T.XI


# ================================================================ vertex graph of a patch

def vertex_graph(polys, pos):
    """Corners as sites, sides as links. A straight corner with only two sides is no site."""
    adj = defaultdict(set)
    for p in polys:
        for a, b in zip(p, p[1:] + p[:1]):
            adj[a].add(b)
            adj[b].add(a)
    drop = set()
    for v, nb in adj.items():
        if len(nb) == 2:
            a, b = (pos[x] - pos[v] for x in nb)
            if abs((a.conjugate() * b).imag) < 1e-9 and (a.conjugate() * b).real < 0:
                drop.add(v)
    loops = [[v for v in p if v not in drop] for p in polys]
    return loops, drop


def half_flux_signs(loops):
    """A sign for each link so that every tile's loop carries half a flux quantum on top of its
    plain product: an odd number of minus signs round each tile. Walks a tree of tiles inward
    from the rim: each tile fixes the link through which it was reached."""
    link = defaultdict(list)
    for i, p in enumerate(loops):
        for a, b in zip(p, p[1:] + p[:1]):
            link[frozenset((a, b))].append(i)
    sign = {e: 1 for e in link}
    door, order, seen = {}, [], set()
    stack = [(t[0], e) for e, t in link.items() if len(t) == 1]
    for i, e in stack:
        if i in seen:
            continue
        seen.add(i)
        door[i] = e
        order.append(i)
    k = 0
    while k < len(order):
        i = order[k]
        k += 1
        p = loops[i]
        for a, b in zip(p, p[1:] + p[:1]):
            e = frozenset((a, b))
            for j in link[e]:
                if j not in seen:
                    seen.add(j)
                    door[j] = e
                    order.append(j)
    for i in reversed(order):
        p = loops[i]
        s = 1
        for a, b in zip(p, p[1:] + p[:1]):
            s *= sign[frozenset((a, b))]
        if s == 1:
            sign[door[i]] *= -1
    ok = all(math.prod(sign[frozenset((a, b))] for a, b in zip(p, p[1:] + p[:1])) == -1 for p in loops)
    return sign, ok


def nullity(rows, p):
    """Zero states of a sparse symmetric integer matrix, modulo the prime p; rows with fewest
    entries first. Modulo a prime the count can only be too high, never too low."""
    rows = {i: {j: v % p for j, v in r.items()} for i, r in rows.items()}
    col = defaultdict(set)
    for i, r in rows.items():
        for j in r:
            col[j].add(i)
    import heapq
    heap = [(len(r), i) for i, r in rows.items()]
    heapq.heapify(heap)
    null, name = 0, {i: k for k, i in enumerate(rows)}
    del name
    while heap:
        n, i = heapq.heappop(heap)
        if i not in rows:
            continue
        r = rows[i]
        if len(r) != n:
            heapq.heappush(heap, (len(r), i))
            continue
        del rows[i]
        for j in r:
            col[j].discard(i)
        if not r:
            null += 1
            continue
        c = min(r, key=lambda j: len(col[j]))
        inv = pow(r[c], -1, p)
        for k in list(col[c]):
            q = rows[k]
            f = q[c] * inv % p
            for j, v in r.items():
                w = (q.get(j, 0) - f * v) % p
                if w:
                    if j not in q:
                        col[j].add(k)
                    q[j] = w
                elif j in q:
                    del q[j]
                    col[j].discard(k)
            heapq.heappush(heap, (len(q), k))
    return null


PRIMES = ((1 << 61) - 1, 1000000007)


def zero_states(polys, pos):
    loops, drop = vertex_graph(polys, pos)
    sign, ok = half_flux_signs(loops)
    sites = sorted({v for p in loops for v in p})
    num = {v: i for i, v in enumerate(sites)}
    plain, half = defaultdict(dict), defaultdict(dict)
    for e, s in sign.items():
        a, b = (num[x] for x in e)
        plain[a][b] = plain[b][a] = 1
        half[a][b] = half[b][a] = s
    n0 = {nullity(plain, p) for p in PRIMES}
    n1 = {nullity(half, p) for p in PRIMES}
    return {"tiles": len(polys), "sites": len(sites), "links": len(sign), "mean_links_per_site": 2 * len(sign) / len(sites),
            "straight_corners_dropped": len(drop), "every_tile_has_odd_sign": ok,
            "no_field": sorted(n0), "half_flux": sorted(n1)}


def m1(small):
    out = {}

    def patch(tiles, b):
        f = T.from_addresses("x", tiles, 1.0, b)
        return f.polys, f.pos
    for lv in ((1, 2) if small else (1, 2, 3)):
        h = M.address_hats(M.hat_patch(lv))
        out[f"hat_{len(h)}"] = dict(zero_states(*patch(h, S3)), special_tiles=sum(t["flip"] for t in h))
    for lv in ((1, 2) if small else (2, 3)):
        s = M.spectre_patch(lv)
        out[f"spectre_{len(s)}"] = dict(zero_states(*patch(s, 1.0)), special_tiles=sum(t["label"] == "Gamma2" for t in s))
    cell = T.periodic_spectre_cell()
    for R in ((4,) if small else (5, 10)):
        for f in (T.periodic_spectre_floor(cell, R), T.hexagon_floor(R), T.kite_floor(R)):
            idx = [i for i, c in enumerate(f.centres) if abs(c) <= R]
            r = zero_states([f.polys[i] for i in idx], f.pos)
            r["special_tiles"] = sum(f.types[i][0] for i in idx) if f.name.startswith("spectre") else 0
            out[f"{f.name}_{len(idx)}"] = r
    return out


# ================================================================ M2: one magnet a side

def dipole_pair(d1, d2, th):
    """arXiv:2612.06383 eq. (2): coupling of two moments that point to (+) or from (-) one corner."""
    r2 = d1 * d1 + d2 * d2 - 2 * d1 * d2 * math.cos(th)
    return (math.cos(th) + 3 * (d1 - d2 * math.cos(th)) * (d2 - d1 * math.cos(th)) / r2) / r2 ** 1.5


def edge_magnets(tiles, b, long_side):
    """Links whose relation is fixed in every lowest state at a corner; closed loops of fixed
    relations that contradict themselves."""
    f = T.from_addresses("x", tiles, 1.0, b)
    pos = {k: T.at(k, 1.0, b) for p in f.polys for k in p}
    nb = defaultdict(set)
    side = defaultdict(list)
    for i, p in enumerate(f.polys):
        for a, c in zip(p, p[1:] + p[:1]):
            nb[a].add(c)
            nb[c].add(a)
            side[frozenset((a, c))].append(i)
    rim = {v for e, t in side.items() if len(t) == 1 for v in e}
    kinds = Counter()
    fixed = {}
    for v, ns in nb.items():
        if v in rim:
            continue
        ns = sorted(ns, key=lambda x: cmath.phase(pos[x] - pos[v]))
        d = []
        for x in ns:
            L = abs(pos[x] - pos[v])
            d.append((L / 4 if long_side and L > 1.5 else L / 2, cmath.phase(pos[x] - pos[v])))
        K = {(i, j): dipole_pair(d[i][0], d[j][0], d[i][1] - d[j][1]) for i in range(len(d)) for j in range(i)}
        best, keep = 1e9, []
        for s in product((1, -1), repeat=len(d)):
            e = sum(k * s[i] * s[j] for (i, j), k in K.items())
            if e < best - 1e-9:
                best, keep = e, [s]
            elif e < best + 1e-9:
                keep.append(s)
        pairs = {(i, j): keep[0][i] * keep[0][j] for i, j in K if len({s[i] * s[j] for s in keep}) == 1}
        ang = tuple(sorted(round(math.degrees((d[(i + 1) % len(d)][1] - d[i][1]) % (2 * math.pi))) for i in range(len(d))))
        kinds[(ang, len(keep) // 2, "fixed" if len(pairs) == len(K) else "free" if not pairs else "part")] += 1
        for (i, j), s in pairs.items():
            fixed[(v, frozenset((ns[i], ns[j])))] = s
    bad, closed = [], 0
    for i, p in enumerate(f.polys):
        n = len(p)
        s = 1
        for k in range(n):
            q = fixed.get((p[k], frozenset((p[k - 1], p[(k + 1) % n]))))
            if q is None:
                s = None
                break
            s *= -q                      # in and out reads as going on round the loop
        if s is not None:
            closed += 1
            if s == -1:
                bad.append(i)
    # every independent contradiction, not only single tiles: union-find with parity over sides
    par, sg = {}, {}

    def find(e):
        path = []
        while par[e] != e:
            path.append(e)
            e = par[e]
        acc = 1
        for q in reversed(path):
            acc *= sg[q]
            sg[q] = acc
            par[q] = e
        return e
    for e in side:
        par[e], sg[e] = e, 1
    clash = 0
    for (v, two), s in fixed.items():
        a, c = two
        e1, e2 = frozenset((v, a)), frozenset((v, c))
        # state = flow along the fixed order of the key; toward v is +1 when the larger key is v
        t1, t2 = (1 if max(e1) == v else -1), (1 if max(e2) == v else -1)
        w = s * t1 * t2
        r1, r2 = find(e1), find(e2)
        g1, g2 = sg[e1] if e1 != r1 else 1, sg[e2] if e2 != r2 else 1
        if r1 == r2:
            clash += g1 * g2 != w
        else:
            par[r1] = r2
            sg[r1] = g1 * g2 * w
    inner = [i for i, p in enumerate(f.polys) if not any(v in rim for v in p)]
    spec = {i for i in inner if (tiles[i]["flip"] if long_side else tiles[i].get("label") == "Gamma2")}
    b_in = [i for i in bad if i in set(inner)]
    magnets = sum(2 if long_side and abs(pos[a] - pos[c]) > 1.5 else 1 for a, c in map(tuple, side))
    return {"tiles": len(tiles), "magnets": magnets, "inner_tiles": len(inner), "inner_special_tiles": len(spec),
            "tile_loops_fully_fixed": closed, "contradicting_tile_loops_inner": len(b_in),
            "contradicting_and_special": len(spec & set(b_in)), "contradictions_found_while_joining": clash,
            "corner_kinds": {f"{a} lowest_states {n} {k}": c for (a, n, k), c in kinds.most_common()}}


def m2(small):
    out = {"hat": edge_magnets(M.address_hats(M.hat_patch(2 if small else 3)), S3, True),
           "spectre": edge_magnets(M.spectre_patch(2 if small else 3), 1.0, False)}
    cell = T.periodic_spectre_cell()
    R = 6 if small else 12
    m = (True, cell["rot"], cell["shift"])
    out["spectre_shape_periodic"] = None
    tiles = []
    for a in range(-R, R + 1):
        for b in range(-R, R + 1):
            s = tuple(a * x + b * y for x, y in zip(cell["t1"], cell["t2"]))
            tiles.append({"flip": False, "rot": 0, "addr": [M.a_add(p, s) for p in M.SPECTRE]})
            tiles.append({"flip": True, "rot": cell["rot"], "addr": [M.a_add(M.m_apply(m, p), s) for p in M.SPECTRE]})
    out["spectre_shape_periodic"] = edge_magnets(tiles, 1.0, False)
    out["hexagon"] = "120 degree corners only: three equal lowest states, nothing fixed, no contradiction (kagome ice, known)"
    return out


# ================================================================ M3 to M5: one spin a tile

def floor_by_name(nm, small):
    if nm == "hat":
        return T.hat_floor(3 if small else 4)
    if nm == "spectre":
        return T.spectre_floor(4)
    if nm == "hexagon":
        return T.hexagon_floor(16)
    if nm == "kite":
        return T.kite_floor(16)
    return T.periodic_spectre_floor(T.periodic_spectre_cell(), 16)


def tile_spins(args):
    nm, small, seed = args
    f = floor_by_name(nm, small)
    ids = f.disc(5.0 if small else 9.0)
    pos = {i: n for n, i in enumerate(ids)}
    nb = [[pos[j] for j in f.nbr[i] if j in pos] for i in ids]
    n = len(ids)
    whole = [len(nb[a]) == len(f.nbr[i]) for a, i in enumerate(ids)]
    bonds = sum(map(len, nb)) // 2
    rng = random.Random(seed)
    s = [rng.choice((1, -1)) for _ in range(n)]
    rnd, ex = rng.random, math.exp

    def sweep(T_, h):
        for i in range(n):
            g = -h
            for j in nb[i]:
                g += s[j]
            d = -2 * s[i] * g              # energy change of a flip, J = 1, E = sum s s - h sum s
            if d <= 0 or rnd() < ex(-d / T_):
                s[i] = -s[i]

    def en():
        return sum(s[i] * s[j] for i in range(n) for j in nb[i]) / 2
    sw = 300 if small else 3000
    betas = [0.05 * k for k in range(1, 21)] + [1 + 0.25 * k for k in range(1, 10)]
    curve, low = [(0.0, 0.0)], 1e9
    for b in betas:
        tot = c = 0
        for t in range(sw):
            sweep(1 / b, 0)
            if t >= sw // 4:
                e = en()
                tot += e
                c += 1
                low = min(low, e)
        curve.append((b, tot / c / n))
    S = math.log(2)
    for (b0, e0), (b1, e1) in zip(curve, curve[1:]):
        S -= (e0 + e1) / 2 * (b1 - b0)
    S += curve[-1][0] * curve[-1][1]
    # not pre-registered: do separate coolings end in the same state? 1 = the same up to turning all over
    ends = [s[:]]
    for r in range(3):
        for i in range(n):
            s[i] = rng.choice((1, -1))
        for b in betas:
            for t in range(sw // 4):
                sweep(1 / b, 0)
        ends.append(s[:])
    core = [a for a in range(n) if whole[a]]
    same = [abs(sum(x[a] * y[a] for a in core)) / len(core) for q, x in enumerate(ends) for y in ends[:q]]
    # the sensor readings
    T_ = 0.3
    ms, free, fc, keep = [], 0, 0, []
    mid = sorted(range(n), key=lambda a: abs(f.centres[ids[a]]))[:8]
    N = 1500 if small else 9000
    inn = [a for a in range(n) if whole[a]]
    corr = [[0] * n for _ in mid]
    cnt = 0
    for t in range(N):
        sweep(T_, 0)
        if t % 2 == 0:
            ms.append(sum(s))
            for a in inn:
                free += sum(s[j] for j in nb[a]) == 0
            fc += len(inn)
            for q, a in enumerate(mid):
                row = corr[q]
                if s[a] > 0:
                    for j in range(n):
                        row[j] += s[j]
                else:
                    for j in range(n):
                        row[j] -= s[j]
            cnt += 1
    chiT = sum(m * m for m in ms) / len(ms) / n
    rows = []
    for q, a in enumerate(mid):
        c2 = [(v / cnt) ** 2 for v in corr[q]]
        rows.append(sum(c2) - 1)
    noise = (n - 1) / cnt
    # not pre-registered: one tile held turned over, against a twin run with the same random numbers
    push = {}
    for Tp in (0.3, 0.6, 1.0):
        rows2 = []
        for rep in range(4 if small else 40):
            for t in range(20):
                sweep(Tp, 0)
            x, y = s[:], s[:]
            a = rng.choice([q for q in inn if abs(f.centres[ids[q]]) < (3 if small else 5)])
            y[a] = -y[a]
            hold = y[a]
            d = c = 0
            for t in range(60):
                for i in range(n):
                    u = rnd()
                    for z in (x, y):
                        g = 0
                        for j in nb[i]:
                            g += z[j]
                        z[i] = 1 if u < 1 / (1 + ex(2 * g / Tp)) else -1
                    if i == a:
                        y[i] = hold
                if t >= 30:
                    d += sum(p != q for p, q in zip(x, y))
                    c += 1
            rows2.append(d / c)
        push[str(Tp)] = sum(rows2) / len(rows2)
    warm = {}
    for Tp in (0.6, 1.0):
        m2_ = c = 0
        for t in range(300 if small else 3000):
            sweep(Tp, 0)
            m2_ += sum(s) ** 2
            c += 1
        warm[str(Tp)] = m2_ / c / n
    H = [0.1, 0.2, 0.5, 1, 1.5, 2, 2.5, 3, 3.5, 4, 4.5, 5, 5.5, 6, 6.5, 7, 7.5, 8]
    mag = []
    for h in H:
        tot = c = 0
        k = 200 if small else 900
        for t in range(k):
            sweep(T_, h)
            if t >= k // 3:
                tot += sum(s[a] for a in inn)
                c += len(inn)
        mag.append((h, tot / c))
    return nm, {"seed": seed, "tiles": n, "touching_pairs": bonds, "inner_mean_neighbours": sum(len(nb[a]) for a in inn) / len(inn),
                "share_inner_with_odd_neighbours": sum(len(nb[a]) % 2 for a in inn) / len(inn),
                "lowest_energy_per_pair": low / bonds, "entropy_left_per_tile": S, "coldest_T": 1 / betas[-1],
                "separate_coolings_agree": same, "T_sensor": T_, "chi_times_T": chiT, "share_free_to_flip": free / fc,
                "tiles_that_feel_one": sum(rows) / len(rows) , "of_which_noise_about": noise,
                "by_start_tile": rows,
                "tiles_changed_by_holding_one_turned": push, "chi_times_T_warmer": warm, "magnetisation": mag}


# ================================================================ sound, optics, polarity

def corner_receivers(nm, small):
    f = floor_by_name(nm, small)
    pts = sorted(f.pos.values(), key=abs)
    R0 = min(f.reach, 12.0)
    k = sum(abs(p) <= R0 for p in pts)
    sc = math.sqrt(k / (math.pi * R0 * R0))          # one receiver per unit area
    pts = [p * sc for p in pts]
    R = 8.0 if small else 15.0
    R = min(R, f.reach * sc)
    return T.bragg_peaks([p for p in pts if abs(p) <= R], R, top=3), R


def optics(args):
    nm, small = args
    R = 9.0 if small else 15.0
    if nm == "penrose":
        f = T.penrose_floor(8 if small else 9)
    elif nm == "random":
        f = T.random_floor(R + 1)
    else:
        f = floor_by_name(nm, small)
    R = min(R, f.reach)
    pts = [c for c in f.centres if abs(c) <= R]
    n = len(pts)
    pk = T.bragg_peaks(pts, R, top=150, pool=3000)
    top = pk[:24]
    ks = top
    tot = sum(i for _, i in ks)
    best = (0, 0)
    step = 1.0 if small else 0.5
    lines = [step * q for q in range(int(180 / step))]
    # a mirror line of the pattern must send the strongest spot onto a spot: try those lines too
    k0 = ks[0][0]
    lines += [math.degrees(cmath.phase(k0) + cmath.phase(k)) / 2 % 180 for k, i in ks]
    for a in lines:
        r = cmath.exp(2j * math.radians(a))
        g = 0
        for k, i in ks:
            g += min(i, T.amp(pts, r * k.conjugate()))
        if g / tot > best[0]:
            best = (g / tot, a)
    strong = [k for k, v in pk if v > 0.01]
    dist = []
    for q in sorted(map(abs, strong)):
        if not dist or q - dist[-1] > 1.2 / R:
            dist.append(q)
    far = sorted(abs(k) for k, v in pk if v > 0.03)
    far = [q for i, q in enumerate(far) if i == 0 or q - far[i - 1] > 1.2 / R]
    out = {"tiles": n, "R": R, "different_distances_over_3pc": len(far), "mirror_overlap_best": best[0], "at_line_deg": best[1], "spots_over_1pc": len(strong),
           "different_distances": len(dist), "distances": dist,
           "strongest_angle_mod_60": math.degrees(cmath.phase(k0)) % 60}
    if nm not in ("penrose", "random", "hexagon"):
        ar = []
        for i in f.disc(f.reach):
            p = [f.pos[v] for v in f.polys[i]]
            z = sum(p) / len(p) - f.centres[i]
            ar.append(cmath.exp(1j * cmath.phase(z)))
        out["mean_arrow"] = abs(sum(ar)) / len(ar)
        out["mean_axis"] = abs(sum(a * a for a in ar)) / len(ar)
        if nm != "kite":
            fl = [f.types[i][0] for i in f.disc(f.reach)]
            out["one_hand_minus_other"] = abs(len(fl) - 2 * sum(fl)) / len(fl)
    if nm not in ("penrose", "random"):
        rp, rr = corner_receivers(nm, small)
        out["corner_receivers"] = {"R": rr, "strongest_false_peak": rp[0][1], "at_abs_k": abs(rp[0][0])}
    # the color one eye sees: tile side 500 nm wide floor, light straight down, eye 30 degrees off
    L = 500.0
    out["color_nm_at_30_deg"] = sorted({round(2 * math.pi * L * 0.5 / d) for d in dist}, reverse=True)
    return nm, out


# ================================================================ gravity

def stiffness_full(f, R):
    ids = set(f.disc(R))
    nodes = {i: f.centres[i] for i in ids}
    links = [(i, j, 1.0) for i in ids for j in f.nbr[i] if j in ids and i < j]
    adj = defaultdict(list)
    for i, j, k in links:
        u = nodes[j] - nodes[i]
        u /= abs(u)
        B = (u.real * u.real, u.real * u.imag, u.real * u.imag, u.imag * u.imag)
        adj[i].append((j, B))
        adj[j].append((i, B))
    rim = [i for i in adj if abs(nodes[i]) > R - 1.6]

    def W(e):
        a, b, g = e
        fx = {i: (a * nodes[i].real + g / 2 * nodes[i].imag, b * nodes[i].imag + g / 2 * nodes[i].real) for i in rim}
        x, _, _ = T.solve(adj, fx, 2, tol=1e-9, itmax=1500)
        return 2 * T.energy(adj, x, 2) / (math.pi * R * R)
    E = [(1, 0, 0), (0, 1, 0), (0, 0, 1)]
    d = [W(e) for e in E]
    C = [[0] * 3 for _ in range(3)]
    for i in range(3):
        C[i][i] = d[i]
        for j in range(i):
            C[i][j] = C[j][i] = (W(tuple(a + b for a, b in zip(E[i], E[j]))) - d[i] - d[j]) / 2
    return C


def lean(C):
    """Sideways lean per unit of sag of a standing wall, worst direction. Compliance from C."""
    def det(m):
        return (m[0][0] * (m[1][1] * m[2][2] - m[1][2] * m[2][1]) - m[0][1] * (m[1][0] * m[2][2] - m[1][2] * m[2][0])
                + m[0][2] * (m[1][0] * m[2][1] - m[1][1] * m[2][0]))
    D = det(C)

    def solve(b):
        return [det([[b[r] if c == k else C[r][c] for c in range(3)] for r in range(3)]) / D for k in range(3)]
    rows = []
    for t in range(0, 180, 3):
        a = math.radians(t)
        c, s = math.cos(a), math.sin(a)
        # push of one unit along (c, s); strain back in that frame: sag along, shear across
        e = solve([-c * c, -s * s, -c * s])
        sag = e[0] * c * c + e[1] * s * s + e[2] * c * s
        sh = 2 * (e[1] - e[0]) * c * s + e[2] * (c * c - s * s)
        rows.append((abs(sh / sag), t, -sag))
    return {"worst_lean": max(rows)[0], "at_deg": max(rows)[1], "sag_most_over_least": max(r[2] for r in rows) / min(r[2] for r in rows)}


def standing(outline):
    p = outline
    if T.poly_area(p) < 0:
        p = p[::-1]
    c = T.poly_centre(p)
    pts = sorted(set((round(z.real, 9), round(z.imag, 9)) for z in p))

    def half(ps):
        o = []
        for q in ps:
            while len(o) > 1 and (o[-1][0] - o[-2][0]) * (q[1] - o[-2][1]) - (o[-1][1] - o[-2][1]) * (q[0] - o[-2][0]) <= 1e-9:
                o.pop()
            o.append(q)
        return o[:-1]
    hull = [complex(*q) for q in half(pts) + half(pts[::-1])]
    s = 1 / math.sqrt(abs(T.poly_area(p)))
    out = []
    for a, b in zip(hull, hull[1:] + hull[:1]):
        u = (b - a) / abs(b - a)
        x = ((c - a) * u.conjugate()).real
        if 1e-9 < x < abs(b - a) - 1e-9:
            out.append(((c - a) * u.conjugate()).imag * s)
    return {"hull_sides": len(hull), "stands_on": len(out), "centre_heights": sorted(out),
            "lowest_over_highest": min(out) / max(out)}


# ---- the kite grid: hexagon centres i*30deg + j*90deg, kite k toward the corner at 60k degrees

STEP = 2 * S3
E30, E90 = cmath.exp(1j * math.pi / 6) * STEP, 1j * STEP


def hat_cells():
    """The eight kites of one hat, read off its exact outline: the grid offset is the one for
    which every kite is wholly in or wholly out and eight are in."""
    v = [complex(x + y / 2, y * S3 / 2) for x, y in M.hat_patch(0)[0]["eis"]]

    def inside(z):
        n = False
        for a, b in zip(v, v[1:] + v[:1]):
            if (a.imag > z.imag) != (b.imag > z.imag) and z.real < a.real + (z.imag - a.imag) / (b.imag - a.imag) * (b.real - a.real):
                n = not n
        return n
    for _ in (0,):
        for off in (complex(a + b / 2, b * S3 / 2) for a in range(-3, 4) for b in range(-3, 4)):
            cells, ok = [], True
            for i in range(-4, 5):
                for j in range(-4, 5):
                    for k in range(6):
                        q = off + i * E30 + j * E90
                        w = cmath.exp(1j * math.pi / 3 * k)
                        kk = [0j, S3 * cmath.exp(-1j * math.pi / 6) * w, 2 * w, S3 * cmath.exp(1j * math.pi / 6) * w]
                        g = sum(kk) / 4
                        ins = {inside(q + g + 0.9 * (z - g)) for z in kk}
                        if len(ins) > 1:
                            ok = False
                            break
                        if ins == {True}:
                            cells.append((i, j, k))
                    if not ok:
                        break
                if not ok:
                    break
            if ok and len(cells) == 8:
                return cells
    raise ValueError("no grid offset fits")


def turn60(c):
    i, j, k = c                       # E30 -> E90, E90 -> E90 - E30
    return (-j, i + j, (k + 1) % 6)


def flip(c):
    i, j, k = c                       # x -> -x: E30 -> E150 = E90 - E30, E90 stays; corner 60k -> 180 - 60k
    return (-i, i + j, (3 - k) % 6)


def triangles(ups):
    """Three kites that share a hexagon corner make one equal-sided triangle."""
    out = []
    for (i, j, up) in ups:
        if up:      # corner to the right of hexagon (i, j): shared with (i+1, j) and (i+1, j-1)
            out += [(i, j, 0), (i + 1, j, 4), (i + 1, j - 1, 2)]
        else:       # corner to the left
            out += [(i, j, 3), (i - 1, j, 1), (i - 1, j + 1, 5)]
    return out


def pieces():
    hexa = [(0, 0, k) for k in range(6)]
    rh = triangles([(0, 0, True), (1, 0, False)])
    ch = triangles([(0, 0, True), (1, 0, False), (0, 1, True), (2, 0, False)])
    return {"hat": hat_cells(), "hexagon": hexa, "rhombus": rh, "chevron": ch}


def orientations(cells, mirror=True):
    out = {}
    for m in ((False, True) if mirror else (False,)):
        c = [flip(x) for x in cells] if m else list(cells)
        for r in range(6):
            i0, j0 = min((x[0], x[1]) for x in c)
            key = tuple(sorted((i - i0, j - j0, k) for i, j, k in c))
            out.setdefault(key, (m, r))
            c = [turn60(x) for x in c]
    return list(out)


def pour(cells, W, n, settled, seed):
    """Pieces one by one in a box W hexagons round, sides joined."""
    rng = random.Random(seed)
    O = orientations(cells)
    full = {}
    top = 0

    def norm(i, j, k):
        q, r = divmod(i, W)
        return (r, j + q * W // 2, k)

    def free(o, i, j):
        for a, b, k in o:
            c = norm(i + a, j + b, k)
            if c in full or 2 * c[1] + c[0] < 0:
                return False
        return True

    def drop(o, i):
        j = top + 6 - i // 2
        while True:
            if free(o, i, j - 1):
                j -= 1
                continue
            mv = [(i - 1, j), (i + 1, j - 1)]          # down left, down right
            rng.shuffle(mv)
            for x, y in mv:
                if free(o, x, y):
                    i, j = x, y
                    break
            else:
                return i, j
    cen = {o: sum((b + a / 2) * STEP + cmath.exp(1j * math.pi / 3 * k).imag * 1.2 for a, b, k in o) / len(o) for o in O}
    for m in range(n):
        if settled:
            best = None
            for o in O:
                for i in range(W):
                    x, y = drop(o, i)
                    h = (y + x / 2) * STEP + cen[o]
                    if best is None or h < best[0] - 1e-9 or (h < best[0] + 1e-9 and rng.random() < 0.3):
                        best = (h, o, x, y)
            _, o, x, y = best
        else:
            o = rng.choice(O)
            x, y = drop(o, rng.randrange(W))
        for a, b, k in o:
            c = norm(x + a, y + b, k)
            full[c] = m
            top = max(top, c[1] + c[0] // 2 + 1)
    # middle of the pile: 15 to 60 per cent of the height the pieces would fill with no gap
    solid = n * len(cells) / (6 * W)
    lo, hi = 0.15 * solid, 0.6 * solid
    box = [(i, j, k) for i in range(W) for j in range(-W, int(2 * solid) + W) for k in range(6) if lo <= j + i / 2 < hi]
    fill = sum(c in full for c in box) / len(box)
    holed = set()
    seen = set()
    for c in box:
        if c in full:
            seen.add(full[c])
    for c in box:
        if c not in full:
            for d in kite_neighbours(c):
                d = norm(*d)
                if d in full:
                    holed.add(full[d])
    return {"fill": fill, "share_with_no_gap_beside": 1 - len(holed & seen) / len(seen), "pieces_in_view": len(seen)}


def kite_neighbours(c):
    i, j, k = c
    # the hexagon across the side at angle 60k - 30 and across the one at 60k + 30
    side = {30: (1, 0), 90: (0, 1), 150: (-1, 1), 210: (-1, 0), 270: (0, -1), 330: (1, -1)}
    a, b = side[(60 * k - 30) % 360], side[(60 * k + 30) % 360]
    # across the side at angle t the corner 60k is seen from the far centre at a new angle
    return [(i, j, (k + 1) % 6), (i, j, (k - 1) % 6), (i + a[0], j + a[1], (k + 2) % 6), (i + b[0], j + b[1], (k - 2) % 6)]


def grow(cells, limit, seed):
    """Fill, always at the empty kite with the fewest ways to fill it. Size at the first dead one."""
    rng = random.Random(seed)
    O = orientations(cells)
    by_kind = defaultdict(list)
    for o in O:
        for a, b, k in o:
            by_kind[k].append(tuple((x - a, y - b, z) for x, y, z in o))
    full, edge, n = set(), {}, 0

    def ways(c):
        i, j, k = c
        r = []
        for o in by_kind[k]:
            q = [(x + i, y + j, z) for x, y, z in o]
            if not any(z in full for z in q):
                r.append(q)
        return r
    q = ways((0, 0, 0))[0]
    while True:
        full.update(q)
        n += 1
        if n >= limit:
            return n, False
        for z in q:
            edge.pop(z, None)
        touched = set()
        for z in q:
            for w in kite_neighbours(z):
                if w not in full:
                    touched.add(w)
        near = {(z[0], z[1]) for z in q}
        for w in edge:
            if any(abs(w[0] - a) + abs(w[1] - b) <= 8 for a, b in near):
                touched.add(w)
        for w in touched:
            edge[w] = ways(w)
            if not edge[w]:
                return n, True
        low = min(len(v) for v in edge.values())
        c = [w for w in edge if len(edge[w]) == low]
        # among equals the one nearest the start, so that the patch stays round
        c.sort(key=lambda w: (abs(w[0] * E30 + w[1] * E90), w))
        q = rng.choice(edge[c[0]])


def gravity_job(args):
    kind, nm, small, seed = args
    P = pieces()
    if kind == "pour":
        W = 12 if small else 24
        r = [pour(P[nm], W, (60 if small else 600), False, seed + s) for s in range(1 if small else 4)]
    elif kind == "settled":
        W = 8 if small else 12
        r = [pour(P[nm], W, (40 if small else 130), True, seed + s) for s in range(1 if small else 2)]
    else:
        lim = 60 if small else 400
        g = [grow(P[nm], lim, seed + s) for s in range(20 if small else 200)]
        z = sorted(n for n, _ in g)
        return kind, nm, {"growths": len(g), "median_tiles_at_first_dead_kite": z[len(z) // 2], "largest": z[-1],
                          "stuck": sum(d for _, d in g), "limit": lim}
    return kind, nm, {"runs": len(r), "fill": sum(x["fill"] for x in r) / len(r), "fill_by_run": [x["fill"] for x in r],
                      "share_with_no_gap_beside": sum(x["share_with_no_gap_beside"] for x in r) / len(r)}


# ================================================================ main

def job(a):
    kind, x = a
    t = time.time()
    r = {"spins": tile_spins, "optics": optics, "gravity": gravity_job}[kind](x) if kind in ("spins", "optics", "gravity") else \
        ("M1", m1(x)) if kind == "m1" else ("M2", m2(x)) if kind == "m2" else lean_job(x)
    return kind, r, round(time.time() - t, 1)


def lean_job(x):
    nm, small = x
    C = stiffness_full(floor_by_name(nm, small), 6.0 if small else 10.0)
    return nm, dict(lean(C), C=C)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--small", action="store_true")
    ap.add_argument("--jobs", type=int, default=4)
    a = ap.parse_args(argv)
    sm = a.small
    t0 = time.time()
    F = ["hat", "spectre", "spectre_shape_periodic", "hexagon", "kite"]
    jobs = [("m1", sm), ("m2", sm)] + [("spins", (n, sm, 0)) for n in F[:4]]
    jobs += [("spins", (n, sm, sd)) for sd in ((1,) if sm else (1, 2, 3)) for n in ("hat", "spectre", "hexagon")]
    jobs += [("optics", (n, sm)) for n in F + ["penrose", "random"]] + [("lean", (n, sm)) for n in F]
    jobs += [("gravity", (k, n, sm, 0)) for k in ("settled", "pour", "grow") for n in ("hat", "hexagon", "rhombus", "chevron")]
    out = {k: {} for k in ("tile_spins", "tile_spins_other_seeds", "optics", "wall_lean", "pour", "settled", "grow")}
    secs = {}
    with Pool(a.jobs) as pool:
        for kind, r, s in pool.imap_unordered(job, jobs):
            if kind in ("m1", "m2"):
                out[r[0]] = r[1]
                secs[kind] = s
            elif kind == "gravity":
                out[r[0]][r[1]] = r[2]
                secs[f"{r[0]} {r[1]}"] = s
            elif kind == "spins" and r[1]["seed"]:
                few = {k: v for k, v in r[1].items() if k not in ("by_start_tile",)}
                out["tile_spins_other_seeds"].setdefault(r[0], []).append(few)
                out["tile_spins_other_seeds"][r[0]].sort(key=lambda q: q["seed"])
            else:
                key = {"spins": "tile_spins", "optics": "optics", "lean": "wall_lean"}[kind]
                out[key][r[0]] = r[1]
                secs[f"{key} {r[0]}"] = s
    out["stands_on"] = {
        "hat": standing([complex(x + y / 2, y * S3 / 2) for x, y in M.hat_patch(0)[0]["eis"]]),
        "spectre": standing([T.at(p) for p in M.SPECTRE]),
        "hexagon": standing([XI ** k for k in range(6)])}
    print({k: s for k, s in sorted(secs.items(), key=lambda q: -q[1])[:8]})
    p = emlib.write_run("monotile_physics" + ("_small" if sm else ""), 0,
                        {"prereg": "docs/prereg/prereg_monotile_physics_2026-12-29.json"}, out, None, None, None, None, strict_json=True)
    print(p, round(time.time() - t0, 1), "s")
    return out


if __name__ == "__main__":
    main()

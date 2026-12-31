"""monotile_lift -- the hat and the spectre walked back to four dimensions, and one 3D tile.
CC0. Co-authored. Stdlib only. EXPERIMENTAL. Predictions: docs/prereg/prereg_monotile_2026-12-29.json.

Every vertex of either floor is a whole-number point (u, w) of a 4D lattice (exact/monotile.py).
Two flat views of that point:
    seen     x  = u + b i w          b = sqrt 3 (hat), 1 (spectre)
    hidden   x* = u + c w            c is the one complex number that keeps x* bounded
Here c is not fitted. It is read off the exact growth step and then checked on the patch.

  python3 experiments/monotile_lift.py [--small]
"""
import cmath
import math
import random
import sys
import time
from collections import defaultdict
from fractions import Fraction
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import emlib  # noqa: E402
from exact import biprism as B3  # noqa: E402
from exact import monotile as M  # noqa: E402
from toolkit import tilings as T  # noqa: E402

PHI = (1 + math.sqrt(5)) / 2
S15 = math.sqrt(15)
XI = T.XI


def cw_hat(sign=1):
    return (1 + sign * math.sqrt(5)) / 2 - XI


def cw_spectre(sign=1):
    r = 1 - sign * S15 / 5
    return -(1 + r * XI) / (1 - 2 * r * XI)


def u_w(p):
    return p[0] + p[1] * XI, p[2] + p[3] * XI


def star(p, c):
    u, w = u_w(p)
    return u + c * w


# ---------------------------------------------------------------- whole-number bookkeeping

def hermite(vs):
    """Echelon basis of the integer span of 4-vectors."""
    rows, out = [list(v) for v in vs if any(v)], []
    for col in range(4):
        while True:
            nz = [r for r in rows if r[col]]
            if len(nz) <= 1:
                break
            p = min(nz, key=lambda r: abs(r[col]))
            for r in rows:
                if r is not p and r[col]:
                    q = r[col] // p[col]
                    for i in range(4):
                        r[i] -= q * p[i]
            rows = [r for r in rows if any(r)]
        nz = [r for r in rows if r[col]]
        if nz:
            out.append(tuple(nz[0]))
            rows = [r for r in rows if r is not nz[0]]
    return out


def member(v, basis):
    v = list(v)
    for b in basis:
        col = next(i for i in range(4) if b[i])
        if v[col] % b[col]:
            return False
        q = v[col] // b[col]
        for i in range(4):
            v[i] -= q * b[i]
    return not any(v)


def hull(ps):
    ps = sorted(set((p.real, p.imag) for p in ps))

    def half(it):
        h = []
        for p in it:
            while len(h) > 1 and (h[-1][0] - h[-2][0]) * (p[1] - h[-2][1]) - (h[-1][1] - h[-2][1]) * (p[0] - h[-2][0]) <= 0:
                h.pop()
            h.append(p)
        return h[:-1]
    return [complex(*p) for p in half(ps) + half(ps[::-1])]


def inside(h, z, slack=0.0):
    return all(((b - a).conjugate() * (z - a)).imag >= -slack * abs(b - a) for a, b in zip(h, h[1:] + h[:1]))


# ---------------------------------------------------------------- L4: the growth step

def spectre_quads(n):
    qs = [list(M.KEYS)]
    I = (False, 0, (0, 0, 0, 0))
    for _ in range(n):
        q = qs[-1]
        ts, tot = [I], 0
        for ang, frm, to in M.T_RULES:
            tot += ang
            rot = (False, tot % 12, (0, 0, 0, 0))
            ts.append((False, tot % 12, M.a_sub(M.m_apply(ts[-1], q[frm]), M.m_apply(rot, q[to]))))
        ts = [M.m_mul((True, 0, (0, 0, 0, 0)), t) for t in ts]
        qs.append([M.m_apply(ts[6], q[2]), M.m_apply(ts[5], q[1]), M.m_apply(ts[3], q[2]), M.m_apply(ts[0], q[1])])
    return qs


def growth_matrix(c_big, c_small, s, unit=1):
    """2x2 matrix over Z[xi] that multiplies u + c_big w by s and u + c_small w by 1/s (times unit).
    Returns the entries and how far each is from a whole Eisenstein number."""
    # rows of P are the two functionals; M = P^-1 diag P
    d = c_small - c_big
    l1, l2 = s * unit, unit / s
    m = [[(c_small * l1 - c_big * l2) / d, (c_small * c_big * l1 - c_big * c_small * l2) / d],
         [(l2 - l1) / d, (c_small * l2 - c_big * l1) / d]]
    out, miss = [], 0
    for z in (m[0][0], m[0][1], m[1][0], m[1][1]):
        y = z.imag / XI.imag
        x = z.real - y / 2
        e = (round(x), round(y))
        miss = max(miss, abs(e[0] + e[1] * XI - z))
        out.append(e)
    return out, miss


def apply_matrix(m, p):
    u, w = (p[0], p[1]), (p[2], p[3])
    a, b, c, d = m
    x = M.e_add(M.e_mul(a, u), M.e_mul(b, w))
    y = M.e_add(M.e_mul(c, u), M.e_mul(d, w))
    return (*x, *y)


def growth_step(level_hat):
    out = {}
    # hat: offsets between two hats that sit at the same place in two sister supertiles
    seqs = defaultdict(list)
    for n in range(level_hat + 1):
        t = M.address_hats(M.hat_patch(n))
        if n == 0:
            continue
        # walk order: child after child, so tile counts per child give the first hat of each
        pos, first = 0, defaultdict(list)
        for k in HKIDS:
            first[(k, t[pos]["flip"], t[pos]["rot"])].append(pos)
            pos += SIZES[n - 1][k]
        # sister supertiles of the same kind lying the same way round
        seqs["first"].append([M.a_sub(t[p]["addr"][0], t[ps[0]]["addr"][0])
                              for _, ps in sorted(first.items()) for p in ps[1:]])
    v = seqs["first"]
    rows = [[tuple(v[n + 2][j][i] - 3 * v[n + 1][j][i] + v[n][j][i] for i in range(4)) for j in range(len(v[n]))]
            for n in range(len(v) - 2)]
    m, miss = growth_matrix(cw_hat(-1), cw_hat(1), PHI ** 2)
    out["hat"] = {"recurrence": "v(n+2) = 3 v(n+1) - v(n)", "left_over": rows, "holds": all(not any(x) for r in rows for x in r),
                  "offsets": v, "matrix_over_Z[xi]": m, "matrix_rounding": miss, "stretch": PHI ** 2,
                  "matrix_moves_offsets": [all(apply_matrix(m, a) == b for a, b in zip(v[n], v[n + 1])) for n in range(len(v) - 1)]}
    q = spectre_quads(12)
    d = [[M.a_sub(x, k[0]) for x in k[1:]] for k in q]
    rows = [[tuple(d[n + 4][j][i] - 8 * d[n + 2][j][i] + d[n][j][i] for i in range(4)) for j in range(3)] for n in range(9)]
    lam = 4 + S15
    best = None
    for k in range(6):
        mm, mi = growth_matrix(cw_spectre(-1), cw_spectre(1), lam, XI ** k)
        moved = [all(apply_matrix(mm, a) == b for a, b in zip(d[n], d[n + 2])) for n in range(0, 10, 2)]
        if best is None or sum(moved) > sum(best[3]):
            best = (k, mm, mi, moved)
    out["spectre"] = {"recurrence": "v(n+4) = 8 v(n+2) - v(n)", "left_over": rows, "holds": all(not any(x) for r in rows for x in r),
                      "matrix_over_Z[xi]_two_steps": best[1], "extra_turn_deg": 60 * best[0], "matrix_rounding": best[2],
                      "stretch_two_steps": lam, "matrix_moves_offsets": best[3],
                      "first_offsets": [x[0] for x in d[:8]]}
    return out


HKIDS = [(r[0] if len(r) == 1 else r[2] if len(r) == 4 else r[4]) for r in
         (M.PATCH_RULES[i] for i in M.SUPER_CHILDREN["H"])]


def _sizes(n):
    kid = {k: [(r[0] if len(r) == 1 else r[2] if len(r) == 4 else r[4]) for r in (M.PATCH_RULES[i] for i in c)]
           for k, c in M.SUPER_CHILDREN.items()}
    s = [{"H": 4, "T": 1, "P": 2, "F": 2}]
    for _ in range(n):
        s.append({k: sum(s[-1][c] for c in kid[k]) for k in kid})
    return s


SIZES = _sizes(8)


# ---------------------------------------------------------------- L2, L3, L5, L6

def bounded(patches, c, b):
    rows = []
    for tiles in patches:
        ps = {p for t in tiles for p in t["addr"]}
        xs, hs = [T.at(p, 1, b) for p in ps], [star(p, c) for p in ps]
        mx, mh = sum(xs) / len(xs), sum(hs) / len(hs)
        rows.append({"tiles": len(tiles), "seen_radius": max(abs(x - mx) for x in xs),
                     "hidden_radius": max(abs(h - mh) for h in hs)})
    return rows


def window_test(tiles, pick, c, b, mid, reach, inner):
    """Learn each orientation's window from the inner disc, then say which lattice points of the
    ring outside it carry a tile of that kind. Returns hits, false alarms and misses."""
    by = defaultdict(list)
    for t in tiles:
        if pick(t):
            by[t["rot"]].append(t["addr"][0])
    tot = defaultdict(int)
    nn = defaultdict(int)
    shapes = {}
    for r, ps in sorted(by.items()):
        def seen(p):
            return T.at(p, 1, b) - mid
        near = [p for p in ps if abs(seen(p)) <= inner]
        nearset, taught, asked = set(near), [], []
        ring = {p for p in ps if inner < abs(seen(p)) <= reach}
        if len(near) < 12:
            continue
        L = hermite([M.a_sub(p, near[0]) for p in ps])
        h = hull([star(p, c) for p in near])
        cen = sum(h) / len(h)
        rad = max(abs(z - cen) for z in h) + 0.02
        # x - x* = (b i - c) w : run over w, then over the few u that put x* in the window
        k = b * 1j - c
        W = int((reach + rad + abs(mid - cen)) / abs(k) * 1.16) + 2
        w0 = (mid - cen) / k
        wy0 = round(w0.imag / XI.imag)
        for wy in range(wy0 - W, wy0 + W + 1):
            wx0 = round(w0.real - wy / 2)
            for wx in range(wx0 - W, wx0 + W + 1):
                w = wx + wy * XI
                if abs((w - w0) * k) > reach + rad:
                    continue
                uc = cen - c * w
                uy0 = round(uc.imag / XI.imag)
                for uy in range(uy0 - 2, uy0 + 3):
                    ux0 = round(uc.real - uy / 2)
                    for ux in range(ux0 - 2, ux0 + 3):
                        z = ux + uy * XI + c * w
                        if abs(z - cen) > rad:
                            continue
                        p = (ux, uy, wx, wy)
                        if abs(seen(p)) > reach or not member(M.a_sub(p, near[0]), L):
                            continue
                        if abs(seen(p)) <= inner:
                            taught.append((z, p in nearset))
                            continue
                        asked.append((z, p in ring))
                        tot["lattice_points_in_reach"] += 1
                        say, is_ = inside(h, z, 1e-9), p in ring
                        tot["hit" if say and is_ else "false_alarm" if say else "miss" if is_ else "right_no"] += 1
        for z, is_ in asked:
            say = min(taught, key=lambda t: abs(t[0] - z))[1]
            nn["hit" if say and is_ else "false_alarm" if say else "miss" if is_ else "right_no"] += 1
        a = T.poly_area(h)
        shapes[r] = {"learned_from": len(near), "hull_corners": len(h), "hull_area": a,
                     "lattice_index_in_Z4": abs(math.prod(x[i] for i, x in enumerate(L))) if len(L) == 4 else None,
                     "centre": [cen.real, cen.imag], "corners": [[z.real, z.imag] for z in h]}
    hit = tot["hit"]
    return {"counts": dict(tot), "precision": hit / max(1, hit + tot["false_alarm"]),
            "recall": hit / max(1, hit + tot["miss"]), "windows": shapes,
            "L3b": {"status": "EXPLORE, added after L3 was read: no window shape assumed, each lattice point is called "
                              "by its nearest already-seen neighbour in the hidden view", "counts": dict(nn),
                    "precision": nn["hit"] / max(1, nn["hit"] + nn["false_alarm"]),
                    "recall": nn["hit"] / max(1, nn["hit"] + nn["miss"]),
                    "base_rate": (nn["hit"] + nn["miss"]) / max(1, sum(nn.values()))}}


def overlap_vs_hidden(tiles, c, b, mid, R, tmax, seeds=6):
    where = {(t["addr"][0], t["rot"], t["flip"]) for t in tiles}
    inn = [t for t in tiles if abs(T.at(t["addr"][0], 1, b) - mid) <= R - tmax]
    st = sorted(inn, key=lambda t: abs(T.at(t["addr"][0], 1, b) - mid))[:seeds]
    seen, rows = set(), []
    for s in st:
        for t in tiles:
            if t["rot"] != s["rot"] or t["flip"] != s["flip"]:
                continue
            d = M.a_sub(t["addr"][0], s["addr"][0])
            x = abs(T.at(d, 1, b))
            if not 0 < x <= tmax or d in seen:
                continue
            seen.add(d)
            n = sum((M.a_add(q["addr"][0], d), q["rot"], q["flip"]) in where for q in inn)
            rows.append((abs(star(d, c)), n / len(inn), x))
    rows.sort()
    from toolkit.spectrum import correlation, ranks
    hid, ov, vis = zip(*rows)
    return {"shifts": len(rows), "tiles": len(inn),
            "rank_corr_overlap_hidden_length": correlation(ranks(hid), ranks(ov)),
            "rank_corr_overlap_visible_length": correlation(ranks(vis), ranks(ov)),
            "smallest_hidden": [{"hidden": h, "overlap": o, "visible": v} for h, o, v in rows[:6]],
            "largest_hidden": [{"hidden": h, "overlap": o, "visible": v} for h, o, v in rows[-3:]]}


def inverse4(A):
    n = 4
    a = [list(map(float, r)) + [float(i == j) for j in range(n)] for i, r in enumerate(A)]
    for i in range(n):
        p = max(range(i, n), key=lambda r: abs(a[r][i]))
        a[i], a[p] = a[p], a[i]
        d = a[i][i]
        a[i] = [x / d for x in a[i]]
        for r in range(n):
            if r != i:
                f = a[r][i]
                a[r] = [x - f * y for x, y in zip(a[r], a[i])]
    return [r[n:] for r in a]


def predicted_peaks(points_addr, c, b, mid, area, R, kmax=12.0, box=9):
    """k from the dual of Z^4 alone. No search in the data; unit = sqrt(tile area)."""
    cols = [(1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1)]
    A = [[0.0] * 4 for _ in range(4)]
    for j, e in enumerate(cols):
        x, h = T.at(e, 1, b), star(e, c)
        A[0][j], A[1][j], A[2][j], A[3][j] = x.real, x.imag, h.real, h.imag
    inv = inverse4(A)          # rows: k = 2 pi A^-T n
    s = math.sqrt(area)
    cand = []
    rg = range(-box, box + 1)
    for n0 in rg:
        for n1 in rg:
            for n2 in rg:
                for n3 in rg:
                    n = (n0, n1, n2, n3)
                    k = complex(sum(inv[j][0] * n[j] for j in range(4)), sum(inv[j][1] * n[j] for j in range(4))) * 2 * math.pi
                    if not 0.5 < abs(k) * s <= kmax or k.imag < 0 or (k.imag == 0 and k.real < 0):
                        continue
                    h = complex(sum(inv[j][2] * n[j] for j in range(4)), sum(inv[j][3] * n[j] for j in range(4))) * 2 * math.pi
                    cand.append((abs(h), k, n))
    cand.sort(key=lambda t: t[0])
    big = [z for z in (T.at(p, 1, b) - mid for p in points_addr) if abs(z) <= R * s]
    small = [z for z in big if abs(z) <= R * s / 2]
    rows = [{"n": list(n), "hidden_k": h, "abs_k": abs(k) * s, "I_over_N2": T.amp(big, k), "at_half_window": T.amp(small, k)}
            for h, k, n in cand[:10]]
    rng = random.Random(0)
    off = [T.amp(big, cmath.rect(rng.uniform(2, kmax) / s, rng.uniform(0, math.pi))) for _ in range(200)]
    return {"predicted": rows, "random_k_median": sorted(off)[100], "random_k_max": max(off), "N": len(big)}


def class_peaks(tiles, pick, c, b, mid, area, R, kmax=12.0, box=6):
    """L6b, added AFTER L6 was read (EXPLORE): the same computation for one orientation of one
    kind of tile, with the dual of that class's own 4D lattice."""
    by = defaultdict(list)
    for t in tiles:
        if pick(t):
            by[t["rot"]].append(t["addr"][0])
    ps = max(by.values(), key=len)
    L = hermite([M.a_sub(p, ps[0]) for p in ps])
    A = [[0.0] * 4 for _ in range(4)]
    for j, e in enumerate(L):
        x, h = T.at(e, 1, b), star(e, c)
        A[0][j], A[1][j], A[2][j], A[3][j] = x.real, x.imag, h.real, h.imag
    inv, s = inverse4(A), math.sqrt(area)
    # reduce the dual basis so a small box reaches the small hidden wave numbers
    D = [[2 * math.pi * inv[j][i] for i in range(4)] for j in range(4)]
    wt = (0.25, 0.25, 1.0, 1.0)

    def nrm(v):
        return sum(q * x * x for q, x in zip(wt, v))
    moved = True
    while moved:
        moved = False
        for i in range(4):
            for j in range(4):
                if i != j:
                    q = round(sum(w * x * y for w, x, y in zip(wt, D[i], D[j])) / nrm(D[j]))
                    if q:
                        t = [x - q * y for x, y in zip(D[i], D[j])]
                        if nrm(t) < nrm(D[i]) - 1e-12:
                            D[i], moved = t, True
    cand = []
    rg = range(-box, box + 1)
    for n0 in rg:
        for n1 in rg:
            for n2 in rg:
                for n3 in rg:
                    v = [n0 * D[0][i] + n1 * D[1][i] + n2 * D[2][i] + n3 * D[3][i] for i in range(4)]
                    k = complex(v[0], v[1])
                    if 0.5 < abs(k) * s <= kmax and (k.imag > 0 or (k.imag == 0 and k.real > 0)):
                        cand.append((math.hypot(v[2], v[3]), k))
    cand.sort(key=lambda t: t[0])
    big = [z for z in (T.at(p, 1, b) - mid for p in ps) if abs(z) <= R * s]
    small = [z for z in big if abs(z) <= R * s / 2]
    rows = [{"hidden_k": h, "abs_k": abs(k) * s, "I_over_N2": T.amp(big, k), "at_half_window": T.amp(small, k)}
            for h, k in cand[:10]]
    rng = random.Random(1)
    off = sorted(T.amp(big, cmath.rect(rng.uniform(2, kmax) / s, rng.uniform(0, math.pi))) for _ in range(200))
    return {"status": "EXPLORE, after L6", "N": len(big), "predicted": rows, "random_k_median": off[100], "random_k_max": off[-1]}


def control_a(cell):
    """The same tile, repeating: its shifts span a plane of whole-number points (a rational cut)."""
    L = hermite([cell["t1"], cell["t2"]])
    q = [M.e_div((-t[0], -t[1]), (t[2], t[3])) for t in (cell["t1"], cell["t2"])]
    return {"shift_lattice_rank": len(L), "basis": L,
            "ratio_c_from_each_shift": [[str(x) for x in z] for z in q],
            "one_c_kills_both": q[0] == q[1],
            "reading": "a plane through whole-number points: the hidden view of the shifts is a point, so the floor repeats"}


# ---------------------------------------------------------------- 3D

def biprism_block(small):
    rng = random.Random(0)
    lay = range(-6, 8)

    def probe(cs, n):
        got = defaultdict(int)
        while sum(v for k, v in got.items() if k != "face") < n:
            p = tuple(Fraction(rng.randrange(-9999, 9999), q) for q in (997, 991, 4999))
            k = B3.cover(p, lay, cs)
            got["face" if k is None else k] += 1
        return dict(got)
    n = 60 if small else 400
    out = {"V_E_F_chi": list(B3.euler()), "cover_counts": {str(k): v for k, v in probe(B3.RIGHT, n).items()},
           "cover_counts_swapped_turn": {str(k): v for k, v in probe(B3.SWAPPED, n // 2).items()},
           "common_shift_index_by_layers": [int(B3.common_index(m)) for m in range(6)]}
    # P01: the screw maps layer m onto layer m + 1, checked on the corners of the tiles near the axis
    def layer(m):
        s = set()
        for i in range(-3, 4):
            for j in range(-3, 4):
                off = B3.sub(B3.add(B3.mul(i, B3.A), B3.mul(j, B3.B)), B3.C)
                for v in B3.VERTS:
                    s.add(B3.add(B3.turn(B3.add(off, v), m), (0, 0, m * B3.H)))
        return s
    screw = all({B3.add(B3.turn(p, 1), (0, 0, B3.H)) for p in layer(m)} == layer(m + 1) for m in range(-2, 3))
    out["screw_maps_layer_to_next"] = screw
    # plain lift: does moving straight up by k layers land layer 0 on layer k? compare lattices exactly
    out["straight_up_lands"] = [B3.common_index(k) == 1 for k in range(1, 5)]
    # F05 in layers: seam-limited heat through shared upright faces, layer by layer
    def tri(p, q, r):
        c = B3.cross(B3.sub(q, p), B3.sub(r, p))
        return math.sqrt(float(B3.dot(c, c))) / 2
    ga, gb = tri(B3.O, B3.B, B3.C), tri(B3.O, B3.A, B3.D)
    area = float(B3.A[0] * B3.B[1])

    def tensor(m):
        a, b = B3.turn(B3.A, m), B3.turn(B3.B, m)
        return [sum(g * float(t[i] * t[j]) for g, t in ((ga, a), (gb, b))) / area for i, j in ((0, 0), (1, 1), (0, 1))]
    rows = []
    for n_l in (1, 2, 4, 8, 16, 32):
        t = [sum(x) / n_l for x in zip(*(tensor(m) for m in range(n_l)))]
        mid, d = (t[0] + t[1]) / 2, math.hypot((t[0] - t[1]) / 2, t[2])
        rows.append({"layers": n_l, "anisotropy": (mid + d) / (mid - d) - 1})
    out["heat_in_the_layers"] = rows
    # peaks: along the stack, and for one in-layer wave number of layer 0
    (p, q), (r, s) = [[float(x) for x in v] for v in B3._dual([B3.A[:2], B3.B[:2]])]
    g = 2 * math.pi * complex(p + r, q + s)

    def stack(k, kz, n_l):
        """Intensity / N^2: only layers whose turned lattice also has k contribute."""
        z = 0
        for m in range(n_l):
            km = k * cmath.exp(1j * m * math.atan2(float(B3.B[1]), float(B3.B[0])))
            a = (km.real * float(B3.A[0]) + km.imag * float(B3.A[1])) / (2 * math.pi)
            b = (km.real * float(B3.B[0]) + km.imag * float(B3.B[1])) / (2 * math.pi)
            if abs(a - round(a)) < 1e-9 and abs(b - round(b)) < 1e-9:
                z += cmath.exp(1j * kz * m * float(B3.H))
        return abs(z / n_l) ** 2
    out["peak_along_stack"] = [stack(0, 2 * math.pi / float(B3.H), n) for n in (4, 16, 64)]
    out["peak_in_layer"] = [stack(g, 0.0, n) for n in (4, 16, 64)]
    return out


def main(argv):
    small = "--small" in argv
    t0 = time.time()
    lh, ls = (3, 4) if small else (4, 5)
    out = {}
    hats = [M.address_hats(M.hat_patch(n)) for n in (lh - 1, lh)]
    specs = [M.spectre_patch(n) for n in (ls - 2, ls)]     # same handedness at every other level
    # the spectre's levels alternate handedness (each step is drawn through a mirror x -> -x,
    # which sends (u, w) to (-conj u, conj w) and so sends c to -conj c)
    c = {"hat": cw_hat(1), "spectre": cw_spectre(1) if ls % 2 == 0 else -cw_spectre(1).conjugate()}
    out["hidden_ratio"] = {"hat": {"c": [c["hat"].real, c["hat"].imag], "exact": "phi - xi"},
                           "spectre": {"c": [c["spectre"].real, c["spectre"].imag],
                                       "exact": "-(1 + r xi)/(1 - 2 r xi), r = 1 - sqrt(15)/5, seen in the mirror (-conj c) at odd levels"}}
    out["L2"] = {"hat": bounded(hats, c["hat"], T.S3), "spectre": bounded(specs, c["spectre"], 1.0)}
    out["L2_wrong_ratio"] = {"hat": bounded(hats, cw_hat(-1), T.S3)}
    out["L4"] = growth_step(3 if small else 4)
    print("L2 L4", round(time.time() - t0, 1), flush=True)
    A = {"hat": 8 * T.S3, "spectre": T.poly_area([T.at(p) for p in M.SPECTRE][::1])}
    for name, tiles, b, pick in (("hat", hats[1], T.S3, lambda t: t["flip"]),
                                 ("spectre", specs[1], 1.0, lambda t: t["label"] == "Gamma2")):
        f = T.from_addresses(name, tiles, 1.0, b)
        s = math.sqrt(abs(A[name]))
        # the deepest tile's centre, back in edge units
        i = min(range(len(f.centres)), key=lambda j: abs(f.centres[j]))
        mid = T.poly_centre([T.at(p, 1, b) for p in f.polys[i]])
        reach = f.reach * s - 4
        out[f"{name}_rank"] = {"vertex_address_rank": len(hermite([M.a_sub(p, tiles[0]["addr"][0]) for t in tiles[:200] for p in t["addr"]])),
                               "reach_in_edges": reach}
        near = [t for t in tiles if abs(T.at(t["addr"][0], 1, b) - mid) <= reach]
        out[f"{name}_L3"] = window_test(near, pick, c[name], b, mid, reach, reach * 0.6)
        out[f"{name}_L5"] = overlap_vs_hidden(near, c[name], b, mid, min(reach, (14 if small else 26) * s), (6 if small else 12) * s)
        out[f"{name}_L6"] = predicted_peaks([t["addr"][0] for t in near], c[name], b, mid, abs(A[name]),
                                            min(reach / s, 14 if small else 28), box=5 if small else 7)
        out[f"{name}_L6b"] = class_peaks(near, pick, c[name], b, mid, abs(A[name]), min(reach / s, 14 if small else 28))
        print(name, round(time.time() - t0, 1), flush=True)
    # the hat as a self-similar pattern plus a bounded wobble: x = al (u + c' w) + be (u + c w)
    c1, c2, g = cw_hat(-1), cw_hat(1), 1j * T.S3
    be = (g - c1) / (c2 - c1)
    d1, d2 = cw_spectre(-1), cw_spectre(1)
    bs = (1j - d1) / (d2 - d1)
    out["wobble"] = {"hat_hidden_share_over_growing_share": abs(be / (1 - be)),
                     "spectre_hidden_share_over_growing_share": abs(bs / (1 - bs)),
                     "reading": "0 would mean the drawn floor is exactly self-similar"}
    out["control_A"] = control_a(T.periodic_spectre_cell())
    out["biprism_3d"] = biprism_block(small)
    out["slab_3d"] = {"strength": "WEAK", "reading": "a stack of hat floors: the 2D result times a plain repeat along the height"}
    L = out
    v = {"L1": {"verdict": "HOLDS" if L["hat_rank"]["vertex_address_rank"] == L["spectre_rank"]["vertex_address_rank"] == 4 else "BREAKS"}}

    def grew(rows):
        return rows[1]["hidden_radius"] / rows[0]["hidden_radius"], rows[1]["seen_radius"] / rows[0]["seen_radius"]
    for nm in ("hat", "spectre"):
        a, b_ = grew(L["L2"][nm])
        x = {"L2": {"verdict": "HOLDS" if a < 1.15 else "BREAKS", "reading": f"hidden radius x{a:.3f} while the floor grows x{b_:.2f}"}}
        w = L[f"{nm}_L3"]
        n_w = w["counts"].get("lattice_points_in_reach", 0)
        good = w["precision"] >= 0.9 and w["recall"] >= 0.9
        x["L3"] = {"verdict": "HOLDS" if (good if nm == "hat" else w["precision"] < 0.9) else "BREAKS",
                   "reading": f"convex window: precision {w['precision']:.3f}, recall {w['recall']:.3f}, counts {w['counts']}"}
        if not n_w:
            x["L3"] = {"verdict": "NOT_RUN", "reading": "too few tiles in this window to learn from"}
        g_ = L["L4"][nm]
        x["L4"] = {"verdict": "HOLDS" if g_["holds"] else "BREAKS", "reading": g_["recurrence"]}
        ok = g_["holds"] and g_["matrix_rounding"] < 1e-6 and all(g_["matrix_moves_offsets"])
        x["F18_P03_boost"] = {"verdict": "HOLDS" if ok else "BREAKS",
                              "reading": "whole-number step, one plane x s, the other x 1/s, product kept; algebra only, no spacetime"}
        r = L[f"{nm}_L5"]["rank_corr_overlap_hidden_length"]
        x["L5"] = {"verdict": "HOLDS" if r <= -0.9 else "BREAKS",
                   "reading": f"rank correlation {r:.3f} with hidden length, {L[f'{nm}_L5']['rank_corr_overlap_visible_length']:.3f} with visible length"}
        pk = L[f"{nm}_L6"]["predicted"]
        x["L6"] = {"verdict": "HOLDS" if all(p["I_over_N2"] > 0.02 and 0.8 <= p["I_over_N2"] / p["at_half_window"] <= 1.25 for p in pk) else "BREAKS",
                   "reading": f"ten computed peaks: {min(p['I_over_N2'] for p in pk):.3f} to {max(p['I_over_N2'] for p in pk):.3f} of N^2; "
                              f"random directions median {L[f'{nm}_L6']['random_k_median']:.5f}"}
        v[nm] = x
    b3 = L["biprism_3d"]
    v["3D"] = {"D1": {"verdict": "HOLDS" if set(b3["cover_counts"]) <= {"1", "face"} else "BREAKS", "reading": str(b3["cover_counts"])},
               "D2": {"verdict": "HOLDS" if b3["screw_maps_layer_to_next"] and not any(b3["straight_up_lands"]) else "BREAKS",
                      "reading": "screw yes, straight lift no"},
               "D3": {"verdict": "HOLDS" if b3["common_shift_index_by_layers"] == [5 ** m for m in range(6)] else "BREAKS",
                      "reading": str(b3["common_shift_index_by_layers"])},
               "D4": {"verdict": "HOLDS" if b3["V_E_F_chi"][3] == 2 else "BREAKS", "reading": str(b3["V_E_F_chi"])},
               "Chair44": {"verdict": "NOT_RUN", "reading": "arXiv:2609.19214, not refereed, not built here"}}
    out["verdicts"] = v
    path = emlib.write_run("monotile_lift" + ("_small" if small else ""), 0,
                           {"prereg": "docs/prereg/prereg_monotile_2026-12-29.json", "hat_level": lh, "spectre_level": ls},
                           out, None, None, None, None, strict_json=True)
    print(path, round(time.time() - t0, 1), "s")
    return out


if __name__ == "__main__":
    main(sys.argv[1:])

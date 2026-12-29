"""tilings -- floors as lists of polygons, and readings taken off them. CC0. Co-authored. Stdlib only.

A Floor holds polygons (tuples of hashable vertex keys), the position of each key, the centre
of each tile and a type label (orientation and handedness). Lengths are scaled so one tile has
area 1. Every reading is taken inside a disc about an interior tile, so no reading sees the rim.
"""
import cmath
import heapq
import math
import random
from collections import Counter, defaultdict

from exact import monotile as M
from exact import inflation

XI = complex(0.5, math.sqrt(3) / 2)
S3 = math.sqrt(3)


def poly_area(ps):
    return 0.5 * sum((a.conjugate() * b).imag for a, b in zip(ps, ps[1:] + ps[:1]))


def poly_centre(ps):
    A = cx = 0
    for a, b in zip(ps, ps[1:] + ps[:1]):
        c = (a.conjugate() * b).imag
        A += c
        cx += (a + b) * c
    return cx / (3 * A)


class Floor:
    def __init__(self, name, polys, pos, types, centres=None, middle=None):
        self.name = name
        self.polys, self.types = polys, types
        if polys:
            area = abs(poly_area([pos[k] for k in polys[0]]))
            s = 1 / math.sqrt(area)
            self.pos = {k: p * s for k, p in pos.items()}
            self.centres = [poly_centre([self.pos[k] for k in p]) for p in polys]
        else:
            self.pos, self.centres = {}, centres
        self.edges = defaultdict(list)
        for i, p in enumerate(polys):
            for a, b in zip(p, p[1:] + p[:1]):
                self.edges[(a, b) if a < b else (b, a)].append(i)
        if middle is None:
            middle = self._deepest()
        self.pos = {k: p - middle for k, p in self.pos.items()}
        self.centres = [c - middle for c in self.centres]
        rim = [abs(self.pos[k]) for e, t in self.edges.items() if len(t) == 1 for k in e]
        self.reach = min(rim) if rim else max(abs(c) for c in self.centres)
        self.nbr = [dict() for _ in self.centres]
        for (a, b), t in self.edges.items():
            if len(t) == 2:
                L = abs(self.pos[a] - self.pos[b])
                i, j = t
                self.nbr[i][j] = self.nbr[i].get(j, 0) + L
                self.nbr[j][i] = self.nbr[j].get(i, 0) + L

    def _deepest(self):
        rim = [self.pos[k] for e, t in self.edges.items() if len(t) == 1 for k in e][::3]
        g = sum(self.centres) / len(self.centres)
        near = sorted(self.centres, key=lambda c: abs(c - g))
        step = max(1, len(near) // 400)
        return max(near[::step], key=lambda c: min(abs(c - r) for r in rim))

    def disc(self, R):
        if R > self.reach + 1e-9:
            raise ValueError(f"{self.name}: R {R} is past the patch ({self.reach:.1f})")
        return [i for i, c in enumerate(self.centres) if abs(c) <= R]


# ---------------------------------------------------------------- the floors

def at(addr, a=1.0, b=1.0):
    return a * (addr[0] + addr[1] * XI) + 1j * b * (addr[2] + addr[3] * XI)


def from_addresses(name, tiles, a, b):
    polys, pos, types = [], {}, []
    for t in tiles:
        v = M.ccw(t)
        polys.append(tuple(v))
        types.append((t["flip"], t["rot"]))
        for p in v:
            if p not in pos:
                pos[p] = at(p, a, b)
    return Floor(name, polys, pos, types)


def hat_floor(level=4):
    return from_addresses("hat", M.address_hats(M.hat_patch(level)), 1.0, S3)


def spectre_floor(level=5):
    return from_addresses("spectre", M.spectre_patch(level), 1.0, 1.0)


def hexagon_floor(R):
    polys, pos, types = [], {}, []
    # centres on (1 + xi) Z[xi], vertices at the six units: side 1
    n = int(R * 1.3) + 2
    for i in range(-n, n + 1):
        for j in range(-n, n + 1):
            c = M.e_mul((i, j), (1, 1))
            if abs(c[0] + c[1] * XI) > R * 1.62 + 3:
                continue
            p = tuple(M.e_add(c, u) for u in M.XI)
            polys.append(p)
            types.append(0)
            for k in p:
                pos[k] = k[0] + k[1] * XI
    return Floor("hexagon", polys, pos, types)


def kite_floor(R):
    polys, pos, types = [], {}, []
    n = int(R / 2) + 3
    for i in range(-n, n + 1):
        for j in range(-n, n + 1):
            c = M.e_mul(M.e_mul((i, j), (1, 1)), (2, 0))
            if abs(c[0] + c[1] * XI) > R * 1.32 + 5:
                continue
            for k in range(6):
                m0 = M.e_add(c, M.e_mul((1, 1), M.XI[k]))
                m1 = M.e_add(c, M.e_mul((1, 1), M.XI[(k + 1) % 6]))
                v = M.e_add(c, M.e_mul((2, 0), M.XI[(k + 1) % 6]))
                p = (c, m0, v, m1)
                polys.append(p)
                types.append(k)
                for q in p:
                    pos[q] = q[0] + q[1] * XI
    return Floor("kite", polys, pos, types)


def penrose_floor(levels):
    tris = inflation.penrose_seed()
    for _ in range(levels):
        tris = inflation.penrose_subdivide(tris)
    phi = (1 + math.sqrt(5)) / 2
    w = 2 * math.sin(2 * math.pi / 5)
    cache = {}

    def key(z):
        k = (z.u.a, z.u.b, z.v.a, z.v.b)
        if k not in cache:
            cache[k] = complex(float(k[0]) + float(k[1]) * phi, (float(k[2]) + float(k[3]) * phi) * w)
        return k
    polys, types, areas = [], [], []
    for t in tris:
        ks = tuple(key(z) for z in t[1:4])
        ps = [cache[k] for k in ks]
        A = poly_area(ps)
        if A < 0:
            ks = ks[::-1]
        polys.append(ks)
        areas.append(abs(A))
        d = ps[1] - ps[0]
        types.append((t[0], A > 0, round(math.degrees(cmath.phase(d))) % 360))
    # one tile per unit area ON AVERAGE (two triangle sizes)
    mean = sum(areas) / len(areas)
    f = Floor("penrose", polys, dict(cache), types)
    s = math.sqrt(areas[0] / mean)
    f.pos = {k: p * s for k, p in f.pos.items()}
    f.centres = [c * s for c in f.centres]
    f.reach *= s
    return f


def random_floor(R, seed=0):
    rng = random.Random(seed)
    n = round(math.pi * R * R)
    cs = [R * math.sqrt(rng.random()) * cmath.exp(2j * math.pi * rng.random()) for _ in range(n)]
    f = Floor("random", [], {}, [0] * n, centres=cs, middle=0)
    f.reach = R
    return f


# ---------------------------------------------------------------- control A: the same tile, repeating

def _boundary(polys):
    left = set()
    for p in polys:
        for a, b in zip(p, p[1:] + p[:1]):
            if (b, a) in left:
                left.discard((b, a))
            elif (a, b) in left:
                return None
            else:
                left.add((a, b))
    nxt = {}
    for a, b in left:
        if a in nxt:
            return None
        nxt[a] = b
    s = next(iter(nxt))
    loop, p = [s], nxt[s]
    while p != s:
        loop.append(p)
        p = nxt[p]
    return loop if len(loop) == len(nxt) else None


def translation_split(loop):
    """Beauquier-Nivat: a loop A B C A^ B^ C^ (each hatted part walked back) repeats by shifts."""
    n = len(loop)
    if n % 2:
        return None
    steps = [M.a_sub(loop[(i + 1) % n], loop[i]) for i in range(n)]
    h = n // 2

    def back(i, L):
        """steps i..i+L-1 against the opposite part starting at i + h: reversed and negated."""
        return all(steps[(i + k) % n] == tuple(-x for x in steps[(i + h + L - 1 - k) % n]) for k in range(L))
    for s in range(h):
        for la in range(0, h + 1):
            if not back(s, la):
                continue
            for lb in range(0, h - la + 1):
                lc = h - la - lb
                if back(s + la, lb) and back(s + la + lb, lc):
                    def vec(i, L):
                        v = (0, 0, 0, 0)
                        for k in range(L):
                            v = M.a_add(v, steps[(i + k) % n])
                        return v
                    A, B, C = vec(s, la), vec(s + la, lb), vec(s + la + lb, lc)
                    return M.a_add(A, B), M.a_add(B, C)
    return None


def periodic_spectre_cell():
    """One Tile(1,1) and one mirrored copy that together repeat by shifts: first found."""
    base = list(M.SPECTRE)
    tried = 0
    for k in range(12):
        m0 = [M.rot30(M.mirror_y(p), k) for p in M.SPECTRE]
        for i in range(14):
            for j in range(14):
                s = M.a_sub(base[i], m0[j])
                other = [M.a_add(p, s) for p in m0][::-1]
                loop = _boundary([base, other])
                if loop is None:
                    continue
                tried += 1
                t = translation_split(loop)
                if t:
                    return {"rot": k, "shift": s, "t1": t[0], "t2": t[1], "loops_tried": tried}
    return None


def periodic_spectre_floor(cell, R):
    m = (True, cell["rot"], cell["shift"])
    pair = [{"flip": False, "rot": 0, "addr": list(M.SPECTRE)},
            {"flip": True, "rot": cell["rot"], "addr": [M.m_apply(m, p) for p in M.SPECTRE]}]
    t1, t2 = cell["t1"], cell["t2"]
    out, lim = [], R * 2.75 + 10
    n = int(lim / 2) + 2
    for a in range(-n, n + 1):
        for b in range(-n, n + 1):
            s = tuple(a * x + b * y for x, y in zip(t1, t2))
            if abs(at(s)) > lim:
                continue
            for t in pair:
                out.append({"flip": t["flip"], "rot": t["rot"], "addr": [M.a_add(p, s) for p in t["addr"]]})
    return from_addresses("spectre_shape_periodic", out, 1.0, 1.0)


# ---------------------------------------------------------------- point readings

def fft(v):
    n = len(v)
    if n == 1:
        return v
    e, o = fft(v[0::2]), fft(v[1::2])
    w = [cmath.exp(-2j * math.pi * k / n) * o[k] for k in range(n // 2)]
    return [a + b for a, b in zip(e, w)] + [a - b for a, b in zip(e, w)]


def amp(points, k):
    kx, ky = k.real, k.imag
    s = c = 0.0
    for p in points:
        a = kx * p.real + ky * p.imag
        s += math.sin(a)
        c += math.cos(a)
    return (s * s + c * c) / len(points) ** 2


def climb(points, k, step):
    best = amp(points, k)
    while step > 2e-4:
        moved = False
        for d in (step, -step, 1j * step, -1j * step):
            v = amp(points, k + d)
            if v > best:
                best, k, moved = v, k + d, True
        if not moved:
            step /= 2
    return k, best


def bragg_peaks(points, R, n=256, cell=0.25, kmin=1.5, kmax=11.0, top=8, pool=120):
    """Strongest peaks of |sum exp(i k x)|^2 / N^2: found on a grid, then climbed by direct sums."""
    g = [[0.0] * n for _ in range(n)]
    for p in points:
        g[int(p.imag / cell + n / 2) % n][int(p.real / cell + n / 2) % n] += 1.0
    rows = [fft(r) for r in g]
    cols = [fft(list(c)) for c in zip(*rows)]
    dk = 2 * math.pi / (n * cell)
    cand = []
    for ix in range(n):
        kx = (ix if ix < n // 2 else ix - n) * dk
        for iy in range(n):
            ky = (iy if iy < n // 2 else iy - n) * dk
            if (ky > 0 or (ky == 0 and kx > 0)) and kmin <= math.hypot(kx, ky) <= kmax:
                # undo the damping of the box the points were dropped into
                sx = math.sin(kx * cell / 2) / (kx * cell / 2) if kx else 1
                sy = math.sin(ky * cell / 2) / (ky * cell / 2) if ky else 1
                cand.append((abs(cols[ix][iy]) ** 2 / (sx * sy) ** 2, complex(kx, ky)))
    cand.sort(key=lambda t: -t[0])
    found = []
    for _, k in cand[:pool]:
        if any(abs(k - q) < 4 / R for q, _ in found):
            continue
        q, v = climb(points, k, dk / 2)
        if all(abs(q - r) > 2 / R for r, _ in found):
            found.append((q, v))
        if len(found) >= top + 4:
            break
    found.sort(key=lambda t: -t[1])
    return found[:top]


def half_width(points, k, R):
    top = amp(points, k)
    out = []
    for d in (1, 1j):
        lo, hi = 0.0, 4 / R
        for _ in range(16):
            mid = (lo + hi) / 2
            if amp(points, k + mid * d) > top / 2:
                lo = mid
            else:
                hi = mid
        out.append(lo)
    return sum(out) / 2


def count_variance(points, R, radii, samples, seed=0):
    rng = random.Random(seed)
    grid = defaultdict(list)
    for p in points:
        grid[(math.floor(p.real), math.floor(p.imag))].append(p)
    rows = []
    for r in radii:
        vals = []
        for _ in range(samples):
            c = (R - r) * math.sqrt(rng.random()) * cmath.exp(2j * math.pi * rng.random())
            n = 0
            for ix in range(math.floor(c.real - r), math.floor(c.real + r) + 1):
                for iy in range(math.floor(c.imag - r), math.floor(c.imag + r) + 1):
                    for p in grid.get((ix, iy), ()):
                        if (p.real - c.real) ** 2 + (p.imag - c.imag) ** 2 <= r * r:
                            n += 1
            vals.append(n)
        m = sum(vals) / samples
        rows.append((r, m, sum((v - m) ** 2 for v in vals) / (samples - 1)))
    return rows


def fit_line(xs, ys):
    mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
    sxx = sum((x - mx) ** 2 for x in xs)
    b = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sxx
    return b, my - b * mx


def small_k_slope(points, R, ks, dirs=24):
    """Ring-averaged structure factor under a Gaussian window (sigma = R/3), log-log slope."""
    w = [math.exp(-abs(p) ** 2 / (2 * (R / 3) ** 2)) for p in points]
    W2 = sum(x * x for x in w)
    vals = []
    for k in ks:
        tot = 0
        for d in range(dirs):
            q = k * cmath.exp(1j * math.pi * (d + 0.37) / dirs)
            c = s = 0.0
            for p, x in zip(points, w):
                a = q.real * p.real + q.imag * p.imag
                c += x * math.cos(a)
                s += x * math.sin(a)
            tot += (c * c + s * s) / W2
        vals.append(tot / dirs)
    return vals, fit_line([math.log(k) for k in ks], [math.log(max(v, 1e-12)) for v in vals])[0]


def best_shift(floor, R, tmax, seeds=8, tmin=1.0):
    q = 1e-5
    where = {}
    for c, t in zip(floor.centres, floor.types):
        kx, ky = round(c.real / q), round(c.imag / q)
        where[(kx >> 4, ky >> 4, t)] = c

    def hit(c, t):
        kx, ky = round(c.real / q), round(c.imag / q)
        for dx in (0, -8, 8):
            for dy in (0, -8, 8):
                o = where.get(((kx + dx) >> 4, (ky + dy) >> 4, t))
                if o is not None and abs(o - c) < 1e-4:
                    return True
        return False
    inner = [i for i, c in enumerate(floor.centres) if abs(c) <= R - tmax]
    start = sorted(inner, key=lambda i: abs(floor.centres[i]))[:seeds]
    by = defaultdict(list)
    for i, c in enumerate(floor.centres):
        if abs(c) <= R:
            by[floor.types[i]].append(c)
    seen, best = set(), []
    for i in start:
        for c in by[floor.types[i]]:
            t = c - floor.centres[i]
            if not tmin < abs(t) <= tmax:
                continue
            k = (round(t.real, 3), round(t.imag, 3))
            if k in seen:
                continue
            seen.add(k)
            n = sum(hit(floor.centres[j] + t, floor.types[j]) for j in inner)
            best.append((n / len(inner), t))
    best.sort(key=lambda x: -x[0])
    return best, len(inner)


# ---------------------------------------------------------------- neighbourhoods

def rings(floor, i, depth):
    seen, front = {i}, [i]
    for _ in range(depth):
        nx = []
        for j in front:
            for k in floor.nbr[j]:
                if k not in seen:
                    seen.add(k)
                    nx.append(k)
        front = nx
    return seen


_TURNS = [cmath.exp(1j * math.pi * k / 6) for k in range(12)]


def canonical(rel, turns=_TURNS):
    best = None
    for mir in (False, True):
        pts = [p.conjugate() for p in rel] if mir else rel
        for t in turns:
            c = tuple(sorted((math.floor((p * t).real * 500 + 0.371), math.floor((p * t).imag * 500 + 0.371))
                             for p in pts))
            if best is None or c < best:
                best = c
    return best


def neighbourhood_types(floor, idx, depth):
    c = Counter()
    size = 0
    for i in idx:
        r = rings(floor, i, depth) if floor.polys else sorted(
            range(len(floor.centres)), key=lambda j: abs(floor.centres[j] - floor.centres[i]))[:7 if depth == 1 else 19]
        size += len(r)
        c[canonical([floor.centres[j] - floor.centres[i] for j in r if j != i])] += 1
    n = len(idx)
    H = -sum(v / n * math.log2(v / n) for v in c.values())
    return {"tiles_read": n, "types": len(c), "bits_per_tile": H, "mean_tiles_in_reach": size / n,
            "bits_per_tile_in_reach": H / (size / n), "largest_share": max(c.values()) / n}


# ---------------------------------------------------------------- networks

def solve(adj, fixed, dim, tol=1e-11, itmax=4000):
    """Conjugate gradients. adj[i] = [(j, block)], block = tuple of dim*dim numbers (symmetric).
    fixed: {i: vector}. Returns every node's vector and the energy 1/2 sum over links."""
    free = [i for i in adj if i not in fixed]
    x = {i: [0.0] * dim for i in free}
    rng = range(dim)

    def apply(v, use_fixed):
        out = {}
        for i in free:
            r = [0.0] * dim
            vi = v[i]
            for j, B in adj[i]:
                vj = fixed[j] if j in fixed else v[j]
                if j in fixed and not use_fixed:
                    vj = (0.0,) * dim
                d = [vi[a] - vj[a] for a in rng]
                for a in rng:
                    for b in rng:
                        r[a] += B[a * dim + b] * d[b]
            out[i] = r
        return out
    r = {i: [-c for c in v] for i, v in apply(x, True).items()}
    p = {i: list(v) for i, v in r.items()}
    rr = sum(c * c for v in r.values() for c in v)
    r0 = rr
    it = 0
    while rr > tol * tol * max(r0, 1e-300) and it < itmax:
        Ap = apply(p, False)
        pAp = sum(a * b for i in free for a, b in zip(p[i], Ap[i]))
        if pAp <= 1e-300:
            break
        al = rr / pAp
        for i in free:
            for a in rng:
                x[i][a] += al * p[i][a]
                r[i][a] -= al * Ap[i][a]
        new = sum(c * c for v in r.values() for c in v)
        be = new / rr
        for i in free:
            for a in rng:
                p[i][a] = r[i][a] + be * p[i][a]
        rr = new
        it += 1
    x.update(fixed)
    return x, math.sqrt(rr / max(r0, 1e-300)), it


def energy(adj, x, dim):
    e = 0.0
    for i in adj:
        for j, B in adj[i]:
            d = [x[i][a] - x[j][a] for a in range(dim)]
            e += sum(d[a] * B[a * dim + b] * d[b] for a in range(dim) for b in range(dim))
    return e / 4        # each link met twice, and the 1/2


def conductivity(nodes, links, R, skin=1.6):
    """links: (i, j, g). 2x2 tensor from three imposed gradients, per area of the disc."""
    adj = defaultdict(list)
    for i, j, g in links:
        adj[i].append((j, (g,)))
        adj[j].append((i, (g,)))
    rim = [i for i in adj if abs(nodes[i]) > R - skin]
    es, res = {}, 0
    for name, E in (("x", 1), ("y", 1j), ("d", 1 + 1j)):
        fx = {i: ((nodes[i] * E.conjugate() if isinstance(E, complex) else nodes[i]).real,) for i in rim}
        x, rel, _ = solve(adj, fx, 1)
        es[name] = 2 * energy(adj, x, 1) / (math.pi * R * R)
        res = max(res, rel)
    a, b, c = es["x"], es["y"], (es["d"] - es["x"] - es["y"]) / 2
    m, d = (a + b) / 2, math.hypot((a - b) / 2, c)
    return {"xx": a, "yy": b, "xy": c, "mean": m, "anisotropy": (m + d) / (m - d) - 1, "kirchhoff_residual": res}


def stiffness(nodes, links, R, skin=1.6):
    adj = defaultdict(list)
    for i, j, k in links:
        n = nodes[j] - nodes[i]
        n /= abs(n)
        B = (k * n.real * n.real, k * n.real * n.imag, k * n.real * n.imag, k * n.imag * n.imag)
        adj[i].append((j, B))
        adj[j].append((i, B))
    rim = [i for i in adj if abs(nodes[i]) > R - skin]

    def W(exx, eyy, gxy):
        fx = {i: (exx * nodes[i].real + gxy / 2 * nodes[i].imag, eyy * nodes[i].imag + gxy / 2 * nodes[i].real)
              for i in rim}
        x, _, _ = solve(adj, fx, 2, tol=1e-9, itmax=1500)
        return 2 * energy(adj, x, 2) / (math.pi * R * R)
    c11, c22, c66 = W(1, 0, 0), W(0, 1, 0), W(0, 0, 1)
    c12 = (W(1, 1, 0) - c11 - c22) / 2
    m = (c11 + c22) / 2
    return {"C11": c11, "C22": c22, "C12": c12, "C66": c66,
            "axial_mismatch": abs(c11 - c22) / m,
            "shear_mismatch": abs(c66 - (m - c12) / 2) / max(c66, (m - c12) / 2, 1e-12)}


def percolation(nodes, nbr, R, orders, seed=0):
    rng = random.Random(seed)
    ids = [i for i in nodes]
    left = {i for i in ids if abs(nodes[i]) > R - 1.6 and abs(cmath.phase(-nodes[i])) < math.pi / 4}
    right = {i for i in ids if abs(nodes[i]) > R - 1.6 and abs(cmath.phase(nodes[i])) < math.pi / 4}
    got = []
    for _ in range(orders):
        par = {}

        def find(a):
            while par[a] != a:
                par[a] = par[par[a]]
                a = par[a]
            return a
        L, Q = "L", "Q"
        par[L], par[Q] = L, Q
        order = ids[:]
        rng.shuffle(order)
        for n, i in enumerate(order, 1):
            par[i] = i
            for j in nbr[i]:
                if j in par:
                    par[find(i)] = find(j)
            if i in left:
                par[find(i)] = find(L)
            if i in right:
                par[find(i)] = find(Q)
            if find(L) == find(Q):
                got.append(n / len(ids))
                break
    m = sum(got) / len(got)
    return m, math.sqrt(sum((g - m) ** 2 for g in got) / (len(got) - 1) / len(got))


def ising_half_temperature(nbr, ids, temps, sweeps, seed=0):
    rng = random.Random(seed)
    pos = {i: n for n, i in enumerate(ids)}
    nb = [[pos[j] for j in nbr[i] if j in pos] for i in ids]
    n = len(ids)
    s = [1] * n
    curve = []
    for T in temps:
        acc = [math.exp(-2 * d / T) if d > 0 else 1.0 for d in range(0, 40)]
        tot = cnt = 0
        for sw in range(sweeps):
            for i in range(n):
                h = 0
                for j in nb[i]:
                    h += s[j]
                h *= s[i]
                if h <= 0 or rng.random() < acc[h]:
                    s[i] = -s[i]
            if sw >= sweeps // 3:
                tot += abs(sum(s)) / n
                cnt += 1
        curve.append((T, tot / cnt))
    for (t0, m0), (t1, m1) in zip(curve, curve[1:]):
        if m0 >= 0.5 > m1:
            return t0 + (m0 - 0.5) / (m0 - m1) * (t1 - t0), curve
    return None, curve


def kuramoto_half_coupling(nbr, ids, Ks, seeds, steps=400, dt=0.05):
    pos = {i: n for n, i in enumerate(ids)}
    nb = [[pos[j] for j in nbr[i] if j in pos] for i in ids]
    n = len(ids)
    got, curves = [], []
    for sd in range(seeds):
        rng = random.Random(sd)
        om = [rng.gauss(0, 1) for _ in range(n)]
        mean = sum(om) / n
        om = [o - mean for o in om]
        th = [2 * math.pi * rng.random() for _ in range(n)]
        curve = []
        for K in Ks:
            acc = 0
            for st in range(steps):
                S = [math.sin(t) for t in th]
                C = [math.cos(t) for t in th]
                for i in range(n):
                    a = b = 0.0
                    for j in nb[i]:
                        a += S[j]
                        b += C[j]
                    th[i] += dt * (om[i] + K / len(nb[i]) * (C[i] * a - S[i] * b)) if nb[i] else 0
                if st >= steps // 2:
                    acc += math.hypot(sum(S), sum(C)) / n
            curve.append(acc / (steps - steps // 2))
        curves.append(curve)
        for (k0, r0), (k1, r1) in zip(zip(Ks, curve), zip(Ks[1:], curve[1:])):
            if r0 < 0.5 <= r1:
                got.append(k0 + (0.5 - r0) / (r1 - r0) * (k1 - k0))
                break
    return got, curves


def seam_detour(floor, R, sources, seed=0):
    rng = random.Random(seed)
    adj = defaultdict(list)
    for (a, b), t in floor.edges.items():
        if abs(floor.pos[a]) <= R and abs(floor.pos[b]) <= R:
            L = abs(floor.pos[a] - floor.pos[b])
            adj[a].append((b, L))
            adj[b].append((a, L))
    inner = sorted(k for k in adj if abs(floor.pos[k]) < R / 4)
    bins = defaultdict(list)
    for s in rng.sample(inner, sources):
        dist, heap = {s: 0.0}, [(0.0, 0, s)]
        c = 0
        while heap:
            d, _, v = heapq.heappop(heap)
            if d > dist[v]:
                continue
            for w, L in adj[v]:
                if d + L < dist.get(w, 1e18):
                    dist[w] = d + L
                    c += 1
                    heapq.heappush(heap, (d + L, c, w))
        for v, d in dist.items():
            z = floor.pos[v] - floor.pos[s]
            if R / 2 <= abs(z) <= 0.7 * R:
                bins[int(math.degrees(cmath.phase(z)) % 180 // 15)].append(d / abs(z))
    means = [sum(b) / len(b) for _, b in sorted(bins.items())]
    allv = [x for b in bins.values() for x in b]
    return {"detour": sum(allv) / len(allv), "pairs": len(allv), "by_direction_15deg": means,
            "spread_over_direction": max(means) - min(means)}

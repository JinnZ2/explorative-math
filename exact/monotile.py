"""monotile -- the hat and the spectre, built with no floats. CC0. Co-authored. Stdlib only.

Numbers
  Eis   x + y*xi, xi = exp(i pi/3), xi^2 = xi - 1, as a pair (x, y) of int / Fraction.
  Addr  a point of the plane as four integers (u0, u1, w0, w1):
            position(a, b) = a * (u0 + u1 xi)  +  b * i * (w0 + w1 xi)
        u collects the edges of the length-a class, w the edges of the length-b class.
        The hat is (a, b) = (1, sqrt 3), the spectre's straight-edged form Tile(1,1) is (1, 1).
        One address set therefore carries every member of the family Tile(a, b).

Sources of every coordinate
  hat outline, metatile outlines, 29-step patch rule, supertile rule:
      hatviz (Craig S. Kaplan), https://github.com/isohedral/hatviz commit 4bb9d01,
      BSD-3-Clause, notice kept in LICENSES/hatviz-BSD-3-Clause.txt; the paper is
      Smith, Myers, Kaplan, Goodman-Strauss, "An aperiodic monotile", arXiv:2303.10798.
  spectre outline, key points, nine-label substitution:
      the authors' web app as ported in https://github.com/shrx/spectre commit c36c6db;
      the paper is the same authors, "A chiral aperiodic monotile", arXiv:2305.17743.
Neither is trusted for correctness here: patch_certificate() checks each patch exactly.
"""
from fractions import Fraction

# ---------------------------------------------------------------- Eisenstein numbers


def e_add(p, q):
    return (p[0] + q[0], p[1] + q[1])


def e_sub(p, q):
    return (p[0] - q[0], p[1] - q[1])


def e_mul(p, q):
    a, b = p
    c, d = q
    return (a * c - b * d, a * d + b * c + b * d)


def e_conj(p):
    return (p[0] + p[1], -p[1])


def e_norm(p):
    return p[0] * p[0] + p[0] * p[1] + p[1] * p[1]


def e_div(p, q):
    n = Fraction(e_norm(q))
    c = e_mul(p, e_conj(q))
    return (c[0] / n, c[1] / n)


XI = [(1, 0), (0, 1), (-1, 1), (-1, 0), (0, -1), (1, -1)]      # xi^k


def as_int(p):
    x, y = Fraction(p[0]), Fraction(p[1])
    if x.denominator != 1 or y.denominator != 1:
        raise ValueError(f"not a lattice point: {p}")
    return (int(x), int(y))


# affine maps z -> alpha * z + beta, or alpha * conj(z) + beta when flip is True
def t_apply(t, p):
    flip, al, be = t
    return e_add(e_mul(al, e_conj(p) if flip else p), be)


def t_mul(s, t):
    """s after t."""
    fs, als, bes = s
    ft, alt, bet = t
    if fs:
        return (not ft, e_mul(als, e_conj(alt)), e_add(e_mul(als, e_conj(bet)), bes))
    return (ft, e_mul(als, alt), e_add(e_mul(als, bet), bes))


IDENT = (False, (1, 0), (0, 0))


def match_two(p1, q1, p2, q2):
    al = e_div(e_sub(q2, p2), e_sub(q1, p1))
    return (False, al, e_sub(p2, e_mul(al, p1)))


def intersect(p1, q1, p2, q2):
    d = (q2[1] - p2[1]) * (q1[0] - p1[0]) - (q2[0] - p2[0]) * (q1[1] - p1[1])
    n = (q2[0] - p2[0]) * (p1[1] - p2[1]) - (q2[1] - p2[1]) * (p1[0] - p2[0])
    t = Fraction(n) / Fraction(d)
    return (p1[0] + t * (q1[0] - p1[0]), p1[1] + t * (q1[1] - p1[1]))


def rot_about(c, k):
    r = XI[k % 6]
    return (False, r, e_sub(c, e_mul(r, c)))


# ---------------------------------------------------------------- the hat

HAT13 = [(0, 0), (-1, -1), (0, -2), (2, -2), (2, -1), (4, -2), (5, -1), (4, 0),
         (3, 0), (2, 2), (0, 3), (0, 2), (-1, 2)]
# the edge of length 2 carries a vertex at its middle: 14 edges, two length classes
HAT = HAT13[:3] + [(1, -2)] + HAT13[3:]


def _h(x, y):
    """pt(x, y*hr3) of hatviz -> Eisenstein (x - y/2, y)."""
    return (Fraction(x) - Fraction(y, 2), Fraction(y))


_HF = Fraction(1, 2)


def _initial_metatiles():
    half = (_HF, Fraction(0))
    H_o = [_h(0, 0), _h(4, 0), _h(Fraction(9, 2), 1), _h(Fraction(5, 2), 5), _h(Fraction(3, 2), 5), _h(-_HF, 1)]
    T_o = [_h(0, 0), _h(3, 0), _h(Fraction(3, 2), 3)]
    P_o = [_h(0, 0), _h(4, 0), _h(3, 2), _h(-1, 2)]
    F_o = [_h(0, 0), _h(3, 0), _h(Fraction(7, 2), 1), _h(3, 2), _h(-1, 2)]
    h = HAT13
    H = (H_o, [(match_two(h[5], h[7], H_o[5], H_o[0]), "H"),
               (match_two(h[9], h[11], H_o[1], H_o[2]), "H"),
               (match_two(h[5], h[7], H_o[3], H_o[4]), "H"),
               ((True, e_mul(XI[2], half), _h(Fraction(5, 2), 1)), "H1")])
    T = (T_o, [((False, half, _h(_HF, 1)), "T")])
    two = [(False, half, _h(Fraction(3, 2), 1)), (False, e_mul(XI[5], half), _h(0, 2))]
    return {"H": H, "T": T, "P": (P_o, [(t, "P") for t in two]), "F": (F_o, [(t, "F") for t in two])}


PATCH_RULES = [
    ("H",), (0, 0, "P", 2), (1, 0, "H", 2), (2, 0, "P", 2), (3, 0, "H", 2), (4, 4, "P", 2),
    (0, 4, "F", 3), (2, 4, "F", 3), (4, 1, 3, 2, "F", 0), (8, 3, "H", 0), (9, 2, "P", 0),
    (10, 2, "H", 0), (11, 4, "P", 2), (12, 0, "H", 2), (13, 0, "F", 3), (14, 2, "F", 1),
    (15, 3, "H", 4), (8, 2, "F", 1), (17, 3, "H", 0), (18, 2, "P", 0), (19, 2, "H", 2),
    (20, 4, "F", 3), (20, 0, "P", 2), (22, 0, "H", 2), (23, 4, "F", 3), (23, 0, "F", 3),
    (16, 0, "P", 2), (9, 4, 0, 2, "T", 2), (4, 0, "F", 3)]
SUPER_CHILDREN = {"H": [0, 9, 16, 27, 26, 6, 1, 8, 10, 15], "P": [7, 2, 3, 4, 28],
                  "F": [21, 20, 22, 23, 24, 25], "T": [11]}


def _patch(m):
    kids = []
    for r in PATCH_RULES:
        if len(r) == 1:
            kids.append((IDENT, r[0]))
            continue
        if len(r) == 4:
            t, s = kids[r[0]]
            poly = m[s][0]
            P = t_apply(t, poly[(r[1] + 1) % len(poly)])
            Q = t_apply(t, poly[r[1]])
            name, k = r[2], r[3]
        else:
            tp, sp = kids[r[0]]
            tq, sq = kids[r[2]]
            P = t_apply(tq, m[sq][0][r[3]])
            Q = t_apply(tp, m[sp][0][r[1]])
            name, k = r[4], r[5]
        q = m[name][0]
        kids.append((match_two(q[k], q[(k + 1) % len(q)], P, Q), name))
    return kids


def _supertiles(m):
    kids = _patch(m)

    def ev(n, i):
        t, s = kids[n]
        return t_apply(t, m[s][0][i])
    b1, b2 = ev(8, 2), ev(21, 2)
    rb = t_apply(rot_about(b1, -2), b2)
    p72, p252 = ev(7, 2), ev(25, 2)
    llc = intersect(b1, rb, ev(6, 2), p72)
    w = e_sub(ev(6, 2), llc)
    Ho = [llc, b1]
    w = e_mul(XI[5], w)
    Ho.append(e_add(b1, w))
    Ho.append(ev(14, 2))
    w = e_mul(XI[5], w)
    Ho.append(e_sub(Ho[3], w))
    Ho.append(ev(6, 2))
    out = {"H": Ho, "P": [p72, e_add(p72, e_sub(b1, llc)), b1, llc],
           "F": [b2, ev(24, 2), ev(25, 0), p252, e_add(p252, e_sub(llc, b1))]}
    A = Ho[2]
    B = e_add(Ho[1], e_sub(Ho[4], Ho[5]))
    out["T"] = [B, t_apply(rot_about(B, -1), A), A]
    return {k: (out[k], [kids[c] for c in SUPER_CHILDREN[k]]) for k in ("H", "T", "P", "F")}


def hat_patch(level, seed="H"):
    """Every hat of the level-`level` supertile `seed` (level 0 = one metatile).

    Returns a list of (label, flip, k, [14 vertices as int Eisenstein pairs], supertile path)
    where the hat is xi^k times the drawn hat, reflected first when flip is True."""
    ms = [_initial_metatiles()]
    for _ in range(level):
        ms.append(_supertiles(ms[-1]))
    out = []

    def walk(n, name, t):
        for ct, child in ms[n][name][1]:
            tt = t_mul(t, ct)
            if n == 0:
                out.append((child, name, tt))
            else:
                walk(n - 1, child, tt)
    walk(level, seed, IDENT)
    # the metatile frame carries hats at scale 1/2: undo it, then move hat 0 onto the lattice
    two = (Fraction(2), Fraction(0))
    base = t_apply(out[0][2], HAT[0])
    tiles = []
    for label, meta, tt in out:
        vs = [as_int(e_mul(two, e_sub(t_apply(tt, p), base))) for p in HAT]
        k = XI.index(as_int(e_mul(two, tt[1])))
        tiles.append({"label": label, "meta": meta, "flip": tt[0], "rot": 2 * k, "eis": vs})
    return tiles


# ---------------------------------------------------------------- edge classes, addresses

def hat_edge_class(d):
    """An edge vector of the hat: norm 1 -> class a, norm 3 -> class b. Returns the address step."""
    n = e_norm(d)
    if n == 1:
        return (d[0], d[1], 0, 0)
    if n == 3:
        # d = sqrt3 * i * w, and i*sqrt3 = 2*xi - 1
        w = as_int(e_div(d, (-1, 2)))
        return (0, 0, w[0], w[1])
    raise ValueError(f"edge of norm {n}")


def a_add(p, q):
    return tuple(x + y for x, y in zip(p, q))


def a_sub(p, q):
    return tuple(x - y for x, y in zip(p, q))


def address_hats(tiles):
    """Walk the edges and give every vertex its address. Raises if two walks disagree."""
    steps, addr = {}, {}
    for t in tiles:
        v = t["eis"]
        for i in range(14):
            p, q = v[i], v[(i + 1) % 14]
            steps.setdefault(p, {})[q] = hat_edge_class(e_sub(q, p))
            steps.setdefault(q, {})[p] = hat_edge_class(e_sub(p, q))
    start = tiles[0]["eis"][0]
    addr[start] = (0, 0, 0, 0)
    stack = [start]
    while stack:
        p = stack.pop()
        for q, s in steps[p].items():
            a = a_add(addr[p], s)
            if q not in addr:
                addr[q] = a
                stack.append(q)
            elif addr[q] != a:
                raise AssertionError(f"address clash at {q}")
    if len(addr) != len(steps):
        raise AssertionError("patch is not connected")
    for t in tiles:
        t["addr"] = [addr[p] for p in t["eis"]]
    return tiles


# ---------------------------------------------------------------- the spectre, in addresses

def rot30(p, k):
    """Turn an address by k * 30 degrees. Odd k swaps the two edge classes, so it is a
    motion of the plane only when a = b (the spectre's case)."""
    u0, u1, w0, w1 = p
    for _ in range(k % 12):
        # i * (u + i w) = -w + i u
        u0, u1, w0, w1 = -w0, -w1, u0, u1
        # that is a turn by 90; take back 60 = multiply both by xi^-1 = 1 - xi
        u0, u1 = e_mul((u0, u1), (1, -1))
        w0, w1 = e_mul((w0, w1), (1, -1))
    return (u0, u1, w0, w1)


def mirror_y(p):
    """x -> -x: z -> -conj(z)."""
    u = e_conj((p[0], p[1]))
    w = e_conj((p[2], p[3]))
    return (-u[0], -u[1], w[0], w[1])


# directions (multiples of 30 degrees) of the 14 unit edges, read off the published outline
SPECTRE_DIRS = [0, 10, 1, 3, 0, 2, 5, 7, 4, 6, 6, 8, 11, 9]
UNIT = [rot30((1, 0, 0, 0), k) for k in range(12)]


def spectre_outline():
    pts = [(0, 0, 0, 0)]
    for d in SPECTRE_DIRS[:-1]:
        pts.append(a_add(pts[-1], UNIT[d]))
    return pts


SPECTRE = spectre_outline()
KEYS = [SPECTRE[i] for i in (3, 5, 7, 11)]
T_RULES = [(2, 3, 1), (0, 2, 0), (2, 3, 1), (2, 3, 1), (0, 2, 0), (2, 3, 1), (-4, 3, 3)]
SUPER_RULES = {
    "Gamma": ["Pi", "Delta", None, "Theta", "Sigma", "Xi", "Phi", "Gamma"],
    "Delta": ["Xi", "Delta", "Xi", "Phi", "Sigma", "Pi", "Phi", "Gamma"],
    "Theta": ["Psi", "Delta", "Pi", "Phi", "Sigma", "Pi", "Phi", "Gamma"],
    "Lambda": ["Psi", "Delta", "Xi", "Phi", "Sigma", "Pi", "Phi", "Gamma"],
    "Xi": ["Psi", "Delta", "Pi", "Phi", "Sigma", "Psi", "Phi", "Gamma"],
    "Pi": ["Psi", "Delta", "Xi", "Phi", "Sigma", "Psi", "Phi", "Gamma"],
    "Sigma": ["Xi", "Delta", "Xi", "Phi", "Sigma", "Pi", "Lambda", "Gamma"],
    "Phi": ["Psi", "Delta", "Psi", "Phi", "Sigma", "Pi", "Phi", "Gamma"],
    "Psi": ["Psi", "Delta", "Psi", "Phi", "Sigma", "Psi", "Phi", "Gamma"]}


# motions of addresses: (flip, k, shift): p -> rot30(mirror_y(p) if flip else p, k) + shift
def m_apply(m, p):
    f, k, s = m
    return a_add(rot30(mirror_y(p) if f else p, k), s)


def m_mul(s, t):
    fs, ks, _ = s
    ft, kt, bt = t
    return (fs != ft, (ks - kt if fs else ks + kt) % 12, m_apply(s, bt))


def spectre_patch(level, seed="Delta"):
    """Every spectre (Tile(1,1), straight edges) of the level-`level` cluster `seed`.
    level 0 is a single tile, or the two-tile compound for Gamma."""
    I = (False, 0, (0, 0, 0, 0))
    second = (False, 1, SPECTRE[8])
    quad = list(KEYS)
    systems = [None]
    quads = [quad]
    for _ in range(level):
        q = quads[-1]
        ts = [I]
        total, rot, tq = 0, I, list(q)
        for ang, frm, to in T_RULES:
            total += ang
            if ang:
                rot = (False, total % 12, (0, 0, 0, 0))
                tq = [m_apply(rot, p) for p in q]
            shift = a_sub(m_apply(ts[-1], q[frm]), tq[to])
            ts.append((False, rot[1], shift))
        R = (True, 0, (0, 0, 0, 0))
        ts = [m_mul(R, t) for t in ts]
        systems.append(ts)
        quads.append([m_apply(ts[6], q[2]), m_apply(ts[5], q[1]), m_apply(ts[3], q[2]), m_apply(ts[0], q[1])])
    out = []

    def walk(n, label, m):
        if n == 0:
            if label == "Gamma":
                out.append(("Gamma1", m))
                out.append(("Gamma2", m_mul(m, second)))
            else:
                out.append((label, m))
            return
        for lab, t in zip(SUPER_RULES[label], systems[n]):
            if lab is not None:
                walk(n - 1, lab, m_mul(m, t))
    walk(level, seed, I)
    return [{"label": lab, "meta": lab, "flip": m[0], "rot": m[1],
             "addr": [m_apply(m, p) for p in SPECTRE]} for lab, m in out]


# ---------------------------------------------------------------- the exact patch certificate

def signed_area2(poly_eis):
    """Twice the area over (sqrt3/2), exactly, for a polygon in Eisenstein coordinates."""
    s = 0
    for (a, b), (c, d) in zip(poly_eis, poly_eis[1:] + poly_eis[:1]):
        s += a * d - b * c
    return s


def patch_certificate(polys):
    """polys: lists of hashable vertices, each traversed so that all tiles turn the same way.

    The directed boundary edges of all tiles are added up. If what is left after opposite
    edges cancel is ONE simple closed loop, the number of tiles covering a point is constant
    off that loop, 0 outside and 1 inside: no gap and no overlap. Exact, no tolerance."""
    count = {}
    for p in polys:
        for a, b in zip(p, p[1:] + p[:1]):
            if count.get((b, a), 0) > 0:
                count[(b, a)] -= 1
            else:
                count[(a, b)] = count.get((a, b), 0) + 1
    left = {e: c for e, c in count.items() if c}
    multi = sum(1 for c in left.values() if c > 1)
    nxt, clash = {}, 0
    for a, b in left:
        if a in nxt:
            clash += 1
        nxt[a] = b
    loops, seen = 0, set()
    for s in nxt:
        if s in seen:
            continue
        loops += 1
        while s in nxt and s not in seen:
            seen.add(s)
            s = nxt[s]
    V = {v for p in polys for v in p}
    E = {frozenset(e) for p in polys for e in zip(p, p[1:] + p[:1])}
    return {"tiles": len(polys), "boundary_edges": sum(left.values()), "loops": loops,
            "repeated_edges": multi, "branching_boundary_vertices": clash,
            "V": len(V), "E": len(E), "F": len(polys), "euler_V_minus_E_plus_F": len(V) - len(E) + len(polys),
            "tiles_without_gap_or_overlap": loops == 1 and multi == 0 and clash == 0}


def ccw(tile, key="addr"):
    v = tile[key]
    return v[::-1] if tile["flip"] else v

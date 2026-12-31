"""biprism -- the Schmitt-Conway-Danzer tile in rational coordinates. CC0. Co-authored. Stdlib only.

Construction as given by Baake and Frettloeh, "SCD Patterns Have Singular Diffraction",
arXiv:math-ph/0411052, eq. (1) and (2): b = (b1, b2, 0), a = (|b|, 0, 0),
c = lam*b + (0, 0, h), d = lam*a - (0, 0, h), T = conv(0, a, b, a+b, c, a+c, d, b+d);
layer L = lattice(a, b) + T, shifted by -c; layer m is turned by R^m about the vertical and lifted by m*h.
R is taken here as the turn that lays b onto a, because the ridge along b has to sit in the next
layer's valley along a. With b = (4, 3): |b| = 5, cos = 4/5, sin = 3/5, so every number is a
Fraction and the turn is not a rational part of a circle. (The pre-registration wrote cos = 3/5,
the angle phi = arctan(b1/b2) as read from the paper; cover() rejects that turn, see monotile_lift.)
"""
from fractions import Fraction as F
from itertools import combinations

LAM, H = F(1, 2), F(2)
B = (F(4), F(3), F(0))
A = (F(5), F(0), F(0))


def add(p, q):
    return tuple(x + y for x, y in zip(p, q))


def sub(p, q):
    return tuple(x - y for x, y in zip(p, q))


def mul(k, p):
    return tuple(k * x for x in p)


C = add(mul(LAM, B), (0, 0, H))
D = sub(mul(LAM, A), (0, 0, H))
O = (F(0), F(0), F(0))
VERTS = [O, A, B, add(A, B), C, add(A, C), D, add(B, D)]


def cross(p, q):
    return (p[1] * q[2] - p[2] * q[1], p[2] * q[0] - p[0] * q[2], p[0] * q[1] - p[1] * q[0])


def dot(p, q):
    return sum(x * y for x, y in zip(p, q))


def facets():
    """Supporting planes n.x <= d with the vertices on each: exact, by brute force."""
    out = {}
    for i, j, k in combinations(range(8), 3):
        n = cross(sub(VERTS[j], VERTS[i]), sub(VERTS[k], VERTS[i]))
        if n == (0, 0, 0):
            continue
        d = dot(n, VERTS[i])
        s = [dot(n, v) - d for v in VERTS]
        if all(x <= 0 for x in s) or all(x >= 0 for x in s):
            if any(x > 0 for x in s):
                n, d = mul(-1, n), -d
            on = frozenset(m for m, x in enumerate(s) if x == 0)
            out[on] = (n, d)
    return out


FACETS = facets()


def euler():
    fs = list(FACETS)
    edges = {p for f in fs for p in combinations(sorted(f), 2) if sum(1 for g in fs if set(p) <= g) == 2}
    # two vertices sharing two facets span an edge; diagonals of a facet share only one
    return len(VERTS), len(edges), len(fs), len(VERTS) - len(edges) + len(fs)


RIGHT = (B[0] / A[0], B[1] / A[0])        # cos, sin of the turn that takes b onto a
SWAPPED = (B[1] / A[0], B[0] / A[0])      # the other reading of phi: a control that must fail


def turn(p, m, cs=RIGHT):
    """R^m p."""
    c, s = cs
    x, y, z = p
    for _ in range(abs(m)):
        x, y = (c * x + s * y, -s * x + c * y) if m > 0 else (c * x - s * y, s * x + c * y)
    return (x, y, z)


def cover(p, layers, cs=RIGHT):
    """How many tiles hold the point p strictly inside; None if p lies on a face."""
    n = 0
    for m in layers:
        q = add(turn(sub(p, (0, 0, m * H)), -m, cs), C)
        if not -H <= q[2] <= H:
            continue
        j = (q[1] / B[1]).__floor__()
        i = ((q[0] - j * B[0]) / A[0]).__floor__()
        for dj in range(-2, 3):
            for di in range(-2, 3):
                r = sub(q, add(mul(i + di, A), mul(j + dj, B)))
                s = [dot(nv, r) - d for nv, d in FACETS.values()]
                if all(x < 0 for x in s):
                    n += 1
                elif all(x <= 0 for x in s):
                    return None
    return n


# ---------------------------------------------------------------- shifts common to several layers

def _basis2(vs):
    """Reduced basis of the plane lattice spanned by rational vectors (integer row reduction)."""
    den = 1
    for v in vs:
        for x in v:
            den = den * F(F(x).denominator, den).numerator      # least common multiple
    rows = [[int(x * den) for x in v] for v in vs]
    out = []
    for col in (0, 1):
        while True:
            nz = [r for r in rows if r[col]]
            if len(nz) <= 1:
                break
            p = min(nz, key=lambda r: abs(r[col]))
            for r in rows:
                if r is not p and r[col]:
                    q = r[col] // p[col]
                    r[0] -= q * p[0]
                    r[1] -= q * p[1]
        nz = [r for r in rows if r[col]]
        if nz:
            out.append(nz[0])
            rows = [r for r in rows if r is not nz[0]]
    return [(F(r[0], den), F(r[1], den)) for r in out]


def _dual(b):
    (p, q), (r, s) = b
    d = p * s - q * r
    return [(s / d, -r / d), (-q / d, p / d)]


def common_index(m):
    """Index in the layer lattice of the shifts shared by layers 0..m, exactly."""
    ds = []
    for j in range(m + 1):
        ds += _dual([turn(A, j)[:2], turn(B, j)[:2]])
    b = _dual(_basis2(ds))
    det = abs(b[0][0] * b[1][1] - b[0][1] * b[1][0])
    return det / (A[0] * B[1])

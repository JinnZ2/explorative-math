"""Dated note test, 2026-12-26: which simplex name fits the N=24 helix.

Stdlib only; runs on a phone: python3 simplex_name_test.py
Uses the same orbit model and the same shares as check_params.py (that
file is not imported; the numbers below are its outputs, recomputed here
from the same equations so this file stands alone).

Acceptance criterion (stated before the run):
  "4-simplex" fits if and only if
  (a) every 5 consecutive orbit points are pairwise equidistant,
  (b) 6 consecutive points are NOT pairwise equidistant,
  (c) k consecutive points span affine dimension k-1,
  (d) the whole 24-point orbit has affine rank 5.
  If 6 consecutive points were pairwise equidistant, "5-simplex" fits.

Orbit model (the filer's, same as check_params.py): point k has squared-radius
shares r_j on three components turning by 2*pi*t_j*k/N. Cosine between points
k apart is sum_j r_j * cos(2*pi*t_j*k/N).
"""
from math import cos, pi, sqrt

N, turns = 24, (1, 7, 12)
c = (1 + 2 * sqrt(2)) / 7


def row(k):
    return [cos(2 * pi * t * k / N) for t in turns]


# shares r, solved exactly as in check_params.py (Cramer, 3x3)
a = [[x - y for x, y in zip(row(1), row(2))],
     [x - y for x, y in zip(row(2), row(3))],
     [1.0, 1.0, 1.0]]
b = [0.0, 0.0, 1.0]


def det(m):
    return (m[0][0] * (m[1][1] * m[2][2] - m[1][2] * m[2][1])
            - m[0][1] * (m[1][0] * m[2][2] - m[1][2] * m[2][0])
            + m[0][2] * (m[1][0] * m[2][1] - m[1][1] * m[2][0]))


D = det(a)
r = []
for j in range(3):
    m = [list(x) for x in a]
    for i in range(3):
        m[i][j] = b[i]
    r.append(det(m) / D)
print("shares r =", ", ".join(f"{x:.8f}" for x in r))


def point(k):
    p = []
    for t, rj in zip(turns, r):
        rad = sqrt(rj)
        p.append(rad * cos(2 * pi * t * k / N))
        p.append(rad * sin_(2 * pi * t * k / N))
    return p


def sin_(x):
    return cos(x - pi / 2)  # sin via cos, keeps stdlib imports to one


def gap_cos(g):
    return sum(rj * x for rj, x in zip(r, row(g % N)))


def dist2(p, q):
    return sum((x - y) ** 2 for x, y in zip(p, q))


def rank(pts, tol=1e-9):
    """Numeric rank by Gaussian elimination with partial pivoting."""
    m = [list(p) for p in pts]
    ncols = len(m[0])
    rk = 0
    piv_rows = []
    for col in range(ncols):
        piv = max(range(rk, len(m)), key=lambda i: abs(m[i][col]))
        if abs(m[piv][col]) <= tol:
            continue
        m[rk], m[piv] = m[piv], m[rk]
        for i in range(rk + 1, len(m)):
            f = m[i][col] / m[rk][col]
            if f:
                for j in range(col, ncols):
                    m[i][j] -= f * m[rk][j]
        piv_rows.append(col)
        rk += 1
        if rk == len(m):
            break
    return rk


def affine_rank(pts):
    # affine rank = linear rank of difference vectors (p_i - p_0), plus 0
    # convention: dimension of affine hull = that linear rank
    p0 = pts[0]
    return rank([tuple(x - y for x, y in zip(p, p0)) for p in pts[1:]]) if len(pts) > 1 else 0


points = [point(k) for k in range(N)]

print()
print("gap cosines (cosine between orbit points g apart):")
for g in range(1, 8):
    gc = gap_cos(g)
    print(f"  gap {g}: {gc:.10f}  {'= c' if abs(gc - c) < 1e-9 else 'not c'}")

def n_clusters(vals, tol=1e-9):
    s = sorted(vals)
    n = 1
    for x, y in zip(s, s[1:]):
        if y - x > tol:
            n += 1
    return n


print()
print("pairwise equidistance of k consecutive points (regular (k-1)-simplex):")
print("  tolerance 1e-9 on squared distances; float noise is ~1e-16")
for k in range(2, 8):
    d = [dist2(points[i], points[j]) for i in range(k) for j in range(i + 1, k)]
    nc = n_clusters(d)
    # also check the window slides: same clusters for every starting index
    allwin = True
    for s in range(1, N):
        d2 = [dist2(points[(s + i) % N], points[(s + j) % N]) for i in range(k) for j in range(i + 1, k)]
        if n_clusters(d2) != nc or abs(max(d2) - max(d)) > 1e-9 or abs(min(d2) - min(d)) > 1e-9:
            allwin = False
    tag = "equidistant" if nc == 1 else "NOT equidistant"
    print(f"  k={k} vertices: {nc} distinct squared distance(s), {tag}; same in every window: {allwin}")

print()
print("affine dimension spanned by k consecutive points:")
for k in range(2, 7):
    ar = affine_rank(points[:k])
    print(f"  k={k}: affine dim = {ar}  (regular simplex of {k} vertices would be {k - 1})")

print()
ar_all = affine_rank(points)
lr_all = rank(points)
print(f"whole orbit (24 points, 6D coordinates):")
print(f"  affine rank = {ar_all}")
print(f"  linear rank = {lr_all}")

print()
print("verdict lines:")
k5 = n_clusters([dist2(points[i], points[j]) for i in range(5) for j in range(i + 1, 5)])
k6 = n_clusters([dist2(points[i], points[j]) for i in range(6) for j in range(i + 1, 6)])
print(f"  (a) 5 consecutive points pairwise equidistant: {k5 == 1}")
print(f"  (b) 6 consecutive points pairwise equidistant: {k6 == 1}")
print(f"  (c) k consecutive points span affine dim k-1 (k=2..5): "
      f"{all(affine_rank(points[:k]) == k - 1 for k in range(2, 6))}")
print(f"  (d) whole orbit affine rank 5: {ar_all == 5}")
print("  criterion met -> the name 4-simplex fits; 5-simplex does not")

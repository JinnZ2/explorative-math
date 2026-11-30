"""cells -- read a 4-polytope's cells and 2-faces, and test them, dimension by dimension.

CC0. Co-authored (JinnZ2, Perplexity). Stdlib only.

For points on one sphere about the origin (every point a vertex of the
hull). toolkit/hull4.py tries every 4-subset; this module anchors the search
at a vertex and tries only triples of its near neighbours, which is what
makes 100-point sets cheap. A facet with no vertex whose near neighbours
inside it span it would be missed, so the module also returns a closure
certificate: every 2-face of every facet found must lie in exactly two
facets found. If it does, the facets found close up into a boundary with
no hole, and no facet was missed.

Readings (each a necessary test, named for what it reads, not for what it
would prove):
  regular_face     a 2-face whose vertices are equidistant from its centroid
                   and whose boundary edges are equal
  one_profile      every vertex of a set sees the same sorted distances to
                   the others (necessary for vertex transitivity)
  uniform_cell     every 2-face regular, all cell edges equal, one_profile
  uniform_reading  one_profile on the whole set, every cell uniform_cell,
                   all edges equal. This is the recursive definition of a
                   uniform polytope with the transitivity step replaced by
                   one_profile; it is a reading, not a proof.
"""
import itertools
import math

DIGITS = 6


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def sub(a, b):
    return [x - y for x, y in zip(a, b)]


def det3(m):
    return (m[0][0] * (m[1][1] * m[2][2] - m[1][2] * m[2][1])
            - m[0][1] * (m[1][0] * m[2][2] - m[1][2] * m[2][0])
            + m[0][2] * (m[1][0] * m[2][1] - m[1][1] * m[2][0]))


def normal4(u, v, w):
    """A vector orthogonal to u, v, w in R^4 (generalised cross product)."""
    rows = [u, v, w]
    out = []
    for k in range(4):
        cols = [c for c in range(4) if c != k]
        out.append(((-1) ** k) * det3([[r[c] for c in cols] for r in rows]))
    return out


def profile(points, i, digits=DIGITS):
    v = points[i]
    ds = sorted(round(math.dist(v, w), digits) for j, w in enumerate(points) if j != i)
    return tuple(ds)


def one_profile(points):
    return len({profile(points, i) for i in range(len(points))}) == 1


def neighbours(points, shells):
    """For each point, the indices in its first `shells` distance shells."""
    out = []
    for i, v in enumerate(points):
        ds = sorted((round(math.dist(v, w), DIGITS), j) for j, w in enumerate(points) if j != i)
        levels = sorted({d for d, _ in ds})[:shells]
        cut = levels[-1]
        out.append([j for d, j in ds if d <= cut])
    return out


def facets(points, shells=2, tol=1e-7):
    """Facets of the hull: (vertex-index tuple, unit outward normal, offset)."""
    nb = neighbours(points, shells)
    found = {}
    owner = {}  # vertex -> facet keys
    for i in range(len(points)):
        for j, k, m in itertools.combinations(nb[i], 3):
            quad = {i, j, k, m}
            if any(quad <= set(f) for f in owner.get(i, ())):
                continue
            p = points[i]
            n = normal4(sub(points[j], p), sub(points[k], p), sub(points[m], p))
            nn = math.sqrt(dot(n, n))
            if nn < 1e-10:
                continue
            n = [x / nn for x in n]
            c = dot(n, p)
            if c < 0:
                n, c = [-x for x in n], -c
            ok = True
            on = []
            for q, w in enumerate(points):
                d = dot(n, w) - c
                if d > tol:
                    ok = False
                    break
                if d > -tol:
                    on.append(q)
            if not ok:
                continue
            key = tuple(on)
            if key not in found:
                found[key] = (key, n, c)
                for q in on:
                    owner.setdefault(q, []).append(key)
    return sorted(found.values())


def faces_of_cell(points, cell, tol=1e-7):
    """2-faces of a 3-dimensional cell (points in a hyperplane), by brute force
    on its vertex triples. Each face is a sorted tuple of indices."""
    idx = list(cell)
    pts = [points[i] for i in idx]
    cen = [sum(c) / len(pts) for c in zip(*pts)]
    # an orthonormal 3-basis of the cell's hyperplane
    basis = []
    for q in pts:
        v = sub(q, cen)
        for b in basis:
            v = sub(v, [dot(v, b) * x for x in b])
        n = math.sqrt(dot(v, v))
        if n > 1e-9:
            basis.append([x / n for x in v])
        if len(basis) == 3:
            break
    loc = [[dot(sub(q, cen), b) for b in basis] for q in pts]
    out = set()
    for a, b, c in itertools.combinations(range(len(loc)), 3):
        u, v = sub(loc[b], loc[a]), sub(loc[c], loc[a])
        n = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]]
        nn = math.sqrt(dot(n, n))
        if nn < 1e-10:
            continue
        n = [x / nn for x in n]
        off = dot(n, loc[a])
        vals = [dot(n, w) - off for w in loc]
        if max(vals) > tol and min(vals) < -tol:
            continue
        out.add(tuple(sorted(idx[t] for t, x in enumerate(vals) if abs(x) <= tol)))
    return sorted(out)


def _ordered(points, face):
    """A face's vertices in boundary order: by angle about the centroid in the
    face's plane (the points of a 2-face of a polytope on a sphere lie on a circle)."""
    pts = [points[i] for i in face]
    cen = [sum(c) / len(pts) for c in zip(*pts)]
    u = sub(pts[0], cen)
    nu = math.sqrt(dot(u, u))
    u = [x / nu for x in u]
    w = None
    for q in pts[1:]:
        v = sub(q, cen)
        v = sub(v, [dot(v, u) * x for x in u])
        nv = math.sqrt(dot(v, v))
        if nv > 1e-9:
            w = [x / nv for x in v]
            break
    ang = [math.atan2(dot(sub(q, cen), w), dot(sub(q, cen), u)) for q in pts]
    return [face[t] for t in sorted(range(len(face)), key=lambda t: ang[t])]


def boundary_edges(points, face):
    o = _ordered(points, face)
    return {(min(a, b), max(a, b)) for a, b in zip(o, o[1:] + o[:1])}


def regular_face(points, face, tol=1e-6):
    pts = [points[i] for i in face]
    cen = [sum(c) / len(pts) for c in zip(*pts)]
    radii = [math.dist(p, cen) for p in pts]
    if max(radii) - min(radii) > tol:
        return False, len(face)
    lens = {round(math.dist(points[a], points[b]), DIGITS) for a, b in boundary_edges(points, face)}
    return len(lens) == 1, len(face)


def cell_edges(points, faces, how="faces"):
    """how = 'faces': an edge is a side of a face, in boundary order (default).
    how = 'nearest': each vertex's two nearest in each face (the first reading,
    kept to reproduce runs/cell_reading_nearest_seed0.json; wrong when a face
    has sides of two lengths)."""
    es = set()
    for f in faces:
        if how == "faces":
            es |= boundary_edges(points, f)
            continue
        for a in f:
            near = sorted((math.dist(points[a], points[b]), b) for b in f if b != a)[:2]
            for _, b in near:
                es.add((min(a, b), max(a, b)))
    return es


def read(points, shells=2, edges="faces", widen_to=None):
    """Facets, faces, closure, and the readings above, for one point set.

    widen_to: if the facets found do not close, search again with one more
    distance shell, up to this many; every attempt is listed in 'attempts'."""
    attempts = []
    while True:
        r = _read(points, shells, edges)
        attempts.append({"shells": shells, "closed": r["closed"], "euler": r["euler"]})
        if r["closed"] or widen_to is None or shells >= widen_to:
            r["attempts"] = attempts
            return r
        shells += 1


def _read(points, shells, edges):
    fs = facets(points, shells)
    face_count = {}
    cells = []
    all_edges = set()
    for key, _, _ in fs:
        faces = faces_of_cell(points, key)
        for f in faces:
            face_count[f] = face_count.get(f, 0) + 1
        regs = [regular_face(points, f) for f in faces]
        es = cell_edges(points, faces, edges)
        all_edges |= es
        lens = {round(math.dist(points[a], points[b]), DIGITS) for a, b in es}
        sub_pts = [points[i] for i in key]
        cells.append({"vertices": len(key), "faces": len(faces),
                      "face_sides": sorted(n for _, n in regs),
                      "faces_regular": all(r for r, _ in regs),
                      "edge_lengths": sorted(lens),
                      "one_profile": one_profile(sub_pts)})
    for c in cells:
        c["uniform_cell"] = c["faces_regular"] and len(c["edge_lengths"]) == 1 and c["one_profile"]
    closed = bool(face_count) and all(v == 2 for v in face_count.values())
    lens = {round(math.dist(points[a], points[b]), DIGITS) for a, b in all_edges}
    kinds = {}
    for c in cells:
        k = (c["vertices"], c["faces"], tuple(c["face_sides"]), c["uniform_cell"])
        kinds[k] = kinds.get(k, 0) + 1
    v, e, f, n = len(points), len(all_edges), len(face_count), len(cells)
    whole_profile = one_profile(points)
    return {"vertices": v, "edges": e, "faces": f, "cells": n,
            "euler": v - e + f - n, "closed": closed, "shells_searched": shells,
            "edge_lengths": sorted(lens), "one_profile": whole_profile,
            "cell_kinds": [{"vertices": k[0], "faces": k[1], "face_sides": list(k[2]),
                            "uniform_cell": k[3], "count": c} for k, c in sorted(kinds.items())],
            "uniform_reading": (closed and whole_profile and len(lens) == 1
                                and all(c["uniform_cell"] for c in cells))}

"""Perplexity's recheck of the parameter block in Kimi's WO-K3 return.

Stdlib only. Not Kimi's code; Kimi sent no code. Run: python3 check_params.py
Model of the orbit (the filer's assumption): point k has squared-radius
shares r_j on three components turning by 2*pi*t_j*k/N, so the cosine
between points k apart is sum_j r_j * cos(2*pi*t_j*k/N).
"""
from math import acos, cos, pi, sqrt

c = (1 + 2 * sqrt(2)) / 7
print(f"c = (1+2*sqrt2)/7 = {c:.10f}")
for n, exact_cos, exact_sec in ((5, (sqrt(2) - 1) / 2, 3 + 2 * sqrt(2)),
                                (6, 3 - 2 * sqrt(2), 4 + 2 * sqrt(2))):
    cd = c / (1 + (n - 2) * c)
    d = acos(cd)
    print(f"n={n}: cos d = {cd:.10f} (closed form {exact_cos:.10f})  "
          f"1+sec d = {1 + 1 / cd:.10f} (closed form {exact_sec:.10f})  "
          f"w = 2*pi/d = {2 * pi / d:.9f}")

N, turns = 24, (1, 7, 12)
def row(k):
    return [cos(2 * pi * t * k / N) for t in turns]
# unknown shares r: gap1 = gap2, gap2 = gap3, shares sum to 1 (3x3, Cramer)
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
for k in range(1, 7):
    g = sum(rj * x for rj, x in zip(r, row(k)))
    print(f"gap {k}: cosine = {g:.10f}  {'= c' if abs(g - c) < 1e-9 else 'not c'}")
distinct = len({tuple(round(x, 9) for t in turns for x in (cos(2*pi*t*k/N), __import__('math').sin(2*pi*t*k/N))) for k in range(N)})
print("distinct points in one period of 24:", distinct)
print("turn 12 of 24 is a half turn: sin(pi*k) = 0, so that component moves on one line; span = 2 + 2 + 1 = 5")

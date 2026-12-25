"""spectrum -- Fourier transform of any length, windows, small least squares.
CC0. Co-authored (Claude, 2026-12-25). Stdlib only.

fft(a)              discrete Fourier transform, any length: halving for powers of two,
                    Bluestein's chirp method otherwise (float rounding, about 1e-12)
rfft_pair(x, y)     two real series in one transform; bins 0 .. n//2 of each
irfft_pair(X, Y, n) the way back for two one-sided spectra
hann(n)             Hann window, both end points zero (numpy.hanning's form)
solve, lstsq        Gaussian elimination; least squares by the normal equations
percentile          linear interpolation between order statistics
ranks, correlation  plain rank and Pearson correlation
"""
import cmath
import functools
import math


@functools.lru_cache(maxsize=None)
def _twiddle(n):
    return tuple(cmath.exp(-2j * math.pi * k / n) for k in range(n // 2))


def _fft2(a):
    n = len(a)
    if n == 1:
        return list(a)
    if n == 2:
        return [a[0] + a[1], a[0] - a[1]]
    e, o = _fft2(a[::2]), _fft2(a[1::2])
    t = [w * x for w, x in zip(_twiddle(n), o)]
    return [x + y for x, y in zip(e, t)] + [x - y for x, y in zip(e, t)]


@functools.lru_cache(maxsize=8)
def _chirp(n):
    m = 1
    while m < 2 * n - 1:
        m *= 2
    # k*k mod 2n keeps the angle small, so the chirp stays accurate for large k
    c = [cmath.exp(-1j * math.pi * (k * k % (2 * n)) / n) for k in range(n)]
    b = [0j] * m
    for k in range(n):
        b[k] = c[k].conjugate()
        if k:
            b[m - k] = b[k]
    return m, c, _fft2(b)


def fft(a):
    n = len(a)
    if n == 0:
        raise ValueError("empty series")
    if n & (n - 1) == 0:
        return _fft2([complex(x) for x in a])
    m, c, fb = _chirp(n)
    fa = _fft2([x * w for x, w in zip(a, c)] + [0j] * (m - n))
    # inverse transform by conjugation
    p = _fft2([(x * y).conjugate() for x, y in zip(fa, fb)])
    return [p[k].conjugate() / m * c[k] for k in range(n)]


def rfft_pair(x, y):
    n = len(x)
    f = fft([complex(a, b) for a, b in zip(x, y)])
    X, Y = [], []
    for k in range(n // 2 + 1):
        a, b = f[k], f[-k % n].conjugate()
        X.append((a + b) / 2)
        Y.append((a - b) / 2j)
    return X, Y


def irfft_pair(X, Y, n):
    f = [0j] * n
    for k in range(n // 2 + 1):
        a, b = X[k], Y[k]
        if k == 0 or 2 * k == n:            # these bins are real in a real series
            a, b = complex(a.real), complex(b.real)
        f[k] = a + 1j * b
        if 0 < k and 2 * k != n:
            f[n - k] = a.conjugate() + 1j * b.conjugate()
    g = fft([z.conjugate() for z in f])
    return [z.real / n for z in g], [-z.imag / n for z in g]


def hann(n):
    return [0.5 - 0.5 * math.cos(2 * math.pi * i / (n - 1)) for i in range(n)]


def solve(m, v):
    """Solve m x = v by elimination with row exchange."""
    n = len(v)
    a = [list(r) + [b] for r, b in zip(m, v)]
    for c in range(n):
        p = max(range(c, n), key=lambda r: abs(a[r][c]))
        if abs(a[p][c]) < 1e-300:
            raise ZeroDivisionError("singular system")
        a[c], a[p] = a[p], a[c]
        for r in range(c + 1, n):
            f = a[r][c] / a[c][c]
            if f:
                a[r] = [x - f * y for x, y in zip(a[r], a[c])]
    x = [0.0] * n
    for c in range(n - 1, -1, -1):
        x[c] = (a[c][n] - sum(a[c][k] * x[k] for k in range(c + 1, n))) / a[c][c]
    return x


def lstsq(cols, y):
    """Coefficients c minimising |sum c_j cols_j - y|. cols: list of columns."""
    g = [[sum(a * b for a, b in zip(p, q)) for q in cols] for p in cols]
    return solve(g, [sum(a * b for a, b in zip(p, y)) for p in cols])


def line_slope(x, y):
    mx, my = sum(x) / len(x), sum(y) / len(y)
    return (sum((a - mx) * (b - my) for a, b in zip(x, y))
            / sum((a - mx) ** 2 for a in x))


def interp(v, xs, ys):
    """Piecewise-linear reading of (xs, ys) at v; xs increasing; ends held flat."""
    if v <= xs[0]:
        return ys[0]
    if v >= xs[-1]:
        return ys[-1]
    lo, hi = 0, len(xs) - 1
    while hi - lo > 1:
        m = (lo + hi) // 2
        if xs[m] <= v:
            lo = m
        else:
            hi = m
    return ys[lo] + (ys[hi] - ys[lo]) * (v - xs[lo]) / (xs[hi] - xs[lo])


def unwrap(angles):
    out, shift = [angles[0]], 0.0
    for p, q in zip(angles, angles[1:]):
        d = q - p
        shift -= 2 * math.pi * round(d / (2 * math.pi))
        out.append(q + shift)
    return out


def percentile(v, q):
    s = sorted(v)
    i = (len(s) - 1) * q / 100.0
    k = int(i)
    return s[k] if k + 1 >= len(s) else s[k] + (s[k + 1] - s[k]) * (i - k)


def correlation(x, y):
    mx, my = sum(x) / len(x), sum(y) / len(y)
    sx = math.sqrt(sum((a - mx) ** 2 for a in x))
    sy = math.sqrt(sum((b - my) ** 2 for b in y))
    return sum((a - mx) * (b - my) for a, b in zip(x, y)) / (sx * sy)


def ranks(v):
    r = [0.0] * len(v)
    for k, i in enumerate(sorted(range(len(v)), key=lambda i: v[i])):
        r[i] = float(k)
    return r

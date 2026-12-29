#!/usr/bin/env python3
"""
irreversible (letter left void): which "irreversible" does each equation hold, and what can each measure see?
STATUS: PROPOSED instrument, co-authored (2026-12-27). CC0. stdlib only. Doc: docs/irreversible_2026-12-27.md
Predictions were written first: docs/raw_logs_2026-12-27/PREDICTIONS.md. Misses are reported in the doc.

  e1  recovery time near an edge, five systems, and the loop left by a slow sweep
  e2  the pause after release, against how long it was held down
  e3  the tipping equation run backwards, at more and more digits
  e4  heat given off by a fall, a full loop, and a free return
  e5  resetting a bit: heat, entropy made, record left, against how slowly it is done
  e6  a bit left alone at temperature: record, heat, entropy
  e7  a lake equation with one knob
  e8  a training step as a map, and a small net run backwards
  e9  a reversible world that forgets (Kac ring)
  e10 bits overwritten against facts lost

SCOPE: toys, in their own units. They show what an equation can and can't do, never how big an
effect is in a model, an animal or a chip.
  deep  (by name only) the two-pasts pair from e8, at 50 digits
USAGE  python3 experiments/irreversible.py           all ten, about 1 minute on one core; writes runs/irreversible_seed0.json
       python3 experiments/irreversible.py --small   fewer starts, about 20 seconds; own run file
       python3 experiments/irreversible.py e1 e5 ... named parts, printed only
       python3 experiments/irreversible.py --selftest
The seeds are fixed inside each part, so the 0 in the run file's name is only a label.
"""
import math, random, struct, sys
from decimal import Decimal as Dec, getcontext
from fractions import Fraction as Fr
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import emlib

def rk4(f, x, t, dt):
    a = f(x, t); b = f(x + dt * a / 2, t + dt / 2); c = f(x + dt * b / 2, t + dt / 2); d = f(x + dt * c, t + dt)
    return x + dt * (a + 2 * b + 2 * c + d) / 6

def slope(xs, ys):
    X = [math.log(x) for x in xs]; Y = [math.log(y) for y in ys]; mx = sum(X) / len(X); my = sum(Y) / len(Y)
    return sum((a - mx) * (b - my) for a, b in zip(X, Y)) / sum((a - mx) ** 2 for a in X)

# ---------------------------------------------------------------- e1
A3 = 1 / math.sqrt(3); RC = 2 / (3 * math.sqrt(3))            # the fold of x' = r + x - x^3
def recovery(f, xeq, lam_guess, kick):
    """time until a small kick has shrunk to 1/e, measured by integrating"""
    x = xeq + kick; dt = 0.01 / lam_guess; t = 0.0
    while abs(x - xeq) > abs(kick) / math.e: x = rk4(lambda y, s: f(y), x, t, dt); t += dt
    return t
def bisect(g, a, b, n=200):
    fa = g(a)
    for _ in range(n):
        m = (a + b) / 2
        if (g(m) > 0) == (fa > 0): a = m
        else: b = m
    return (a + b) / 2

def loop_area(eps, floor=None):
    """sweep the pressure there and back; area between the way down and the way up.
    floor None: the fold, r from -0.8 to 0.8. floor given: the free edge x' = r x - x^2 + floor, in y = ln x."""
    if floor is None:
        f = lambda x, r: r + x - x ** 3; lo, hi, x0 = -0.8, 0.8, bisect(lambda x: -0.8 + x - x ** 3, -2, -0.6); val = lambda x: x
        up = 1
    else:
        f = lambda y, r: r - math.exp(y) + (floor * math.exp(-y) if floor else 0.0)
        lo, hi, x0 = -1.0, 1.0, math.log((1 + math.sqrt(1 + 4 * floor)) / 2); val = math.exp; up = -1
    dt = 0.02; n = int((hi - lo) / eps / dt); dr = (hi - lo) / n; x = x0; there = []
    r = lo if up > 0 else hi
    for i in range(n):
        x = rk4(lambda y, s: f(y, r + up * eps * s), x, 0.0, dt); r += up * dr; there.append(val(x))
    area = 0.0
    for i in range(n):
        x = rk4(lambda y, s: f(y, r - up * eps * s), x, 0.0, dt); r -= up * dr
        if i < n - 1: area += abs(val(x) - there[n - 2 - i]) * dr
    return area

def e1(out=print):
    d = [10 ** -k for k in (1, 2, 3, 4)]
    rows = {}
    rows["free: transcritical        x' = r x - x^2"] = [recovery(lambda x, r=q: r * x - x * x, q, q, 1e-3 * q) for q in d]
    def fold(q):
        r = RC - q; xe = bisect(lambda x: r + x - x ** 3, -2.0, -A3); lam = 3 * xe * xe - 1
        return recovery(lambda x: r + x - x ** 3, xe, lam, -1e-3 * (abs(xe) - A3))
    rows["hysteresis: fold           x' = r + x - x^3"] = [fold(q) for q in d]
    rows["hysteresis: sub. pitchfork x' = r x + x^3 - x^5"] = [recovery(lambda x, r=-q: r * x + x ** 3 - x ** 5, 0.0, q, 1e-3 * math.sqrt(q)) for q in d]
    out("recovery time (own units) at distance d from the edge")
    out(f"  {'':50s}" + "".join(f"d={q:<9g}" for q in d) + "slope")
    res = {}
    for k, v in rows.items():
        res[k] = slope(d[1:], v[1:]); out(f"  {k:50s}" + "".join(f"{t:<11.4g}" for t in v) + f"{res[k]:+.2f}")
    ends = [p + w * w / 2 for p, w in ((Fr(3, 2), Fr(1)), (Fr(0), Fr(2)))]      # exact: v' = -1 stops a speed w in w^2/2
    out("  merge: dry friction, v' = -1 until it stops: a kick of size d is over in time d. Nothing stretches")
    out(f"  dry friction, exact: start (place 3/2, speed 1) stops at {ends[0]}; start (0, 2) stops at {ends[1]}; same = {ends[0] == ends[1]}")
    out("loop left by a slow there-and-back sweep, area")
    areas = {}
    for name, fl, es in (("fold", None, (1e-2, 3e-3, 1e-3, 3e-4)), ("free edge, floor 1e-6", 1e-6, (1e-2, 3e-3, 1e-3, 3e-4)), ("free edge, no floor", 0.0, (1e-2, 3e-3, 1e-3))):
        areas[name] = [loop_area(e, fl) for e in es]
        out(f"  {name:24s}" + "  ".join(f"speed {e:g}: {A:.3f}" for e, A in zip(es, areas[name])))
    return res, areas, ends

# ---------------------------------------------------------------- e2
def pause_run(hold, sig, rng, x0=1.0, dt=0.02, cap=80.0):
    x = x0; s = sig * math.sqrt(dt); g = rng.gauss
    for _ in range(int(round(hold / dt))): x += dt * (-x - x ** 3) + (s * g(0, 1) if sig else 0.0)
    t = 0.0
    while abs(x) < 0.5 and t < cap: x += dt * (x - x ** 3) + (s * g(0, 1) if sig else 0.0); t += dt
    return t, x
def e2(out=print, runs=400):
    out("held down at r = -1 for a time, then let go at r = +1. x' = r x - x^3. Start on the + side")
    out("  pause = time after release to get halfway back. never = a twin started at 0, never on either side")
    holds = (0.5, 2, 4, 8, 12, 16); res = {}
    for sig in (0.0, 1e-4, 1e-2):
        rng = random.Random(1); n = runs if sig else 1; row = []
        for h in holds:
            R = [pause_run(h, sig, rng) for _ in range(n)]
            row.append((sum(r[0] for r in R) / n, sum(abs(r[1]) >= 0.5 for r in R) / n, sum(r[1] > 0 for r in R) / n))
        nv = [pause_run(8, sig, rng, 0.0) for _ in range(n)]; never = sum(r[0] for r in nv) / n
        res[sig] = (row, never)
        out(f"  noise {sig:g}   hold     " + "".join(f"{h:<8g}" for h in holds) + ("never" if sig else "never: stays at 0"))
        out("             pause    " + "".join(f"{r[0]:<8.2f}" for r in row) + (f"{never:.2f}" if sig else ""))
        out("             came back" + "".join(f"{r[1]:<8.0%}" for r in row))
        out("             same side" + "".join(f"{r[2]:<8.0%}" for r in row))
        if sig:                                                   # on paper: a Gaussian that shrinks, then grows
            pred = [0.5 * (1 + math.erf(math.exp(-h) / math.sqrt(2 - math.exp(-2 * h)) / sig / math.sqrt(2) / math.sqrt((1 - math.exp(-2 * h)) / 2 + .5))) for h in holds]
            out("             on paper " + "".join(f"{p:<8.0%}" for p in pred))
    return res

# ---------------------------------------------------------------- e3
def e3(out=print, r="0.40", dt="0.01"):
    """x -> x + dt (r + x - x^3) is one-to-one for a small dt, so each step has an exact inverse. How many digits does it take?"""
    def go(T, digits, x0):
        getcontext().prec = digits; R, h = Dec(r), Dec(dt); x = Dec(x0); n = int(T / float(dt)); lost = 0.0
        for _ in range(n): x = x + h * (R + x - x ** 3)
        end = x
        for _ in range(n):
            y = x
            for _ in range(60):                                   # Newton for y + h f(y) = x
                step = (y + h * (R + y - y ** 3) - x) / (1 + h * (1 - 3 * y * y)); y -= step
                if abs(step) < Dec(10) ** (-digits + 2): break
            x = y
            if abs(x) > 3: return float(end), None
        return float(end), float(abs(x - Dec(x0)))
    out(f"x' = {r} + x - x^3, past the fold ({RC:.4f}). Start -0.9, tips over, then the same steps undone")
    res = {}
    for digits in (16, 32, 64):
        last = 0
        for T in range(4, 80, 2):
            e, err = go(T, digits, "-0.9")
            if err is not None and err < 1e-3: last = T
            else: break
        res[digits] = last
        out(f"  {digits:3d} digits carried: start recovered to 0.001 for runs up to T = {last}")
    (d1, t1), (d2, t2) = (32, res[32]), (64, res[64]); rate = (d2 - d1) / (t2 - t1)
    xs = bisect(lambda x: float(r) + x - x ** 3, 0.7, 2.0); lam = 3 * xs * xs - 1; h = float(dt)
    out(f"  digits per time unit, measured {rate:.2f}; on paper {-math.log10(1 - h * lam) / h:.2f} (shrink rate {lam:.2f} at the new rest)")
    def fwd(x0, T=40):
        getcontext().prec = 80; x, h_, R = Dec(x0), Dec(dt), Dec(r)
        for _ in range(int(T / h)): x = x + h_ * (R + x - x ** 3)
        return x
    gap = abs(fwd("-0.9") - fwd("-0.8")); res["gap"] = float(gap)
    out(f"  two starts, -0.9 and -0.8, after T = 40: {float(gap):.1e} apart. A 16-digit machine reads them as one number; the equation never does")
    getcontext().prec = 28
    return res, rate

# ---------------------------------------------------------------- e4
def V(x, r): return -r * x - x * x / 2 + x ** 4 / 4
def e4(out=print):
    """x' = -dV/dx with friction 1. Multiply by x': heat per time = x'^2 = -dV/dt at fixed r."""
    r = RC + 1e-4; x = -A3 - 0.05; dt = 0.01; q = 0.0; x0 = x
    for _ in range(200000):
        f = r + x - x ** 3; y = rk4(lambda z, s: r + z - z ** 3, x, 0, dt); q += ((y - x) / dt) ** 2 * dt; x = y
        if x > 1 and abs(f) < 1e-10: break
    out(f"one fall from the edge: heat {q:.4f}, drop in potential {V(x0, r) - V(x, r):.4f}, on paper 0.75 at the edge itself")
    out("full slow loop, r from -0.8 to 0.8 and back:  heat (friction)   work put in by the knob")
    res = []
    for eps in (1e-2, 3e-3, 1e-3, 3e-4):
        dt = 0.02; n = int(1.6 / eps / dt); r = -0.8; x = bisect(lambda z: -0.8 + z - z ** 3, -2, -0.6); q = w = 0.0; a = x
        for sgn in (1, -1):
            for _ in range(n):
                y = rk4(lambda z, s: r + sgn * eps * s + z - z ** 3, x, 0.0, dt); q += (y - x) ** 2 / dt
                w += -(x + y) / 2 * sgn * eps * dt; r += sgn * eps * dt; x = y
        res.append((eps, q, w)); out(f"  speed {eps:<8g} {q:26.4f} {w:18.4f}   energy left over {V(x, r) - V(a, -0.8):+.4f}")
    out("the free edge (x' = r x - x^2 + 1e-6), r from 1 to -1 and back:")
    free = []
    for eps in (1e-2, 3e-3, 1e-3, 3e-4):
        n = int(2 / eps / .02); r = 1.0; y = 0.0; q = 0.0
        for sgn in (-1, 1):
            for _ in range(n):
                z = rk4(lambda u, s: r + sgn * eps * s - math.exp(u) + 1e-6 * math.exp(-u), y, 0, .02)
                q += (math.exp(z) - math.exp(y)) ** 2 / .02; r += sgn * eps * .02; y = z
        free.append((eps, q)); out(f"  speed {eps:<8g} {q:26.4f}")
    return res, free

# ---------------------------------------------------------------- e5, e6: one particle at temperature kT = 1, friction 1
LN2 = math.log(2)
class Well:
    def __init__(self, M=161, L=2.0): self.M, self.h = M, 2 * L / (M - 1); self.x = [-L + i * self.h for i in range(M)]
    def step(self, p, v, dt):
        """implicit step of the drift-diffusion equation; rates obey detailed balance exactly"""
        M, k = self.M, 1 / self.h ** 2; B = lambda u: 1 - u / 2 if abs(u) < 1e-8 else u / math.expm1(u)
        up = [k * B(v[i + 1] - v[i]) for i in range(M - 1)]; dn = [k * B(v[i] - v[i + 1]) for i in range(M - 1)]
        c = [0.0] * M; d = [0.0] * M
        for i in range(M):
            diag = 1 + dt * ((up[i] if i < M - 1 else 0) + (dn[i - 1] if i else 0)); lo = -dt * up[i - 1] if i else 0.0
            m = diag - (lo * c[i - 1] if i else 0.0); c[i] = (-dt * dn[i] / m) if i < M - 1 else 0.0; d[i] = (p[i] - (lo * d[i - 1] if i else 0.0)) / m
        q = [0.0] * M; q[-1] = d[-1]
        for i in range(M - 2, -1, -1): q[i] = d[i] - c[i] * q[i + 1]
        return q
    def rest(self, v, keep=lambda x: True):
        m = min(v); w = [math.exp(m - a) if keep(x) else 0.0 for a, x in zip(v, self.x)]; s = sum(w); return [a / s for a in w]
    def S(self, p): return -sum(a * math.log(a) for a in p if a > 0)
def bits_left(pl, pr):
    """bits about 'was it left or right?' still in the final place, for a fair coin at the start"""
    s = 0.0
    for a, b in zip(pl, pr):
        m = (a + b) / 2
        if a > 0: s += .5 * a * math.log2(a / m)
        if b > 0: s += .5 * b * math.log2(b / m)
    return s
def drive(w, p, pot, T, n):
    """pot(s) for s in 0..1 gives the landscape. Returns final p, heat to the surroundings, work in"""
    dt = T / n; v = pot(0.0); work = 0.0; e0 = sum(a * b for a, b in zip(p, v))
    for k in range(1, n + 1):                                     # midpoint rule: the plain sum adds a cost for each jump of the knob
        u = pot(k / n); q = w.step(p, u, dt); work += sum((a + b) / 2 * (c - d) for a, b, c, d in zip(p, q, u, v)); p, v = q, u
    return p, work - (sum(a * b for a, b in zip(p, v)) - e0), work
def reset_pot(w, H=12.0, F=8.0):
    x2 = [x * x for x in w.x]
    def pot(s):
        s *= 4; g = 1 - s if s < 1 else 0.0 if s < 2 else s - 2 if s < 3 else 1.0
        f = 0.0 if s < 1 else F * (s - 1) if s < 2 else F if s < 3 else F * (4 - s)
        return [H * (a * a - 2 * g * a) - f * x for a, x in zip(x2, w.x)]
    return pot
def e5(out=print, n=1200, times=(1, 4, 16, 64, 256)):
    w = Well(); pot = reset_pot(w); v0 = pot(0.0); L, R = (lambda x: x < 0), (lambda x: x > 0)
    half = w.rest(v0); pl, pr = w.rest(v0, L), w.rest(v0, R); res = []
    out("reset to the right-hand well, bit unknown at the start. Heat in units of kT; kT ln 2 = 0.6931")
    out("  time     heat    heat-ln2   x time   ended right   entropy made   bits left of 1")
    for T in times:
        a, ha, wa = drive(w, pl, pot, T, n); b, hb, wb = drive(w, pr, pot, T, n)
        p = [(i + j) / 2 for i, j in zip(a, b)]; heat = (ha + hb) / 2; ok = sum(q for q, x in zip(p, w.x) if x > 0)
        made = heat + w.S(p) - w.S(half); left = bits_left(a, b); res.append((T, heat, ok, made, left))
        out(f"  {T:<6g} {heat:7.4f} {heat - LN2:9.4f} {(heat - LN2) * T:9.2f} {ok:11.2%} {made:14.4f} {left:16.5f}")
    out("moving a bit whose value is known (one well, slid from -1 to +1; nothing merges):")
    known = []
    def slide(s): c = -1 + 2 * s; return [32 * (x - c) ** 2 for x in w.x]
    for T in times:
        p, h, _ = drive(w, w.rest(slide(0)), slide, T, n); known.append((T, h)); out(f"  {T:<6g} {h:7.4f}")
    return res, known
def e6(out=print):
    w = Well(); res = []
    out("a known bit, left alone at temperature kT in two wells. Barrier in kT")
    out("  barrier   time to lose half a bit   at the end: bits left   heat given off   entropy gained (ln 2 = 0.693)")
    for H in (2.0, 4.0, 6.0):
        v = [H * (x * x - 1) ** 2 for x in w.x]; pl, pr = w.rest(v, lambda x: x < 0), w.rest(v, lambda x: x > 0); s0 = w.S(pl)
        t = 0.0; dt = 0.02 * math.exp(H) / H; half = None; h = 0.0
        for _ in range(900):
            a = w.step(pl, v, dt); h += sum((p - q) * c for p, q, c in zip(pl, a, v)); pl = a; pr = w.step(pr, v, dt); t += dt
            b = bits_left(pl, pr)
            if half is None and b < .5: half = t
            if b < 1e-4: break
        res.append((H, half, b, h, w.S(pl) - s0)); out(f"  {H:<8g} {half:20.2f} {b:26.5f} {h:17.4f} {w.S(pl) - s0:19.4f}")
    return res

# ---------------------------------------------------------------- e7
def e7(out=print):
    """dP/dt = load - s P + P^2/(1 + P^2): phosphorus in a lake; s = how fast it washes out. After Carpenter and others 1999"""
    f = lambda P, l, s: l - s * P + P * P / (1 + P * P)
    def settle(P, l, s):
        for _ in range(40000): P += 0.05 * f(P, l, s)
        return P
    kinds = []
    out("  wash-out s   clear   tips at load   comes back at load   after load is cut to 0")
    for s in (0.70, 0.60, 0.45):
        P = settle(0.0, 0.0, s); clear = P; tip = back = None; l = 0.0; prev = P
        while l < 0.3 and tip is None:
            l += 0.001; P = settle_fast(f, P, l, s); 
            if P - prev > 0.15: tip = l
            prev = P
        top = P if tip else settle_fast(f, 0.0, 0.3, s); P = top; prev = P; m = l
        while m > 0 and back is None:
            m = max(0.0, m - 0.001); P = settle_fast(f, P, m, s)
            if prev - P > 0.15: back = m
            prev = P
        end = settle(P, 0.0, s); kinds.append((s, tip, back, end))
        out(f"  {s:<12g} {clear:<7.2f} {tip and round(tip, 3) or 'no jump':<14} {back if back is None else round(back, 3)!s:<20} {end:.2f}")
    s = 0.45; P = kinds[-1][3]; edge = bisect(lambda x: f(x, 0, s), 0.2, 1.05)
    out(f"  s = 0.45 again, load 0, stuck at {P:.2f}. The other rest is 0; the ridge between them is at {edge:.2f}")
    a = settle(P, 0.0, 0.60); b = settle(a, 0.0, 0.45); out(f"    wash-out raised to 0.60 for a while, then put back to 0.45: ends at {b:.2f}")
    out(f"    phosphorus taken out by hand to {edge - .02:.2f}: ends at {settle(edge - .02, 0, s):.2f}; only to {edge + .02:.2f}: ends at {settle(edge + .02, 0, s):.2f}")
    return kinds, b
def settle_fast(f, P, l, s):
    for _ in range(6000):
        d = f(P, l, s); P += 0.05 * d
        if abs(d) < 1e-7: break
    return P

# ---------------------------------------------------------------- e8, e10
class Net:
    """keys -> tanh -> answers; one weight list so each step is a map on one point"""
    def __init__(self, rng, D=8, H=10, K=4): self.D, self.H, self.K = D, H, K; self.w = [rng.gauss(0, .5) for _ in range(D * H + H * K)]
    def grad(self, w, k, y):
        D, H, K = self.D, self.H, self.K; o = D * H
        h = [math.tanh(sum(w[i * D + j] * k[j] for j in range(D))) for i in range(H)]
        z = [sum(w[o + c * H + i] * h[i] for i in range(H)) for c in range(K)]; m = max(z); e = [math.exp(a - m) for a in z]; s = sum(e)
        g = [a / s for a in e]; g[y] -= 1; bk = [sum(g[c] * w[o + c * H + i] for c in range(K)) * (1 - h[i] * h[i]) for i in range(H)]
        return [bk[i] * k[j] for i in range(H) for j in range(D)] + [g[c] * h[i] for c in range(K) for i in range(H)]
    def right(self, fs, w=None):
        w = w or self.w; D, H, K = self.D, self.H, self.K; o = D * H; n = 0
        for k, y in fs:
            h = [math.tanh(sum(w[i * D + j] * k[j] for j in range(D))) for i in range(H)]
            z = [sum(w[o + c * H + i] * h[i] for i in range(H)) for c in range(K)]; n += z[y] == max(z)
        return n / len(fs)
def facts(rng, n, D=8, K=4):
    out = []
    for _ in range(n):
        k = [rng.gauss(0, 1) for _ in range(D)]; s = math.sqrt(sum(a * a for a in k)); out.append(([a / s * 1.5 for a in k], rng.randrange(K)))
    return out
def learn(net, w, seq, eta, grid=None, keep=False):
    rem = []
    for k, y in seq:
        w = [a - eta * g for a, g in zip(w, net.grad(w, k, y))]
        if grid:
            r = [round(a / grid) * grid for a in w]
            if keep: rem.append([a - b for a, b in zip(w, r)])
            w = r
    return w, rem
def unlearn(net, w, seq, eta, rem=None):
    """undo each step: find u with u - eta grad(u) = w, by repeating u <- w + eta grad(u)"""
    for n, (k, y) in enumerate(reversed(seq)):
        if rem: w = [a + b for a, b in zip(w, rem[len(seq) - 1 - n])]
        u = w[:]
        for _ in range(200):
            v = [a + eta * g for a, g in zip(w, net.grad(u, k, y))]; d = max(abs(a - b) for a, b in zip(u, v)); u = v
            if d < 1e-15: break
            if d > 1e3: return None
        else:
            if d > 1e-9: return None                              # no single answer found
        w = u
    return w
ARMS = [("step 0.01, 2,100 steps", .01, 2100, None, 0, 0), ("step 0.03, 700 steps", .03, 700, None, 0, 0),
        ("step 0.1, 210 steps", .1, 210, None, 0, 0), ("step 0.3, 70 steps", .3, 70, None, 0, 0),
        ("step 0.03, weights rounded to 2^-12", .03, 700, 2 ** -12, 0, 0), ("same, rounding remainders kept", .03, 700, 2 ** -12, 1, 0),
        ("step 0.03, 1 step in 100 missing from log", .03, 700, None, 0, .01)]
def one(s, eta, n, gr, kp, miss):
    rng = random.Random(s); net = Net(rng); old, new = facts(rng, 8), facts(rng, 8)
    w0, _ = learn(net, net.w, [rng.choice(old) for _ in range(3000)], .1); seq = [rng.choice(new) for _ in range(n)]
    if gr: w0 = [round(a / gr) * gr for a in w0]
    w1, rem = learn(net, w0, seq, eta, gr, kp); log = [q for q in seq if not (miss and rng.random() < miss)]
    w2 = unlearn(net, w1, log, eta, rem); err = max(abs(a - b) for a, b in zip(w2, w0)) if w2 else None
    twin = None
    if w2 and err > 1e-2 and not gr and not miss:                  # a different past? play it forward and see where it lands
        w3, _ = learn(net, w2, seq, eta); twin = max(abs(a - b) for a, b in zip(w3, w1))
    return net.right(old, w0), net.right(old, w1), net.right(old, w2) if w2 else None, err, twin
def e8(out=print, seeds=8, arms=ARMS):
    g = lambda w, e: w - e * (w ** 3 - w)
    out(f"one weight, loss w^4/4 - w^2/2, step 1/6, exact fractions: from 1 -> {g(Fr(1), Fr(1, 6))}, from 2 -> {g(Fr(2), Fr(1, 6))}")
    grid = [Fr(k, 200) - 2 for k in range(801)]
    ok = [n for n in range(2, 21) if all(g(b, Fr(1, n)) > g(a, Fr(1, n)) for a, b in zip(grid, grid[1:]))]
    out(f"  on -2..2 the step is one-to-one from 1/{min(ok)} down (the slope of the pull is at most 11 there, so theory says 1/11)")
    out("small net, 120 weights. Learns 8 old facts, then only 8 new ones. Then the new steps are undone one by one, from")
    out("the final weights, the log of new facts and the step size. Old facts are never shown again. Coin-toss level = 0.25")
    out("  arm                                        old: before  after new  undone   runs back to the start   no answer   weight error, median")
    res = {}
    for name, *a in arms:
        rows = [one(s, *a) for s in range(seeds)]; good = [r for r in rows if r[2] is not None]; m = lambda i, R: sum(r[i] for r in R) / len(R)
        res[name] = rows; back = sum(r[3] < 1e-3 for r in good); errs = sorted(r[3] for r in good)
        out(f"  {name:43s}{m(0, rows):<13.2f}{m(1, rows):<11.2f}{(f'{m(2, good):.2f}' if good else '-'):<9}{f'{back} of {seeds}':<25}{seeds - len(good):<12}{(f'{errs[len(errs) // 2]:.0e}' if good else '-')}")
    tw = [(n, s, r[3], r[4], r[2]) for n, R in res.items() for s, r in enumerate(R) if r[4] is not None and r[4] < 1e-9]
    for n, s, e, t, k in tw: out(f"  two pasts, one present: {n}, seed {s}: true start had 8 of 8 old facts. Another start, {e:.2f} away in one weight, had {k * 8:.0f} of 8. Same training, same net, within {t:.0e}")
    if not tw: out("  no second start landing on the same net was found in these runs")
    return res, tw
def deep(out=print, seed=6, digits=50):
    """the seed 6 pair again at 50 digits: is it one net, or two that a 16-digit machine can't tell apart?"""
    getcontext().prec = digits; D, H, K = 8, 10, 4; o = D * H; one_ = Dec(1)
    def grad(w, k, y):
        h = []
        for i in range(H): e = (2 * sum(w[i * D + j] * k[j] for j in range(D))).exp(); h.append((e - 1) / (e + 1))
        z = [sum(w[o + c * H + i] * h[i] for i in range(H)).exp() for c in range(K)]; s = sum(z); g = [a / s for a in z]; g[y] -= 1
        bk = [sum(g[c] * w[o + c * H + i] for c in range(K)) * (one_ - h[i] * h[i]) for i in range(H)]
        return [bk[i] * k[j] for i in range(H) for j in range(D)] + [g[c] * h[i] for c in range(K) for i in range(H)]
    rng = random.Random(seed); net = Net(rng); old, new = facts(rng, 8), facts(rng, 8)
    w0, _ = learn(net, net.w, [rng.choice(old) for _ in range(3000)], .1); seq = [rng.choice(new) for _ in range(210)]; eta = Dec("0.1")
    dseq = [([Dec(a) for a in k], y) for k, y in seq]; w = [Dec(a) for a in w0]
    fwd = lambda w: [w := [a - eta * g for a, g in zip(w, grad(w, k, y))] for k, y in dseq][-1]
    end = fwd(w); u = end; worst = Dec(0)
    for k, y in reversed(dseq):                                   # same repeat-until-it-settles as unlearn(), now to 50 digits
        t, v = u, u
        for _ in range(2000):
            v = [a + eta * g for a, g in zip(t, grad(u, k, y))]; d = max(abs(a - b) for a, b in zip(u, v)); u = v
            if d < Dec(10) ** (-digits + 6): break
        worst = max(worst, d)
    apart = max(abs(a - b) for a, b in zip(u, w)); land = max(abs(a - b) for a, b in zip(fwd(u), end))
    out(f"{digits} digits, seed {seed}: the two starts are {float(apart):.2f} apart in one weight, know {net.right(old, w0) * 8:.0f} and {net.right(old, [float(a) for a in u]) * 8:.0f} of 8 old facts,")
    out(f"  and after the same 210 steps they are {float(land):.0e} apart (each step undone to {float(worst):.0e})"); getcontext().prec = 28
    return float(apart), float(land)
def flips(a, b):
    n = 0
    for x, y in zip(a, b): n += bin(struct.unpack("<I", struct.pack("<f", x))[0] ^ struct.unpack("<I", struct.pack("<f", y))[0]).count("1")
    return n
def e10(out=print, seeds=24, n=600):
    out("same net, same number of steps. forgets = new facts only. keeps = old and new mixed. idle = old facts again")
    out("  stored bits flipped, weights as 32-bit numbers, 120 weights x 32 bits x 600 steps = 2,304,000 bit writes")
    res = {"forgets": [], "keeps": [], "idle": []}
    for s in range(seeds):
        rng = random.Random(100 + s); net = Net(rng); old, new = facts(rng, 8), facts(rng, 8)
        w0, _ = learn(net, net.w, [rng.choice(old) for _ in range(3000)], .1)
        for arm, pool in (("forgets", new), ("keeps", old + new), ("idle", old)):
            w = w0; tot = 0; early = 0; r2 = random.Random(s)
            for i in range(n):
                k, y = r2.choice(pool); u = [a - .1 * g for a, g in zip(w, net.grad(w, k, y))]; f = flips(w, u); tot += f; early += f if i < n // 4 else 0; w = u
            res[arm].append((tot, 8 * (1 - net.right(old, w)), early, math.dist(w, w0)))
    for arm, R in res.items():
        T = [r[0] for r in R]; m = sum(T) / len(T)
        out(f"  {arm:8s} bits flipped {m:10,.0f}  ({min(T):,} to {max(T):,})   old facts lost {sum(r[1] for r in R) / len(R):.2f} of 8   weights moved {sum(r[3] for r in R) / len(R):.2f}")
    def auc(i): return sum((a[i] > b[i]) + .5 * (a[i] == b[i]) for a in res["forgets"] for b in res["keeps"]) / seeds ** 2
    out(f"  told apart by total flips: {auc(0):.2f}   by flips in the first quarter: {auc(2):.2f}   by how far the weights moved: {auc(3):.2f}   (0.5 = coin, 0 or 1 = always)")
    pairs = sum(a[0] > b[0] for a, b in zip(res["forgets"], res["keeps"])); out(f"  same start, side by side: the forgetting run flipped more bits in {pairs} of {seeds} pairs")
    return res

# ---------------------------------------------------------------- e9
def e9(out=print, N=5000, mu=.05, t=100, rings=20):
    """balls on a ring move one place a step and change color when they pass a marker. Exactly reversible"""
    rng = random.Random(3); seen = {10: 0, 30: 0, 100: 0}; qs = (0, .01, .03, .1, .3, 1); got = {q: 0 for q in qs}
    fwd = lambda c, m: [(-c[i - 1] if m[i - 1] else c[i - 1]) for i in range(N)]
    back = lambda c, m: [(-c[(i + 1) % N] if m[i] else c[(i + 1) % N]) for i in range(N)]
    for _ in range(rings):
        mk = [rng.random() < mu for _ in range(N)]; c = [1] * N
        for k in range(1, t + 1):
            c = fwd(c, mk)
            if k in seen: seen[k] += sum(c) / N / rings
        for q in qs:
            m2 = [a and rng.random() >= q for a in mk]; b = c
            for _ in range(t): b = back(b, m2)
            got[q] += sum(b) / N / rings
    out(f"{rings} rings of {N:,}, markers on {mu:.0%} of the gaps, all one color at the start. Color balance (1 = all the same, 0 = mixed)")
    out("  forward   " + "  ".join(f"step {k}: {v:+.3f}" for k, v in seen.items()) + f"   on paper at 10, 30, 100: " + ", ".join(f"{(1 - 2 * mu) ** k:.3f}" for k in seen))
    out("  then 100 steps back, with part of the marker record missing:")
    for q, g in got.items(): out(f"    missing {q:<5.0%} balance {g:+.3f}   right color {(1 + g) / 2:.1%}   on paper {(1 - 2 * mu * q) ** t:.3f}")
    return seen, got

def selftest():
    q = lambda *a, **k: None; ok = []
    def chk(n, c): ok.append(c); print(("ok   " if c else "FAIL ") + n)
    s, areas, ends = e1(q); v = list(s.values())
    chk("free edge slope -1, fold -1/2, second hysteresis edge -1", abs(v[0] + 1) < .02 and abs(v[1] + .5) < .02 and abs(v[2] + 1) < .02)
    chk("dry friction merges two pasts exactly", ends[0] == ends[1])
    chk("loop: fold stays, free edge shrinks, free edge with no floor does not", areas["fold"][-1] > 1.4 and areas["free edge, floor 1e-6"][-1] < .01 and areas["free edge, no floor"][-1] > .45)
    r = e2(q, 200); chk("no noise: pause keeps growing, always the same side", r[0.0][0][-1][0] > 16 and r[0.0][0][-1][2] == 1)
    chk("noise: pause level with the never-had twin, side a coin toss", abs(r[1e-2][0][-1][0] - r[1e-2][1]) < .5 and .35 < r[1e-2][0][-1][2] < .65)
    d, rate = e3(q); chk("tipping equation runs back; digits per time as on paper", d[64] > d[32] > d[16] and abs(rate - 1.34) < .1)
    l, f = e4(q); chk("loop heat stays near 1.5, free edge heat goes to 0", abs(l[-1][1] - 1.53) < .02 and f[-1][1] < .01)
    b, k = e5(q); chk("reset heat above kT ln 2 and closing in; known bit toward 0", all(x[1] > LN2 for x in b) and b[-1][1] - LN2 < .05 and k[-1][1] < .03)
    g = e6(q); chk("left alone: record gone, no heat, entropy up ln 2", all(x[2] < 1e-3 and abs(x[3]) < .01 and abs(x[4] - LN2) < .01 for x in g))
    z, bk = e7(q); chk("lake 0.45 stuck at load 0, freed by the other knob", z[2][3] > 1 and bk < .01)
    a, _ = e8(q, 3, ARMS[1:2]); chk("small steps: net runs back to the old skill", all(x[3] is not None and x[3] < 1e-3 and x[2] == 1 for x in a[ARMS[1][0]]))
    _, h = e9(q, 2000, rings=3); chk("ring comes back with the full record, not without", h[0] == 1 and abs(h[1]) < .15)
    t = e10(q, 4); m = {n: sum(x[0] for x in R) / 4 for n, R in t.items()}; chk("idle run flips most of the bits a forgetting run does", m["idle"] > .6 * m["forgets"])
    print(f"{sum(ok)} of {len(ok)}"); return all(ok)

ALL = dict(e1=e1, e2=e2, e3=e3, e4=e4, e5=e5, e6=e6, e7=e7, e8=e8, e9=e9, e10=e10)
SMALL = dict(e2=dict(runs=100), e8=dict(seeds=2), e9=dict(N=2000, rings=5), e10=dict(seeds=4))
def plain(v):
    """tuples, fractions and number keys as JSON can hold them"""
    if isinstance(v, dict): return {str(k): plain(x) for k, x in v.items()}
    if isinstance(v, (list, tuple)): return [plain(x) for x in v]
    return str(v) if isinstance(v, Fr) else v
def main(argv):
    small = "--small" in argv; names = [a for a in argv if a != "--small"]
    if "--selftest" in names: return 0 if selftest() else 1
    bad = [a for a in names if a != "deep" and a not in ALL]
    if bad: print("no such part:", *bad); return 2
    got = {}
    for k in (names or ALL):
        print(f"== {k}")
        if k == "deep": deep()                                     # about 10 seconds; not part of "all"
        else: got[k] = plain(ALL[k](**(SMALL.get(k, {}) if small else {})))
        print()
    if not names:
        print(emlib.write_run("irreversible" + ("_small" if small else ""), 0, {"small": small, "sizes": SMALL if small else "defaults"},
                              got, None, None, None, None, strict_json=True))
    return 0
if __name__ == "__main__": sys.exit(main(sys.argv[1:]))

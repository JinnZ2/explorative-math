# abc_shadow (bd): ABC quality of every shadow of one polynomial identity

CC0. Co-authored (Claude, claude-opus-5-5, configured, 2026-12-17).
Owner request 2026-12-17 ("Yes", three times: the run, the lift to 2-D with
paths, the pictures). Source of the identity: a picture the owner sent.

Tags: OBSERVED = computed here, on the run file named. DERIVED = follows from
computed values, reasoning shown. PROPOSED = not run. VOID = gap, left open.

```text
identity   (t - 1)^2 + 4t = (t + 1)^2          t = 2:  1 + 8 = 9
lift       (u - v)^2 + 4uv = (u + v)^2         u > v >= 1;  the identity is v = 1
quality    q = log c / log rad(abc), on the triple reduced by its gcd
script     experiments/abc_shadow.py  [--small]      full run ~1 s
runs       runs/abc_shadow_line_seed0.json.gz      P, L, powers of 8
           runs/abc_shadow_surface_seed0.json.gz   S
           runs/abc_shadow_outside_seed0.json      E (enumeration, 9^n family)
           runs/abc_shadow_tree_seed0.json.gz      I (node table, legend)
           docs/abc_shadow_images/                 PNGs + legend.json
           (--small: same names with _small)
bounds     line t = 2..10000 (9,999 shadows, every one logged)
           surface: every coprime u > v with reduced y <= 100 (3,043 points)
           enumeration: every coprime a < b, c < 10,000
           9^n family n = 1..20; powers of 8: t = 8^i, i = 1..40 (bound only)
           tree pictures: depths 0..10 below 2/1 (2,047 nodes); grid u, v <= 256
exactness  every "q > p/r" flag is an integer comparison c^r > rad^p;
           q itself is a float (IEEE double), logged as computed
```

## P. Polynomial level (OBSERVED, exact over Q)

```text
a + b = c                              true
gcd(a,b) = gcd(b,c) = gcd(a,c) = 1     true
rad(abc) = 4t^3 - 4t = 4(t-1) t (t+1)  deg 3 (3 distinct roots: 1, 0, -1)
max deg(a, b, c) = 2 = deg rad - 1     Mason-Stothers equality, slack 0 (R10)
lift: (u-v)^2 + 4uv - (u+v)^2 = 0      coefficientwise
```

DERIVED: equality at the polynomial level is degree 2 against degree 3. A
typical integer shadow keeps that ratio: rad ~ t^3, c ~ t^2, so q -> 2/3 in
natural density (all t outside a set of density zero). Not as an ordinary
limit over every t: the t = 8^i family stays above 1 (corrected 2026-12-17
after GPT's review, WO-ABCREVIEW1 step 3f; its density proof is in its return,
JinnZ2 PR 913).
OBSERVED: mean q over t = 9901..10000 is 0.711. The shape sits on the
polynomial bound; its shadows sit near 2/3, not near 1.

## L. The line, t = 2..10000

```text
reduction (DERIVED)   even t: gcd 1, triple (t-1)^2 + 4t = (t+1)^2
                      odd t:  gcd 4, triple ((t-1)/2)^2 + t = ((t+1)/2)^2
                      (t-1, t+1 both even; one is 2 mod 4; no odd prime is shared)
criterion (DERIVED)   reduced x^2 + z = y^2 has x, z, y pairwise coprime, so
                      rad = x z y / K,  K = k(x) k(z) k(y),  k(n) = n / rad(n)
                      q > 1  <=>  K * y > x * z
                      checked on all 9,999 t: 0 disagreements (OBSERVED)

count above (OBSERVED)   q > 1: 78    > 1.05: 45   > 1.1: 26
                         > 1.2: 7     > 1.3: 1     > 1.4: 0
by parity                even 42 of 5,000; odd 36 of 4,999
square content           largest k sits in z (the 4t or t term) for 41 hits,
                         in y for 20, in x for 17
```

Top shadows (OBSERVED):

```text
t      q        triple
4375   1.3201   2187^2 + 4375 = 2188^2       3^14 + 5^4*7 = (2^2*547)^2
9801   1.2425   4900^2 + 9801 = 4901^2       9801 = 99^2
1025   1.2407   512^2 + 1025 = 513^2         2^18 + 5^2*41 = (3^3*19)^2
6859   1.2394   3429^2 + 6859 = 3430^2       6859 = 19^3
2      1.2263   1^2 + 8 = 3^2
4374   1.2212   4373^2 + 17496 = 4375^2      17496 = 2^3*3^7
49     1.2040   24^2 + 49 = 25^2
```

What sets the hits apart (OBSERVED, DERIVED):

```text
1  a hit needs square content about the size of t across x, z, y (K > xz/y);
   squarefree neighbourhoods give q near 2/3
2  hits come in clusters: 40 of 78 have t-1 or t+1 also a hit.
   Clusters sit at perfect powers P: 48-49 (7^2), 242-244 (3^5),
   1024-1025, 2400-2402 (7^4), 4374-4375 (2*3^7, 5^4*7), 6859-6860 (19^3),
   9800-9801 (99^2) ... One square-heavy P enters the triples of t = P-1,
   P, P+1 (as y, z, x) and of the odd t = 2P - 1, 2P + 1 (halved form):
   8749 is a hit through 4375
3  powers of 2: q > 1 for t = 2^j (j >= 2) exactly when t-1 or t+1 is not
   squarefree (DERIVED: K y > x z  <=>  k(t-1) k(t+1) > 2(t-1)/(t+1),
   and an odd k is 1 or >= 3). OBSERVED: 6 of 13 powers of 2 up to 10^4
   are above 1: 2, 8, 64, 512, 1024, 4096
4  every t = 8^i is above 1 (DERIVED, below); OBSERVED 8, 64, 512, 4096
```

The earlier timeline reading "t = 2^k: at the edge but not over" holds for
t = 4, 16, 32, 128, 256, 2048, 8192 and fails for the other six.

### An infinite family on the line (DERIVED; OBSERVED to i = 40 by bound)

```text
t = 8^i, i >= 1
  k(4t) = 2t                       (4t a power of 2, rad 2)
  8 = -1 mod 9, so t = +-1 mod 9   -> 9 divides t-1 or t+1, that k >= 3
  K y >= 6t (t+1) > 4t (t-1) = x z -> q > 1, every i
  equivalently rad <= 2(t^2 - 1)/3 < (t+1)^2
  q lower bound from that: 1.1757 (i=1) ... 1.00244 (i=40), falling toward 1;
  whether q itself falls toward 1 is not shown (the bound is one-sided)
```

Mirror of the sourced family (R8): there c = 9^n and 8 divides 9^n - 1; here
t = 8^i and 9 divides 8^i -+ 1. VOID: whether this family on this identity is
already written down; no literature search was run for it.

## S. The surface (lift to 2-D)

```text
what it is (DERIVED)   every coprime triple x^2 + z = y^2 (a and c squares),
                       one-to-one with coprime u > v:
                       u, v opposite parity -> x = u - v,     y = u + v
                       u, v both odd        -> x = (u-v)/2,   y = (u+v)/2
points                 3,043 (reduced y <= 100), every one logged
count above (OBSERVED) q > 1: 47   > 1.05: 26   > 1.1: 20   > 1.2: 8
                       > 1.3: 2    > 1.4: 1
top                    1 + 2400 = 49^2 (u/v = 25/24) q 1.4557
                       17^2 + 6272 = 81^2 (49/32)    q 1.3376
                       1 + 80 = 9^2 (5/4)            q 1.2920
checks                 criterion K y > x z: 0 failures; every Stern-Brocot
                       word walks back to its u/v; every Berggren word rebuilds
                       its triple; 0 steps with more than one valid parent
```

Straight lines through the surface (OBSERVED, `rows_and_hits_by_line`):

```text
line                          rows    q > 1   share
v = 1  (the t line)            148      10    6.8 %
x = 1  (1 + (y^2-1) = y^2)      99      19   19.2 %
everything else              2,798      19    0.7 %
(2, 1) and (3, 1) lie on both lines and are counted in both rows
```

### Paths back from a root

```text
tree           used for                     source   word
Stern-Brocot   every point, on u/v          R11      L/R from 1/1
Berggren/Hall  points with z a square       R12      U/A/D from (3,4,5) on
               (u, v both squares: 32 pts)           (x, sqrt z, y)
```

DERIVED: on the t line the Stern-Brocot word of t/1 is R^(t-1), the longest
word for its size (unary); on the x = 1 line it is R L^(v-1) or R L^k R.
Both lines are runs of one or two letters, the tree's straight edges.
DERIVED: a Pythagorean point x^2 + w^2 = y^2 appears twice on the surface (x
and w swapped); both carry one Berggren word (7^2 + 576 = 25^2 and
24^2 + 49 = 25^2 are both UU).

Path against quality (OBSERVED, Spearman rank correlation, all 3,043 points;
no sampling):

```text
q vs Stern-Brocot word length          -0.019
q vs number of runs (CF length)        -0.232
q vs word length / log c               +0.018
q vs Berggren word length (32 points)  -0.052
mean word length       all 18.96   q > 1: 26.62
mean runs              all  3.82   q > 1:  2.60
mean length / log c    all  2.29   q > 1:  3.38
```

PROPOSED reading from the timeline, "q = how much the snapshot hides about
its path": not supported in the plain form (length does not rank with q).
Run count ranks weakly against q; hits sit on few-run words. Beyond that:
not interpretable atm. Open as Q27.

## E. Outside checks

```text
enumeration, every coprime a < b, c < 10,000 (OBSERVED), against R9:
c <        q>1   >1.05  >1.1  >1.2  >1.3  >1.4
10^2         6      4     4     2     0     0     matches R9
10^3        31     17    14     8     3     1     matches R9
10^4       120     74    50    22     8     3     matches R9

of the 120 with q > 1: 44 on the surface, 10 on the t line
(corrected 2026-12-17: the first run recorded 7. When both addends are
squares it tried only the smaller one as x; 49 + 576 = 625, 81 + 1600 = 1681
and 256 + 3969 = 4225 are on the line through the larger square. Found by
GPT, WO-ABCREVIEW1, JinnZ2 PR 913; the classifier now tries both)
base rate: 2,987 surface triples among 15,196,742 coprime triples
           (0.0197 %), against 36.7 % of the q > 1 ones

family (1, 9^n - 1, 9^n), n = 1..20 (R8): c > rad for all 20 (OBSERVED);
q from 1.0069 (n=19) to 1.3235 (n=5); all lie on the x = 1 line;
only n = 1 (1 + 8 = 9) lies on the t line
```

## I. Pictures for the bridge

```text
docs/abc_shadow_images/tree_depth00.png .. tree_depth10.png
    Stern-Brocot nodes u/v > 1 from 2/1, one 8-pixel band per depth;
    image k is 2^k pixels wide; a node at depth d fills the columns that
    share its path prefix. Image k = image k+1 minus its deepest band, column
    pairs merged (OBSERVED by construction).
docs/abc_shadow_images/grid_uv_256.png      (u, v) grid, u, v <= 256
docs/abc_shadow_images/legend.json          the full encoding
colour   q <= 1 grey (darker = lower), q > 1 red (pale near 1, pure at 1.5),
         black = no point, blue = non-coprime (u, v) on the grid
nodes above 1 by depth 0..10: 1, 0, 1, 1, 1, 1, 5, 2, 3, 4, 8
```

PROPOSED, not run: a coarse-to-fine coder (the multiscale residual VQ-VAE
read in the owner's NCM audit, Geometric-to-Binary-Computational-Bridge
experiment_bridge) would code image k+1 as image k plus the residual of one
more path letter: zoom level = path-prefix depth. The images are ready for
that repo to pick up; nothing was written there.

## Gaps (VOID)

```text
- literature check of the t = 8^i family on this identity: not run
- line beyond t = 10^4 and surface beyond y = 100: not run
- enumeration beyond c = 10^4 (R9 carries 10^5 .. 10^6 counts): not run
- reruns by another model family: none yet
```

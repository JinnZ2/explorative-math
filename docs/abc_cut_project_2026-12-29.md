# abc_cut_project: the abc shadow pieces beside cut-and-project

CC0. Co-authored (JinnZ2, Claude, claude-opus-5-6, configured, 2026-12-29).
**EXPERIMENTAL.** A comparison of two routes. Nothing here claims the abc
conjecture is proved or disproved.

Owner's request (voice transcript, 2026-12-29): the abc pieces "work forward"
from shapes to numbers; tilings work "backwards" from the flat pattern to the
hidden lattice; keep this separate "simply because it's approaching it from a
different aspect. So, not to confuse the two." Kept separate from the hat and
spectre work, which another task holds.

Tags: OBSERVED = computed here. DERIVED = follows, reasoning shown. PROPOSED =
not run. CARRIED = from a named source, read for this note. VOID = gap.

```text
prereg   docs/prereg/prereg_abc_cut_project_2026-12-29.json
         committed 824d2f1 BEFORE the script existed, sha256 e710d62f...
         7D addendum: docs/prereg/prereg_abc_cut_project_7d_2026-12-29.json,
         committed fb6b2a0 BEFORE the 7D code, sha256 62603105... (section 10)
script   experiments/abc_cut_project.py [seed] [--small]   full run ~0.4 s
runs     runs/abc_cut_project_seed0.json, runs/abc_cut_project_small_seed0.json
         runs/abc_cut_project_7d_seed0.json, ..._7d_small_seed0.json (7D)
         full run with 7D ~6 s; the 4D run files are byte-identical to 3e796eb
tests    tests/test_abc_cut_project.py (9); full suite 725 pass
result   P1-P5 all as expected; one EXPLORE finding (part D) not pre-registered
```

## 1. What was found (inventory)

```text
repo / path                                             commit     on main?
explorative-math
  experiments/abc_shadow.py, docs/abc_shadow_2026-12-17.md  953a471   yes (#29)
  experiments/number_shape.py, docs/number_shape_2026-12-21.md b931573 yes (#30)
  experiments/q27_path_rank.py + docs/q27_q28_sweeps_...    16c8846   no, PR 43 open
  REFERENCES/related_studies.md R8, R9, R10 (abc, Mason-Stothers) c0adbc3 yes
  explorative_math/projections.py                       fdb1ddb    yes; NOT abc:
                       its own docstring says it is not a Penrose generator
JinnZ2
  branch gpt/exploration/scope-relations                14ca057e   no (PR 915)
    .../abc_3d_scope.md                                 ac4e6bc3
    .../hex_additive_lattice.md, hex_map_pilot/         6679f85e
    .../prime7_pilot/, prime7_symmetry/                 de0afeb8, b66e3301
  dispatch/returns/WO-HEXPRIME35/GPT.md (primes 3, 5)   05e58898   yes (PR 1034)
  tools/drive/2026-12-22/..._abc-shadow-test_v1.py      85c719e9   yes
Geometric-to-Binary-Computational-Bridge
  no abc file on main or any branch (searched abc, radical, shadow, whole number);
  bd says its pictures were made "for that repo to pick up; nothing was written there"
owner's piece "Viewing whole numbers as shadows of more complex computational
  Systems": not found as a file in the three repos; known from the 2026-12-16
  request that started bd
```

## 2. Each piece in standard terms

```text
bd  abc_shadow
  higher object   the identity (t-1)^2 + 4t = (t+1)^2 in Z[t]; lift
                  (u-v)^2 + 4uv = (u+v)^2 in Z[u, v] (homogeneous, degree 2)
  map down        specialization: evaluate at integers (a ring homomorphism),
                  then divide by the gcd. Degree 2 in the parameters: NOT linear
  lands           (a, b, c); rad(abc) and q = log c / log rad(abc) read after
  keeps           the parameter: coprime u > v <-> reduced triple is one-to-one
                  (bd, OBSERVED), so the way back is exact
  loses           rad does not commute with evaluation: rad(f)(t) != rad(f(t))
  claims/tests    Mason-Stothers equality at the polynomial level (exact);
                  q -> 2/3 in density (DERIVED); 8^i family above 1 (DERIVED);
                  counts checked against the published table to c = 10^4

be  number_shape
  higher object   an element of Cl(3,0)
  map down        an encoding whose product carries integer multiplication;
                  read back by a norm (a quadratic form), then a square root
  lands           n, exactly, in the 4-component chart only
  claims/tests    walk-back exact for n <= 20000; shape beats digits on bd's
                  radical by the parametrization, not by the algebra (part D)

Q27 sweep (PR 43, open)
  path reading (Stern-Brocot word = continued fraction) against q: no new
  reading ranks; run count -0.232, already known

GPT, abc_3d_scope + hex_additive_lattice (JinnZ2 branch, PR 915)
  higher object   the plane a + b - c = 0 in Z^3 = the A2 (hexagonal) lattice;
                  beside it the prime-exponent vector v(n) in the direct sum of
                  countably many Z (finitely supported)
  map down        log: v -> sum of v_p log p, a group homomorphism to R;
                  rad: v -> support of v (drops multiplicity; NOT a homomorphism)
  lands           q = 1 / (3 + log(r(1-r))/log c - log K / log c), r = a/c,
                  K = abc / rad(abc); q > 1 <=> K > ab (exact)
  note            the A2 plane is a SLICE of Z^3 (intersection with a plane),
                  not a projection
  prime 3/5/7     norms on the hex lattice (ramified 3, inert 5, split 7 in its
                  table); GPT's own A5 marks the link to abc quality VOID

abc-shadow-test (JinnZ2 tools/drive, 2026-12-22)
  exponent vector truncated to the first 12 primes ("resolution knob"):
  a finite-rank truncation of the same lattice
```

## 3. Cut-and-project in the same terms

```text
higher object   a lattice L in R^d x H (physical x internal space)
map down        two LINEAR projections: pi to R^d, injective on L;
                pi* to H, image dense
selection       a window W in H, compact with nonempty interior: keep x in L
                with pi*(x) in W (a strip R^d x W in the total space)
lands           the model set { pi(x) : x in L, pi*(x) in W }: uniformly
                discrete and relatively dense (Delone); regular windows give
                pure point diffraction
way back        the Z-span of the points has finite rank = rank of L; the
                star map pi(x) -> pi*(x) is recovered on it; W = closure of the
                lifted points. This is the backward route.
cases (CARRIED)
  Penrose       vertices from Z^5 (de Bruijn 1981, pentagrids); lattice
                A4 = S n Z^5, S the hyperplane orthogonal to e1+...+e5
                (Mazac 2022); window = pentagons (Baake-Grimm 2013, not opened)
  hat (CAP)     cut-and-project with 2-dim Euclidean internal space (Baake,
                Gahler, Sadun 2023/24); rank-4 return module; hexagonal window
                with fractal boundary parts; CAP pure-point diffractive
                (Baake, Gahler, Mazac, Mitchell). Another task holds this case.
```

## 4. Side by side

```text
                    cut-and-project      bd (polynomial)       GPT (log lattice)
higher object       lattice, rank n      Z[t] / Z[u,v]         sum of Z over primes
rank                finite               (not a lattice)       infinite; finite per
                                                               prime bound
map kind            linear projection    evaluation, degree 2  linear (log)
injective           yes on L             yes on coprime u>v    yes (unique factor.)
image dense         yes (internal)       n/a                   yes (log2/log3 irrat.)
selection           strip over compact   all integer (u, v)    exponents >= 0 (cone)
                    window W
output spacing      Delone               gaps grow with t      gaps shrink to 0
point count to X    ~ density * X        c <= C: ~ C^(1/2)     ~ X^k (k primes)
kept                the lift (star map)  the parameter         the exponent vector
lost                the internal coord.  rad does not commute  multiplicity (rad)
way back            Z-span -> lattice    invert the param.     factor (trivial)
```

## 5. The links, marked

```text
L1  each route keeps an exact way back                   HOLDS (DERIVED)
      model set: pi injective on L; bd: one-to-one on coprime u > v;
      log: unique factorization
L2  same KIND of map down                                BREAKS (DERIVED)
      bd is polynomial evaluation (degree 2), cut-and-project is linear
L3  log of whole numbers = linear injective map of a
    lattice with dense image (the scheme's first two parts) HOLDS (P2, OBSERVED)
L4  whole numbers selected by a compact window           BREAKS (P3, OBSERVED)
      the selection is a cone; N(X) ~ X^4 for 7-smooth, slope 3.66
L5  the backward route has a finite lattice to recover   BREAKS globally (P5)
      the q > 1 shadows need 25 primes to t = 10^3, 69 to 10^4, 102 to 3*10^4;
      HOLDS only after a prime bound is fixed, where it is factoring (trivial)
L6  one hidden shape per shadow (uniqueness)             BREAKS (DERIVED)
      a triple sits on many identities; bd OBSERVED points on two lines of
      its surface at once; Penrose-type uniqueness comes from the Fourier
      module, which has no counterpart here
L7  pure point diffraction of any abc set                NOT TESTED
L8  forward and backward routes meet at small log gaps   HOLDS on this run
      (part D, EXPLORE, below); general statement CARRIED, not proved here
```

## 6. Run results (OBSERVED, runs/abc_cut_project_seed0.json)

```text
P1 control: Fibonacci model set                                   HOLDS
   X = 250..2000: exactly 2 gap lengths, 1 and 1.618034 (ratio tau to 1e-9);
   N/X = 0.724 at every X (expected tau/sqrt5 = 0.7236); min gap 1 throughout
P2 7-smooth on log n: injective, no smallest gap                  HOLDS
   57,807 points to log n <= 40, all distinct as integers;
   min gap in (X-1, X]: 2.29e-4 (X=10) ... 7.05e-6 (X=40)
P3 7-smooth is not a model set                                    HOLDS
   N(X)/X: 44.1 (X=10) ... 1445 (X=40), rising at every step;
   slope over X = 20..40: 3.661 (expected 3.0..4.0; leading term X^4)
P4 bd recomputed from scratch: 78 shadows with q > 1 to t = 10^4  HOLDS
P5 support rank of the q > 1 shadows                              HOLDS
   T        shadows  q>1  primes in hits  primes <= T+1
   100          99     9        9              26
   1000        999    25       25             168
   10000      9999    78       69            1229
   30000     29999   119      102            3245
```

## 7. Where the two routes touch (part D, EXPLORE, not pre-registered)

In the log picture of the 7-smooth set, the closest pair of points in each
window is a lattice vector whose projection is nearly 0. Each such pair is an
abc triple with both outer terms 7-smooth (their radical at most 210).

```text
closest pair per window (OBSERVED)          q        log gap
X=10..12   4374 + 1 = 4375                 1.5679    2.29e-4
X=14..18   250000 + 47 = 250047            1.3514    1.88e-4
X=20..32   78121827 + 3173 = 78125000      1.3553    4.06e-5
X=34       ...750000000 + 5382094649 = ... 1.1875    2.61e-5
X=36..40   ...057135 + 15881628113 = 2^51  1.2259    7.05e-6
all 16 windows below the cut: q > 1 in all 16
5 distinct reduced triples; the same one repeats across windows because the
set is closed under multiplying by a smooth number (a lattice translation)

consecutive 7-smooth pairs (n, n+1): 23, largest (4374, 4375)
  (matches Stormer's theorem as carried by OEIS A376924; count 23 not
   checked against a published table); 7 of the 23 give q > 1
  [added 2026-12-29 with the 7D run: count 23 = OEIS A002071, 4th term;
   4374 = OEIS A002072, 4th term. Now checked.]

cut (DERIVED): rad(ac) <= 210 and rad(b) <= b, so 210 b < c gives q > 1;
   b / c = 1 - n1/n2, so any pair with log gap < -log(1 - 1/210) = 0.00477
   is a q > 1 triple
```

DERIVED reading: here the backward route's question ("how close can a
lattice vector's projection come to 0?") and the forward route's question
("how large can c be against rad(abc)?") are the same question on the same
pairs. The forward route reads 4375 as the top shadow of bd's line (t = 4375,
q = 1.3201); the backward route finds 4374, 4375 as the smallest gap in the
log projection. Same integers, two directions.

CARRIED, the general form: lower bounds for linear forms in logarithms
(how close sum v_p log p can come to 0) are what the proven unconditional
abc-type bound uses: Stewart and Yu (Duke 2001) prove z < exp(c G^(1/3) (log G)^3)
for coprime x + y = z with radical G, using Yu's p-adic and Matveev's
archimedean estimates. The new thing here is only the reading of that setting
in cut-and-project terms. Whether that reading is already written down: VOID,
no literature search was run for it.

## 8. The owner's ideas that have no standard term (gaps, not named here)

```text
"shadow"           used for two different standard operations: specialization
                   of a polynomial family (bd) and linear projection of a
                   lattice (tilings, log). No single standard word covers both.
"pathfind back"    nearest standard pieces: a section of a parametrization;
                   a coding/address (Stern-Brocot word, continued fraction).
                   Neither carries "even if you got lost" (recover position
                   from partial readings). Slot left unnamed.
"shape" = the set of relations held along the path, lifted to 3-4 D:
                   nearest standard pieces: the generic member of a family;
                   its invariants. No exact term.
"done" = a readout at the depth the question needs: no standard term.
"forward" vs "backward": standard work has both (specialization; recovery of
                   a lattice from a model set) but no name for the pair as one
                   method.
```

## 9. VOID / not run

```text
- pure point diffraction (or any Fourier reading) of bd's line or the hex map
- any prime set other than 2..7 (section 6) and 2..17 (section 10); smooth set
  beyond log n = 40
- a window for abc in internal coordinates (p-adic sizes) that is compact:
  for fixed S the S-unit equation has finitely many solutions (CARRIED,
  Mahler / Evertse, not opened here); how that reads as a window: not run
- hat and spectre: held by another task, not touched
- review by another model family: none yet
```

## 10. 7D addendum: primes 2 to 17 (added 2026-12-29)

Owner, voice transcript: "It would be interesting to see." Same tests with
the log lattice widened from 4 directions (2, 3, 5, 7) to 7 (2, 3, 5, 7, 11,
13, 17). Expectations Q1-Q6 committed first (fb6b2a0). Sections 1-9 above are
the 4D run and stay as they were.

```text
Q1 injective, no smallest gap                                     HOLDS
   2,216,903 points to log n <= 40, all distinct as integers;
   min gap 6.94e-5 (X=10) ... 7.83e-9 (X=40)   [4D: 7.05e-6 at X=40]
Q2 not a model set                                                HOLDS
   N(X)/X rises every step, 135.6 (X=10) ... 55,423 (X=40);
   slope over X=20..40: 5.748 (expected 4.5..7.0; leading term X^7) [4D 3.661]
Q3 consecutive 17-smooth pairs: 108, largest (11859210, 11859211) FAILS, half
   count 108 held (OEIS A002071, 7th term = 108). Largest is (336140, 336141),
   which is OEIS A002072's 7th term. 11859210 is its 8th term (prime 19):
   the expectation was written from memory one entry off. Kept as written.
Q4 meeting point at 7D                                            HOLDS
   12 of 16 windows have their closest pair below the cut 1.96e-6
   (= -log(1 - 1/510510)); all 12 are abc triples with q > 1.
   The 4 windows above the cut (X = 10, 12, 14, 16): 3 still give q > 1,
   X = 10 does not (14399 + 1 = 14400, q 0.905)
Q5 top q among 7D closest pairs lower than 4D's 1.5679            FAILS
   the 7D top is 1.5808, from a triple the 4D lattice cannot hold:
   5^11 * 13^2 + 283 = 2^8 * 3^8 * 17^3     (8251953125 + 283 = 8251953408)
   rad = 2*3*5*13*17*283 = 1,876,290. The added directions found a closer
   pair than the radical cost them. Whether this triple is in published
   abc lists: not checked (VOID).
Q6 backward still short                                           HOLDS
   of the 78 q > 1 shadows (t <= 10^4), whose primes fit inside the lattice:
   4 directions: 3  (t = 2, 8, 49)
   7 directions: 7  (t = 2, 8, 26, 49, 64, 99, 351)
   the 78 use 69 distinct primes; 7 directions hold 9 % of them
```

```text
closest pair per window at 7D (OBSERVED)              q        log gap
X=10        14399 + 1 = 14400                        0.9052    6.94e-5
X=12        123200 + 1 = 123201                      1.1369    8.12e-6
X=14..16    336140 + 1 = 336141                      1.1843    2.97e-6
X=18        35496384 + 41 = 35496425                 1.2164    1.16e-6
X=20..22    117406179 + 71 = 117406250               1.2019    6.05e-7
X=24..30    8251953125 + 283 = 8251953408            1.5808    3.43e-8
X=32..36    ...240384 + 754189 = ...994573           1.2314    2.96e-8
X=38..40    ...046875 + 94248997 = ...295872         1.1753    7.83e-9
```

What changes from 4D to 7D (DERIVED from the two runs):

```text
                                4D (2..7)       7D (2..17)
points to log n <= 40           57,807          2,216,903
fitted count slope              3.661 (of 4)    5.748 (of 7)
min gap at X = 40               7.05e-6         7.83e-9
cut for a forced q > 1          4.77e-3         1.96e-6
windows below the cut           16 of 16        12 of 16
top q of closest pairs          1.5679          1.5808
consecutive pairs (n, n+1)      23, top 4374    108, top 336140
q > 1 line shadows held         3 of 78         7 of 78
```

Reading (DERIVED): each added direction does two things at once. It packs the
log line tighter (gaps fall by about 900 times at X = 40) and it raises the
cost of a forced q > 1 (the cut falls by about 2,400 times, because the
radical can now reach 510510). At small X the second wins (four windows land
above the cut); at large X the first wins. The meeting point holds at 7D: the
closest pairs are still high-quality abc triples, wherever they sit below the
cut. The backward route is still short: going from 4 to 7 directions takes
the line's held shadows from 3 to 7 of 78, while the shadows keep reaching
for new primes. L4 and L5 stay BREAKS; L8 stays HOLDS.

## Sources (read for this note, 2026-12-29)

- Baake, Gahler, Sadun, "Dynamics and topology of the Hat family of tilings", arXiv:2305.05639v3 (2024)
- Baake, Gahler, Mazac, Mitchell, "Diffraction of the Hat and Spectre tilings and some of their relatives", arXiv:2502.03268v2
- Mazac, "Patch frequencies in rhombic Penrose tilings", arXiv:2212.09406
- D'Andrea, "A guide to Penrose tilings", arXiv:2310.18950 (de Bruijn 1981 pentagrids)
- Stewart, Yu, "On the abc conjecture, II", Duke Math. J. 108 (2001) 169-181
- OEIS A376924 (largest pair with both terms 7-smooth, a(1) = 4375)
- OEIS A002071 (count of consecutive p-smooth pairs: 1, 4, 10, 23, 40, 68, 108, ...) and A002072 (largest: 1, 8, 80, 4374, 9800, 123200, 336140, 11859210, ...)
- Wikipedia, "Stormer's theorem" (finitely many consecutive P-smooth pairs)
- pointer only, not opened: Baake and Grimm, Aperiodic Order vol. 1 (2013), ch. 7

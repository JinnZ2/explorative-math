# be. number_shape — can a Cl(3,0) shape carry a whole number, and does the shape beat the digits?

CC0. Co-authored (JinnZ2, Claude). Run: `python3 experiments/number_shape.py 0`
(about 4 s). Runs: `runs/number_shape_digits_seed0.json`,
`runs/number_shape_multiplicative_seed0.json`, `runs/number_shape_race_seed0.json`.
Pre-registration: `docs/prereg/prereg_number_shape_2026-12-21.json`, committed
before the experiment was written (commit c948f28).

Algebra: `exact/clifford.py`, Cl(3,0) with int / Fraction components, no floats.
Tests: `tests/test_clifford.py` (27), `tests/test_number_shape.py` (30).

## The question

Two halves, from the owner's picture of whole numbers as shadows of a shape
(`docs/abc_shadow_2026-12-17.md`, bd):

1. Does a number walk back out of a shape exactly?
2. On a named task, does carrying the shape beat carrying the digits?

## Answers

```text
WALK-BACK (part B, OBSERVED, n = 1..20000)
  chart                       dim  decode                      exact   failed
  centre  span{1, e123}        2   <M M~>_0, sum of 2 squares   4318    15682
  split   span{1, e1}          2   <M M*>_0, difference of 2    10000   10000
  four    span{1,e1,e123,e23}  4   isqrt of the 4-image product 20000       0

  the geometric product carried integer multiplication exactly in every pair
  tested in all three charts (484 / 900 / 3600 pairs, all ok)

RACE (part C, OBSERVED, rad(abc) of the shadow at t, 259 sampled t up to 10^4)
  work  digit form / shape form, median in the top decade of t   10.1x
  size  bits stored, digits / shape, median                       4.25x
  reach fraction of c < 10^4 this one family addresses            0.98%
```

So: yes, a Cl(3,0) shape carries any whole number and gives it back exactly,
but only in a 4-component chart, and 4 is also the most the algebra offers.
And yes, the shape beats the digits on this task, by about 10x work and 4x
size — paid for with reach: the same shape addresses one percent of the
integers below 10^4.

## What forced the four components (DERIVED, from part B's computed tables)

The positive integers commute, so an encoding whose product carries
multiplication has commuting image. Enumerating every subset of the eight
blades that contains 1, commutes pairwise, and is closed under the product:
the centre is 2-dimensional (`1`, `e123`), and the largest is 4-dimensional —
`{1, e1, e23, e123}` and its two siblings, one per generator direction. Four
of the eight components cannot take part at all.

Inside the 2-dimensional charts the decode is a quadratic form and each form
has a hole:

```text
centre   e123^2 = -1   decode a^2 + b^2    no element for a prime 3 mod 4
split    e1^2   = +1   decode a^2 - b^2    no element for 2
```

Those holes do not cover for each other. 12246 of 20000 integers sit in one
chart or the other; the first in neither is 6 = 2 · 3, and the uncovered ones
are exactly those with both a factor 2 and a factor 3 mod 4.

The 4-dimensional chart closes it, because it has both directions at once: 2
goes in the `e123` direction as `1 + e123` (norm 2), every odd prime p in the
`e1` direction as `(p+1)/2 + (p-1)/2 e1` (a² − b² = p). The product of the
shape over its four images is a scalar and equals n², so the walk back is one
exact integer square root. Every n in 1..20000 came back exactly.

## The race, and what the win is made of

The task is `rad(abc)` for the shadow of `(t-1)^2 + 4t = (t+1)^2` at t, the
same triple bd reads. One counted trial-division routine, the same counter on
both sides; only the integers handed to it differ.

- digit form: the three integers of the reduced triple, sizes about t², t, t².
- shape form: the parameters, sizes about t, and the radical read off t−1, t,
  t+1.

```text
measure                                     value (full run)
median ops ratio, all sampled t              3.33x
median ops ratio, top decade of t           10.1x
log-log slope of the ratio against t         0.31
spearman(ratio, t)                           0.50
spearman(ratio, largest prime factor)        0.64
median ratio when t-1 or t+1 is prime        5.06   (95 points)
median ratio otherwise                       2.69   (163 points)
```

The slope against t is 0.31, not the 0.5 a `sqrt(t)` story would give, and the
ratio correlates better with the largest prime factor of t−1, t, t+1 than with
t itself. Trial division stops at the largest prime factor, not at the size of
the number, so the shape's win is about the square root of that factor: wide
where a neighbour of t is prime, narrow where the neighbours are smooth. That
is a correction to the prediction, kept below as P4's reading rather than
edited out.

The win itself belongs to the parametrization, not to the algebra. Part D
measured that directly: carrying (u, v) inside a multivector instead of as a
plain pair changed neither measure, and used 2 of the 8 components. The
algebra's contribution to this question is the constraint above, not the race.

## Predictions, as written, with what happened

```text
P1 MISS  product of two E1 shapes decodes to the product in 0 pairs
         observed 3 of 400, all three with one factor below the base.
         The decode is linear, so scalar times multivector always decodes:
         that is scalar multiplication, not the geometric product doing
         arithmetic. Round-trip inside the capacity: 20001 of 20001 exact.
P2 HIT   centre dimension 2, largest commuting closed subalgebra 4.
P3 MISS  E2a round-trips for exactly the n that are sums of two squares.
         observed 4318 exact against 5258 such n. The per-prime product is
         stricter than representability: 9 = 9 + 0 is a sum of two squares,
         but 3 has no element, so 9 is not built. First twenty of the gap:
         9, 18, 36, 45, 49, 72, 81, 90, 98, 117, 121, 144, 153, 162, 180,
         196, 225, 234, 242, 245. Multiplicativity held on all 484 pairs.
P4 HIT   ops ratio above 10 in the top decade (10.1) and slope in 0.3..0.7
         (0.31) — but the mechanism in the prediction was wrong; see above.
P5 HIT   bits ratio 4.25, inside the predicted 3..5.
P6 HIT   coverage 0.98% of c < 10^4, below the predicted 2%.
P7 HIT   the multivector container changed neither measure.
```

Not predicted, found on the way (EXPLORE): the 4-dimensional chart and its
integer-square-root decode. P2 said no encoding uses more than 4 of the 8
components; what P2 did not say is that 4 is enough for all of them.

## Next starting points

- Q28 (open_questions.md): is there a chart in a larger algebra where the walk
  back is one quadratic form rather than a square root, and does any chart
  carry addition and multiplication at once?
- The race was run on one family. The same measures on the surface
  `(u - v)^2 + 4uv = (u + v)^2` would say whether reach can be bought back by
  carrying a second parameter, and at what cost in work.
- The ops measure is trial division. A different factoring routine would move
  the absolute counts; whether it moves the ratio is not run.

## Not claimed

- Nothing about Cl(3,0) being the right algebra for this; it is the one asked
  for.
- No speed claim about factoring. One routine, used identically on both sides.
- Nothing outside the stated bounds: n ≤ 20000, t ≤ 10^4, c < 10^4.

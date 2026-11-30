# Where a compression stops

CC0. Co-authored (JinnZ2, Perplexity). Started 2026-11-30.

## The question (from the human, restated, not quoted)

Everything computed up to a compression is known: the compression (a short
rule, an equation set, a diagram) summarises it. Keep computing from it. The
place where results stop being short under it is where it leaves off. What
makes those results short again is the next compression. This happens in
n-dimensional space.

The method has no English name here (see CLAUDE.md, "words"). Pointers to
related names, not a name for it: two-part minimum description length,
matching pursuit / boosting (fit, take the residual, refit), cokernels,
Alexander duality (the topology of a complement is fixed by the shape).

## Procedure

```text
1  declare the compression C_k as a code, and its code length
2  generate everything C_k reaches; keep every output
3  write EXPECTATIONS before the run (text, expected value, source of the
   value: computed, carried with a page, carried from memory, proposed)
4  run; read each as holds / fails / not interpretable atm
5  every 'fails' is copied into outputs.next_starting_points, and becomes an
   open question in open_questions.md. A mismatch is not fixed in place:
   the run that showed it is kept, and the follow-up is a new run
6  a candidate C_{k+1} is kept only if it shortens the residual AND its cost
   on what C_k already reached is logged
7  an expectation added after a run was read is tagged post-hoc, with the
   date, and kept beside the pre-registered ones
```

A mismatch can sit in three places, and the run says which when it can:
in the mathematics, in the carried count, or in the instrument. All three
are starting points.

## First run: av, `experiments/wythoff_residual.py` (rank 4)

C1 = ringed Coxeter diagrams of A4, B4, D4, F4, H4 under Wythoff's
construction. C2 = C1, plus "the 600-cell with k disjoint members of a
family deleted" (families: the 25 inscribed 24-cells, the 36 completely
orthogonal decagon pairs).

OBSERVED (`runs/wythoff_residual_seed0.json`, key_digits 9, and
`runs/wythoff_residual_key{5,6,7,8}_seed0.json`):

```text
E1  fails  45 distinct C1 point sets, 46 expected (A4 9, B4 15, F4 6 new, H4 15,
           D4 0 new)
E2  holds  the 600-cell from coordinates matches an H4 Wythoff orbit
E3  holds  grand antiprism and snub 24-cell match no C1 point set
E4  holds  25 inscribed 24-cells (5 conjugate binary tetrahedral subgroups)
E5  holds  72 great decagons, 36 completely orthogonal pairs
E6  holds  grand antiprism: 100 vertices, one profile at every vertex
E7  holds  snub 24-cell: 96 vertices, one profile at every vertex
E8  holds  every choice inside a family gives the same point set
           (25 snub, 36 grand antiprism, 100 bi-24-diminished choices)
E9  fails  the bi-24-diminished 600-cell (72 vertices) reads one profile at
           every vertex: this run's probes cannot tell it from a uniform one
E10 holds  C2 ~12.9 / 13.4 bits for snub / grand antiprism, against 6144 /
           6400 literal bits at b = 16; every C1 object costs 1 bit more
E11 fails  (post-hoc) at key_digits 9, four H4 orbits read 7212, 7218, 7212,
           14532 points; at key_digits 5-8 every orbit divides |W| and reads
           one profile
```

DERIVED, with reasoning: E1. The carried page (Wikipedia, "Uniform
4-polytope", fetched 2026-11-30) counts 9 + 15 + 9 + 1 + 15 - 3 = 46, where
the 1 is the snub 24-cell, "1 special snub form in the [3,4,3] group". The
same page labels a construction of the snub 24-cell "Nonwythoffian
construction" in the H4 table. So the count of 46 holds the snub 24-cell
inside the compression (as an alternation of a ringed diagram); this run's
C1 has no alternation and holds it outside. 45 + 1 = 46. The mismatch is in
the definition of C1, not in the arithmetic. Where a compression stops moves
with what the compression is allowed to contain.

Note, 2026-11-30: E3's source line, written before the run, cites the page
for "nonwythoffian construction" for both objects. The page, read after the
run, counts the snub 24-cell among the 46 Wythoffian forms. E3's text is
kept as written; it holds for this run's C1 and does not hold for the page's.

E9. C2 reaches the bi-24-diminished 600-cell, which the carried table calls
nonuniform (cells: tridiminished icosahedra). The probes used here read
distances only. C2 overgenerates and the instrument does not see it.

The follow-ups are Q15-Q18 in open_questions.md.

## Follow-ups run, 2026-11-30 (aw, ax, ay, az)

Each follow-up starts from one mismatch above. Its expectations were
written before its run; post-hoc ones are labelled. Runs:
`runs/cell_reading_seed0.json` (and `_small`, and `_nearest`, the first
edge method, kept), `runs/alternation_seed0.json`,
`runs/rounding_bound_seed0.json`, `runs/wythoff_rank5_seed0.json`.

OBSERVED:

```text
aw  F1-F6 hold. The reader reproduces the carried counts: grand antiprism
    320 cells (300 tetrahedra, 20 pentagonal antiprisms), 720 faces, 500
    edges; snub 24-cell 144 cells (120 + 24 icosahedra), 480, 432; bi-24-
    diminished 48 cells of 9 vertices, 192, 216, not uniform.
    Bi-24-diminished: closed, equal edges, one profile, cells not uniform.
    600-cell minus 4 disjoint 24-cells (24 points) reads as the 24-cell.
    600-cell minus 3 (48 points): 72 cells [3,3,3,3,4,4], two edge lengths.
    Minus 2 decagon pairs (80): 120 tetrahedra + 40 non-uniform 8-vertex cells.
    Minus 3 decagon pairs (60): closes only at shells = 3; 60 + 60 cells, three
    edge lengths. Controls above VMAX = 720 vertices are void (13 of 45).
ax  H1 fails (conditions counted at equal ring values). H1b, post-hoc, generic
    count: fails on B4[1,2,3] (free 2, conditions 3) and D4[0,1,2,3] (free 3,
    conditions 5); both reach equal edges and give the snub 24-cell. F4[0,1],
    F4[2,3] give it with free = conditions = 1. The four omnisnubs (A4, B4,
    F4, H4) stop at residual 0.08-0.10. H2 holds; H3 holds: 45 + snub = 46.
az  K1 holds: A5 19, B5 31, D5 8 new. K2 holds: 44 new prisms. K4 holds:
    104 distinct with the two C2 prisms. K3 fails: no rank-5 alternation is
    new; the snub 24-cell prism is reached only as prism(alternate(F4...)),
    and alternating the prism diagram (A1 ringed) stops at residual ~0.04.
ay  G1-G3 hold (DMAX 17, so G2 is tested). Correct-count window per orbit:
    from 1 digit up to 12-14 for small orbits, 9-10 for most H4 orbits, 8 for
    H4[0,1,2], [0,1,3], [1,2,3] and omnitruncated: the four E11 over-counted
    at 9. H4 omnitruncated: 14400 at 1-8, 14532 at 9, 489722 at 12, runaway
    past 12. Drift s: 9e-16 (A4[3]) to 6e-13 (H4[0,1,2]). 104 round( sites
    listed, not analysed.

Note, 2026-11-30: `runs/rounding_bound_seed0.json` has ai_interest null. The
reading was written after that run (it took ~45 min) and set in the code for
later runs; the small run (digits 0..14, so G2 is not tested there) carries
it. At digits 0..17 the small run took over 10 minutes, so small mode keeps
14. It reads: the window's upper edge
scales with N s, G1's 0.01 threshold is about 3 digits conservative, and one
fixed key bound is safe only up to an orbit size.

## Running past 14 digits in pieces

Added 2026-11-30 at the user's request: runs longer than one sitting, from a
phone. `toolkit/pieces.py` splits the sweep into pieces (one orbit's drift,
or one orbit at one digit bound), saves each when it finishes, and resumes
from the first missing one on the next call. Pieces from an earlier run file
are imported and labelled. The record is written only when every piece is
present.

```text
python3 experiments/rounding_bound.py --import runs/rounding_bound_small_seed0.json
python3 experiments/rounding_bound.py --pieces --budget 120     # repeat
python3 experiments/rounding_bound.py --status
python3 experiments/rounding_bound.py --assemble                # -> runs/rounding_bound_pieces_d17_seed0.json
python3 experiments/rounding_bound.py --pieces --dmax 20        # go further; done pieces kept
```

OBSERVED, checks run before committing: the full run imported as pieces and
assembled gives the same rows, windows and verdicts. Eight pieces computed
fresh (among them H4 omnitruncated at 9, 12, 13 digits) equal the full run's
values. The small plan run in six 30 s calls equals the one-sitting small
run. A call killed after 12 s left 920 of 960 pieces and no half piece.
A piece that hits the runaway cap (576000 points) costs 6-9 s here whatever
the orbit's size; those pieces are most of the full run's time. Not run: a
phone; beyond 17 digits (a double holds about 15-17 significant digits, so
the count there reads rounding of the float, not of the geometry).

Note, 2026-11-30: every piece of the full plan (digits 0..17, all five
groups, 1425 pieces) is committed in `runs/pieces/rounding_bound/`, one code
version (54f4d83c880d503a), none imported. 960 came from the six-call small
plan above, 465 from 16 calls of 120 s; total piece time 2156 s. Assembled
as `runs/rounding_bound_pieces_d17_seed0.json`; rows, windows and verdicts
equal the one-sitting full run, and `tests/test_pieces.py` checks that on
every suite run.

## Loop length against rank (ba), 2026-11-30

Pre-registered before any code: `docs/prereg/prereg_loop_length_2026-11-30.json`
(commit 326a77f, pushed before `experiments/loop_length.py` existed). Question,
from the assistant's offer, which the human accepted ("Yes please"): does the
loop end within a number of steps bounded by rank? Pointer, not a claim:
Hilbert's syzygy theorem bounds a minimal free resolution over n variables by
n.

A step is one rule kind from a declared menu; a set of kinds reaches its
closure under composition in any order. Cut A: R1 ringed irreducible diagram,
R2 product, R3 alternation, R4 600-cell vertex removal. Cut B: B1 ringed
diagram of any kind (products of Wythoff objects only), B3 alternation, B4
removal, no product of an alternated or removed object. Targets are the
convex uniform lists with polygon factors of at most 12 sides: 10, 36, 127,
418 in ranks 2-5.

Note, 2026-11-30: PR #8 was rebased onto main and merged by rebase, at the
human's request ("rebase and merge PR #8"). That rewrites commit hashes:
326a77f above, and in `experiments/loop_length.py`, is the hash as first
pushed. On main the same commit is the one titled "Pre-register the
loop-length test before any run", still before the experiment commit. The
original hashes stay visible in PR #8's history.

OBSERVED (`runs/loop_length_seed0.json.gz`, 31 s; `_small`, ranks 2-4, 16 s):

```text
residual by kinds (cut A)   R1   +R2  +R3  +R4  +R2R3 +R2R4 +R3R4 all  steps
rank 2 (10)                  0                                         1
rank 3 (36)                 20    11   18   20     0    11    18    0   3
rank 4 (127)                82    13   81   80     1    11    80    0   4
rank 5 (418)               360   112  360  360     1   110   360    0   4
cut B steps: rank 2 1, rank 3 2, rank 4 does not close (11 left), rank 5 does not close (112 left)
```

Every pre-registered residual, step count and the cut-B non-closure hold
(31 expectations, every one holds). P1 (cut A count <= rank) holds. Cancellation check: rank 3
and 5 reach exactly 36 and 418 distinct uniform-reading sets, rank 4 reaches
127 plus one set read non-uniform (bi-24-diminished, cells read). No uniform
set outside the bound was counted.

DERIVED, with reasoning:

- P1 has power only in ranks 2 and 3: a menu of four kinds cannot give a
  count above 4. Written before the run; it is why ranks 4 and 5 passing says
  nothing about rank.
- Rank 3 meets the bound exactly (3 = 3) under cut A and sits below it (2)
  under cut B. The same geometry gives 3, 2 or "does not close" depending on
  how the rules are cut. The count measures the menu as much as the space.
- Each kind enters where a family first needs it, not one per rank: rank 3
  needs R2 and R3 at once (prisms; snubs and antiprisms), rank 4 adds R4 (the
  grand antiprism only). Rank 5 adds no kind and no closing subset changes.
- The snub 24-cell is reached by two kinds, R3 and R4 (kinds {R1,R3} and
  {R1,R4}): two compressions overlap on one object. This is why rank 5's
  +R2R4 leaves 110 and not 111.
- Cut B fails to close because the objects left need a product taken after
  an alternation; alternating the whole prism diagram never reaches equal
  edges there (az K3, Q20). Order of composition is the content of R2 being a
  separate kind.

EXPLORE, not pre-registered: in rank 3 every alternation's
degrees-of-freedom count holds (free = conditions), the alternated truncated
octahedron included, and it gives the icosahedron. In ranks 4 and 5 every
case where equal edges occur with conditions > free is a demicube output
(the 16-cell, 8 points; the 5-demicube, 16 points) or the snub 24-cell. See
the note on Q19.

What this does not establish: a bound for any other menu or any unbounded
family; the syzygy analogy; uniformity beyond the necessary tests (faces not
read in R^3 or R^5). Where it is predicted to break, carried only and not
run: the non-convex rank-3 list, where the great dirhombicosidodecahedron
"cannot be made by the Wythoff construction from a spherical triangle"
(Wikipedia, fetched 2026-11-30), so cut A extended to Schwarz triangles would
need a fourth kind beyond R1-R3: count 4 > 3 (Q25).

## Scope map

Where each thing holds, where it breaks, why, and what still works past
the break. Every row rests on the runs above; "why" is DERIVED unless
marked.

| thing | holds where | breaks where | why | what works outside |
|---|---|---|---|---|
| C1 ringed diagrams | 45 of 46 uniform 4-polytopes; 58 irreducible + 44 prisms in rank 5 | snub 24-cell, grand antiprism (rank 4) | every C1 vertex set is one orbit of a reflection group; the snub's group is not generated by reflections, the grand antiprism's symmetry has no Wythoff point | alternation (ax) reaches the snub; vertex removal (C2) reaches both |
| alternation | snub 24-cell, 16-cell, 5-demicube | every omnisnub (residual 0.07-0.10); any alternated prism | more edge classes than free ring ratios: equal edges cannot be solved | the count is a test: where it fails yet equal edges occur, the output has more symmetry than the construction (Q19) |
| C2 vertex removal from the 600-cell | snub 24-cell, grand antiprism | bi-24-diminished and the other removals | removal keeps equal edges and one profile but not uniform cells | reads as a compression of the scaliform class (Q23, proposed) |
| order of composition | prism after alternation gives the snub prism | alternation after prism | the prism's extra ring adds edge classes with no new freedom | 104 is reached by an ordered composition (Q20) |
| distance probe (av) | tells orbits apart | cannot see bi-24-diminished's cells | one profile is necessary, not sufficient, for uniform | cell reader (aw) |
| cell reader (aw) | every set up to 720 points, closure certificate held | sets above 720 (13 controls); one set closed only at shells 3; R^4 only | facet search cost grows with point count; the shell count must cover the longest cell edge | widening retries; star-of-one-vertex reading (Q21); rank 5 needs 4-face reading (Q24) |
| rounding dedup | 1 digit to an orbit-size-dependent top (8 for the largest H4) | d = 0 (merges); above the top (splits, runaway) | at d = 0, +-0.5 rounds alike; above the top, float drift straddles a grid edge with probability ~ N s 10^d | choose digits per orbit size; exact arithmetic (Q17 inventory) |
| loop length (ba) | cut A, convex, ranks 2-5: count <= rank (1, 3, 4, 4) | not tested where it can fail above rank 3: the 4-kind menu caps the count; cut B does not close in ranks 4-5 | the count is fixed by the menu cut and by which families exist at each rank | the subset table locates which kind each family needs; non-convex rank 3 is the predicted break (Q25) |

What none of this establishes: that 46 or 104 is complete (only that this
run's compressions reach those counts); uniformity of any rank-5 set; that
the scaliform reading of C2 matches a published list (none fetched).

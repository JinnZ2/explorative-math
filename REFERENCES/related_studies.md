# Related studies

Pointers, not results. Nothing here was computed in this repository.
Co-authored. CC0.

Each entry says how far it was read. Three levels are used:

```text
ABSTRACT READ   the abstract page was fetched on 2026-11-15; the body was not read
NOT FETCHED     the page could not be reached from the build environment
CARRIED         a statement about the paper supplied by a co-author, not checked
                against the paper here
```

A line under "carried" is a reason to read the paper. It is not a citation
for the statement.

---

## R1. Topological charge vectors in plasmonic quasicrystals

```text
where     Science, 2025. doi 10.1126/science.adt2495
status    NOT FETCHED (doi.org, science.org and crossref were outside the
          allowed network). Title, authors and abstract are void here.
carried   topological charge vectors in plasmonic quasicrystals;
          the topology survives projection;
          some cases are distinguishable only through the source dimension.
```

Pointer to: `open_questions.md` Q13.

## R2. Spacetime Quasicrystals

```text
where     arXiv:2601.07769 (hep-th). Latham Boyle, Sotirios Mygdalas.
          Submitted 2026-01-12, v2 2026-02-12.
status    ABSTRACT READ
abstract  generalises self-similar quasicrystals (Penrose, Ammann-Beenker)
          from Euclidean space to Minkowski spacetime; constructs Lorentzian
          quasicrystals; names non-crystallographic orientational symmetry
          and discrete scale invariance.
carried   symmetric cut-and-project; a weighting-function window.
          The abstract uses neither "cut-and-project" nor "window".
          Whether the body does is unread.
```

Pointer to: `toolkit/composers.py` `cut_and_project(weight=...)`,
`experiments/weighted_window.py`. The Gaussian weight implemented here was
not taken from the paper's text; its form in the paper, if any, is void.

## R3. Holographic Foliations: Self-Similar Quasicrystals from Hyperbolic Honeycombs

```text
where     arXiv:2408.15316 (hep-th). Latham Boyle, Justin Kulp.
          Phys. Rev. D 111, 046001 (2025), doi 10.1103/PhysRevD.111.046001.
status    ABSTRACT READ (was: snippet only, UNVERIFIED). Body unread.
abstract  a regular tessellation of (d+1)-dimensional hyperbolic space gives
          a d-dimensional boundary with self-similar quasicrystalline
          properties: a local, invertible, self-similar substitution tiling.
          Covers the regular 3D hyperbolic tessellations; in {3,5,3} it
          reports a 2D boundary quasicrystal with 5-fold points that is not
          the Penrose tiling.
```

Pointer to: nothing in the toolkit yet. No hyperbolic primitive exists here.

## R4. The inscribed 4-polytope of maximal volume with ten vertices

```text
where     arXiv:2611.14674 (math.MG; cross-list math.CO). Csaba Medgyes.
          Submitted 2026-11-10.
status    ABSTRACT READ on 2026-11-15, from the abs page. The copy fetched ends
          mid-sentence; the end of the abstract and the body are unread.
abstract  a 4-polytope with ten vertices inscribed in the unit sphere S^3 has
          volume at most 25/384 (10 + 2 sqrt 5). Up to orthogonal
          transformations, equality holds only for the convex hull of two
          regular pentagons inscribed in S^3 in orthogonal 2-planes through
          the origin. This extends the known optimum for six to nine
          vertices (two regular polygons in orthogonal planes). The proof
          uses sum-of-squares certificates in exact arithmetic to exclude
          the other simplicial combinatorial types, with a result of
          Horvath and Langi that an optimal polytope is simplicial.
carried   seen on the arXiv math/new listing.
```

Pointer to: `experiments/ten_vertex_volume.py`, `runs/ten_vertex_volume_seed0.json`.
Computed there in exact a + b*phi forms: two regular pentagons in orthogonal
planes have volume exactly 25/384 (10 + 2 sqrt 5); the hull of a regular
5-cell and its negative has volume 25 sqrt 5 / 64, about 0.8735, below it.
The theorem itself is not checked here; only those two volumes are.


## R5. The Simplicial Helix and the Equation tan n theta = n tan theta

```text
where     H. S. M. Coxeter. Canadian Mathematical Bulletin 28(4):385-393, 1985.
          doi 10.4153/CMB-1985-045-5
status    ABSTRACT READ, CARRIED: read by a co-author (Claude, another
          session) on 2026-11-15 from the Cambridge Core article page; the
          PDF was not read. Not fetched in this build environment (doi.org
          and the publisher were outside the allowed network). Title,
          equation and paraphrase below are as relayed.
abstract  (paraphrase, not a quote) the (n-1)-dimensional analogue of the
          tetrahelix: a skew polygon in which every n consecutive vertices
          span a regular simplex. The generalized twist that shifts it one
          step has the characteristic equation below.
equation  (lambda - 1)^2 { (n-1) lambda^(n-2) + 2(n-2) lambda^(n-3)
                           + 3(n-3) lambda^(n-4) + ... + 2(n-2) lambda
                           + (n-1) } = 0,     lambda = exp(2 theta i)
          general term: k (n-k) lambda^(n-1-k), k = 1 .. n-1.

          Correction, 2026-11-15. The term in lambda is 2(n-2) lambda.
          The first relay, received the same day, had "(n-2)^2 lambda".
          Cause, as reported by the co-author who read the page: a misread
          of the flattened page text "(n - 2)2 lambda". Evidence for the
          corrected term: it is what the pattern k (n-k) gives at
          k = n-2, and it makes the coefficients read the same forwards
          and backwards, as k (n-k) = (n-k) k requires. The original relay
          is kept here as a record; it is superseded, not deleted. The
          paper itself was still not read in this build environment.
carried   the mapping: theta = half the turn, n = the simplex's vertex
          count, a helix in flat R^(n-1) with a translation along its axis.

          Read depth, 2026-11-16: BODY, via text extraction, parts
          OCR-garbled. Read by a co-author and relayed; still not fetched
          in this build environment. The 2026-11-15 status line above
          (ABSTRACT READ) is kept as the earlier record. Relayed from the
          body, CARRIED:
eq 5.1    tan n theta = (1 + sec 2 pi / w) tan theta
          the spherical case: the simplex's dihedral angle is 2 pi / w.
families  w = 3:  phi_v = 2 v pi / (n + 1)
          w = 4:  phi_v = (2 v - 1) pi / n
example   n = 4, edge pi / 5: a skew 30-gon, the Petrie polygon of {3,3,5}.
garbled   which parts of the extraction were garbled was not relayed: void.
```

Pointer to: `experiments/simplicial_helix.py`, `runs/simplicial_helix_seed0.json`.
The run takes theta as half a plane's turn and n as the simplex's vertex
count, which is the carried mapping; under it the tetrahedral helix of R^3
(turn acos(-2/3), n = 4) satisfies tan n theta = n tan theta. The 17 closed
chains do not, on any plane. Carried note: that is the expected reading,
since the chains are spherical (closed, no translation) and the equation is
for flat helices.

Pointer to: `experiments/helix_setting.py`, `runs/helix_setting_seed0.json.gz`.
Eq 5.1 with w taken from each chain's own dihedral angle, on the chains in
the setting (simplex vertex count = dimension of the space), and the
setting tags. OBSERVED there: w = 3 on the chains with turns 2 v pi / (n + 1)
and w = 4 on those with turns (2 v - 1) pi / n, as the relayed families
state; w = 5 on the 30-chain of tetrahedra with edge pi / 5.

DERIVED here from the relayed equation, n = 4: the bracket is
3 lambda^2 + 4 lambda + 3, whose roots have modulus 1 and real part -2/3,
so 2 theta = acos(-2/3) = 131.81 degrees, the turn of the R^3 tetrahedral
helix logged in `runs/corkscrew_seed0.json`.

---

## R6. Uniform 4-polytope (Wikipedia)

```text
where     https://en.wikipedia.org/wiki/Uniform_4-polytope
status    BODY READ 2026-11-30 (fetched through a summarising reader by a
          co-author, Perplexity; the page itself was not stored here)
carried   46 Wythoffian nonprismatic convex uniform 4-polytopes, counted
          9 (A4) + 15 (B4, 3 shared with F4) + 9 (F4) + 1 (snub 24-cell,
          "1 special snub form in the [3,4,3] group") + 15 (H4) - 3;
          D4 adds none; the grand antiprism is the one non-Wythoffian form
          (Conway and Guy, 1965); the bi-24-diminished 600-cell is listed
          as nonuniform, cells "(6) tdi"
used by   experiments/wythoff_residual.py (E1, E3, E6, E7, E9)
```

## R7. Convex uniform 5-polytopes

```text
where     https://en.wikipedia.org/wiki/Uniform_5-polytope
          https://hexagonmath.org/pdf/2611.00845v1
          https://zenodo.org/records/23751484
status    SEARCH SNIPPET ONLY, 2026-11-30. Not read.
carried   Wikipedia: 104 known convex uniform 5-polytopes, the complete set
          not determined; the grand antiprism prism the only known
          non-Wythoffian one. Preprint (Nov 2026): completeness of the list
          claimed, conditional on cited lower-dimensional classifications,
          written reductions and certificate checkers.
used by   open_questions.md Q18
```


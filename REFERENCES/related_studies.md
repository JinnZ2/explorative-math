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

## R8. abc triples (Martin and Miao)

```text
where     https://arxiv.org/abs/1409.2974 (read at ar5iv.labs.arxiv.org/html/1409.2974)
status    BODY READ 2026-12-17 through a summarising reader, first 100,000 of
          120,188 characters; the page itself was not stored here
carried   the infinite family (a, b, c) = (1, 9^n - 1, 9^n): 8 divides 9^n - 1
          for every n >= 1, so rad(abc) <= 6k < 8k + 1 = c with b = 2^3 k
used by   experiments/abc_shadow.py (family_part, n = 1..20)
```

## R9. abc conjecture (Wikipedia)

```text
where     https://en.wikipedia.org/wiki/Abc_conjecture
status    BODY READ through a summarising reader, stored copy dated 2026-12-14;
          the page's formulas did not come through
carried   counts of abc triples with q above 1, 1.05, 1.1, 1.2, 1.3, 1.4 for
          c < 10^2: 6 4 4 2 0 0;  10^3: 31 17 14 8 3 1;  10^4: 120 74 50 22 8 3;
          10^5: 418 240 152 51 13 6;  10^6: 1268 667 379 102 29 11.
          Top quality 1.6299 (2 + 3^10*109 = 23^5). "The abc conjecture is an
          integer analogue of the Mason-Stothers theorem for polynomials."
used by   experiments/abc_shadow.py (enum_part checks the rows to 10^4)
```

## R10. Mason-Stothers theorem (Archive of Formal Proofs, Eberl, 2017)

```text
where     https://isa-afp.org/entries/Mason_Stothers.html
status    ENTRY PAGE READ 2026-12-17 through a summarising reader; the formal
          proof was not read
carried   for three non-zero coprime polynomials A, B, C over a field summing to
          0, not all with vanishing derivatives:
          max{deg A, deg B, deg C} < deg rad(ABC)
used by   experiments/abc_shadow.py (polynomial_part)
```

## R11. Stern-Brocot tree (Wikipedia)

```text
where     https://en.wikipedia.org/wiki/Stern%E2%80%93Brocot_tree
status    BODY READ through a summarising reader, stored copy dated 2026-09-14
carried   every positive rational appears exactly once; a finite continued
          fraction [a0; a1, ..., ak] reaches the root 1/1 in a0 + ... + ak - 1
          steps; Stern 1858, Brocot 1861. The run-length word used here
          (R^a0 L^a1 ..., last run shortened by 1) is checked in code by walking
          the mediants, not carried
used by   experiments/abc_shadow.py (stern_brocot, tree pictures)
```

## R12. Primitive Pythagorean triple trees (MathWorld; Wikipedia)

```text
where     https://mathworld.wolfram.com/PythagoreanTriple.html
          https://en.wikipedia.org/wiki/Tree_of_primitive_Pythagorean_triples
status    BOTH READ through a summarising reader (stored copies dated 2026-12-16
          and 2026-09-04); the Wikipedia page's matrices did not come through
carried   MathWorld (Hall 1970, Roberts 1977): U = [1 2 2; -2 -1 -2; 2 2 3],
          A = [1 2 2; 2 1 2; 2 2 3], D = [-1 -2 -2; 2 1 2; 2 2 3], applied to the
          row vector (a, b, c) on the right, odd leg first; every primitive triple
          is (3, 4, 5) times a product of them. Wikipedia: root (3, 4, 5), each
          triple reached by one path; Berggren 1934, Barning 1963, Hall 1970.
          Checked in code: (3,4,5) U, A, D = (5,12,13), (21,20,29), (15,8,17)
used by   experiments/abc_shadow.py (berggren_path)
```

## R13. U.S. Climate Reference Network, daily product (NOAA NCEI)

```text
where     https://www.ncei.noaa.gov/pub/data/uscrn/products/daily01/README.txt
status    README READ through a summarising reader (stored copy dated 2026-10-23);
          the data files themselves were fetched 2026-12-25 and are not stored here
carried   28 fields a day; soil moisture and temperature at 5, 10, 20, 50, 100 cm;
          "an average of the day's hourly soil measurements"; missing values are
          -9999.0 or -99.000
used by   toolkit/uscrn.py, experiments bh, bi, bj
```

## R14. Six algorithms for soil thermal diffusivity (Gao, Wang, Horton, 2009)

```text
where     Hydrol. Earth Syst. Sci. Discuss. 6, 2247-2274.
          https://hess.copernicus.org/preprints/6/2247/2009/hessd-6-2247-2009.pdf
status    BODY READ through a summarising reader (stored copy dated 2026-10-15)
carried   k = w dz^2 / (2 ln(A1/A2)^2) from the amplitudes, and the same with the
          phase difference in place of ln(A1/A2); the two agree when
          W = dk/dz - (Cw/Cg) (water flux) is 0. In their field week ln(A1/A2)
          was larger than the phase difference throughout
used by   docs/ground_phase_angle_2026-12-25.md (accepted cause for a != b)
```

## R15. Conduction and conduction-convection models (Tong, Gao, Horton, Wang, 2017)

```text
where     J. Hydrometeorology 18(1), 109-118, doi 10.1175/JHM-D-16-0086.1
          read at https://dr.lib.iastate.edu/handle/20.500.12876/4766
status    ABSTRACT READ through a summarising reader. Body unread
carried   conduction alone does not always do well for soil; diffusivity for a fixed
          phase shift depends on whether the shift is larger or smaller than the
          logarithmic amplitude attenuation
```

## R16. Constant phase element (Allagui, Balaguera, Elwakil)

```text
where     arXiv:2510.17812, "Energy-based interpretation of the dispersion
          coefficient of the constant phase element"
status    READ IN PART through a summarising reader
carried   "a clear physical meaning of the element and its parameters is still
          clouded and ill-defined"
used by   docs/ground_phase_angle_2026-12-25.md (S3)
```

## R17. Kramers-Kronig, Bode, and the meaning of zero (Bechhoefer)

```text
where     arXiv:1107.0071
status    READ IN PART through a summarising reader
carried   phase lag is about (pi/2) times the local log-log slope of the magnitude
          where the slope holds over about a decade; exact for minimum-phase
          responses; other responses lag more
used by   toolkit/uscrn.py power_angle (the 4-band data span about 1.3 decades)
```

## R18. The Ekman spiral (Southard, Introduction to Fluid Motions, 7.04)

```text
where     https://geo.libretexts.org/ (Flow in Rotating Environments, 7.04)
status    PAGE READ through a summarising reader
carried   at the depth where the current is opposite to the surface current its
          speed is e^-pi of the surface speed
used by   experiments/diffusion_phase.py (part C)
```

## R19. Propagation constant; Warburg element (Wikipedia)

```text
where     https://en.wikipedia.org/wiki/Propagation_constant
          https://en.wikipedia.org/wiki/Warburg_element
status    BOTH READ through a summarising reader (stored copies of 2026-09-04)
carried   real part = attenuation constant, imaginary part = phase constant; the
          Warburg element models diffusion and is "a constant phase element (CPE),
          with a constant phase of 45 degrees"
```

## R20. Site-specific soil properties of the USCRN soil moisture (Wilson et al. 2016)

```text
where     Vadose Zone Journal 15(11), vzj2016.05.0047, doi 10.2136/vzj2016.05.0047.
          Read at https://repository.library.noaa.gov/view/noaa/45305
status    BODY READ 2026-12-26 by PDF text extraction (network-wide statistics only);
          the per-station supplementary table NOT FETCHED: ftp.atdd.noaa.gov is dead,
          no mirror found (Internet Archive offline, none on the web or in code)
carried   70 of 114 USCRN sites; sand, silt, clay, bulk density, field capacity,
          wilting point at 5, 10, 20, 50, 100 cm, three pits per station; texture
          varied more with depth than between pits; bulk density less consistent
          between pits (slope 0.6, R2 0.4) than field capacity and wilting point
used by   docs/g3_soil_texture_2026-12-26.md (the table gap G3 wanted; only its
          2024 republication, R21, could be used)
```

## R21. USCRN soil water content and bulk electrical conductivity (Wilson et al. 2024)

```text
where     Vadose Zone Journal 4(4), vzj2.20336, doi 10.1002/vzj2.20336.
          Read at https://repository.library.noaa.gov/view/noaa/66597
status    TABLES 1 AND 2 READ 2026-12-26 by PDF text extraction; body skimmed
carried   Table 1: per-station sand, silt, clay, bulk density (ranges across depths
          0.05-1 m) for 23 stations, from the same cores as R20. Table 2: depth
          profiles for 5 of them (Champaign IL, McClellanville SC, Selma AL,
          Goodridge MN, Elgin AZ). Table 2's Champaign rows carry Elgin's
          latitude and longitude (40.84, -96.56 does not appear; 31.59, -110.5
          does, on both blocks): a copy error in the paper, carried as read
used by   experiments/bk_soil_texture.py, runs/soil_texture_seed0.json,
          docs/g3_soil_texture_2026-12-26.md
```

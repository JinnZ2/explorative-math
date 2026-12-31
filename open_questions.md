# Open questions

Unsolved prompts. **There is no answer key**, here or anywhere in the repo.

Each prompt names the probe that would say it is resolved and the toolkit
pieces that reach it. An attempt is a run: log it through `toolkit.loghook`,
whatever it shows, including a result that resolves nothing. Status for every
prompt is **OPEN** until a run file shows the probe reading it asks for.

Several prompts come from something an existing run recorded and did not
explain. Those name the run.

Co-authored. CC0.

---

## Find-the-angle challenges

**Q1. Tesseract.** Find rotation planes and angles in R⁴ where the 2D
projection of `hypercube(4)` shows the highest k that `rotational_symmetry`
reports.
- Resolved when: a logged run gives the angles and the k, and no other
  logged run beats that k.
- Tools: `primitives.hypercube`, `composers.rotate_project`,
  `probes.rotational_symmetry`.
- Recorded beside it: `runs/coxeter_plane_seed0.json` projects the
  tesseract, 16-cell, 24-cell and 5-cell onto their Coxeter planes and logs
  mirror axes and `rotational_symmetry` at `k_max` 24. It gives a projection
  basis, not rotation planes and angles, and searches no other orientation.
- Note, 2026-11-30 (Perplexity): Kimi sent a run archive giving four
  rotations, (0,3) 0.61548, (0,1) -0.52360, (1,3) -0.61548, (1,2) -0.78540
  rad, applied in that order, with k = [2, 4, 8]. Replayed here with
  `toolkit` it reads [2, 4, 8] at 1e-6 and 1e-9, and its plane is the B4
  Coxeter plane above. No logged run found reads higher. Not established:
  that 8 is the highest k; that an archive without its script counts as a
  logged run here. Filed, not moved into `runs/`:
  `docs/outside/2026-11-30_kimi-q1-tesseract/`.
- Note, 2026-11-30 (Perplexity): Kimi's follow-up says the script and the
  prereg file do not exist as files. The run survives only as the archive.
  Its sweep scheme is settled as moved in place for the listed planes and
  appended last for (0,2) and (2,3); Kimi's all-appended account fails on
  (0,1). Q1 stays open. See
  `docs/outside/2026-11-30_kimi-q1-tesseract/followup/`.
- Note, 2026-11-30 (Perplexity): second follow-up. The seed0 archive is
  filed, and the search arms' seed is resolved: Random(0) reproduces the
  archived counts, and `params.seed` is the archive index. The prereg text,
  pasted separately, hashes to LOOP_RECORD's value. Its prediction that
  random orientations read k=[] fails: all 2000 read [2], because the
  tesseract is centrally symmetric. Q1 stays open. See
  `.../followup/round2/`.

**Q2. 24-cell.** The same question for `cell24()`.
- Resolved when: as for Q1.
- Tools: `primitives.cell24`, `rotate_project`, `rotational_symmetry`.
- Recorded beside it: `runs/coxeter_plane_seed0.json`, as under Q1.

**Q3. 5-cell search path.** `simplex_4d` reaches the symmetric (Petrie)
view only by construction; 2000 random rotations never came near it
(`runs/simplex_4d_seed0.json`). Find a path through rotation angles from a
random start to the Petrie plane along which `pentagon_score` never rises.
Or find where every path must rise.
- Resolved when: a logged path, scored step by step.
- Tools: `experiments/simplex_4d.py`, `primitives.rotate_many`.
- Recorded beside it: `runs/mirror_sweep_seed0.json` reads mirror axes on
  360 frames of one seeded tour of the 5-cell and the 16-cell. It is a
  mirror reading along a fixed path, not a `pentagon_score` path.
  `runs/mirror_pursuit_seed0.json` logs descent paths from random starts,
  scored step by step on `mirror_residual`, not on `pentagon_score`.

**Q4. Mirror change under a φ overlay.** Overlay `icosahedron()` with its
φ-scaled copy (`composers.phi_stack`, ks (0, 1)). Find the rotation angle
at which `mirror_symmetry` changes its count of axes.
- Resolved when: two logged runs either side of the angle, with different
  axis counts.

**Q5. Three gaps.** Find a slope s for the Z² cut where
`distinct_gap_lengths` reports three lengths. Or find what about the window
keeps it at two.
- Resolved when: a logged cut run with three lengths, or a run plus a
  stated reason.
- Tools: `composers.cut_and_project`, `strip_window_1d`,
  `generator` "cut" pipeline.
- Annotation, 2026-11-15. Status: DERIVED, not run. Q5 stays OPEN.
  - OBSERVED (`runs/weighted_window_seed0.json`, slope 1/phi, windows
    centred on the cut): gap-length counts 3, 2, 3, 3, 3 at weight levels
    0.9, e^-1/2, 0.5, 0.1, 0.01. The level e^-1/2 is half-width sigma,
    which is the full width of the hard strip.
  - DERIVED: the table fits the three-distance theorem (Steinhaus): at
    most three gap lengths for any window width, two only at particular
    widths. The canonical strip width is one of them.
  - PROPOSED test: sweep the window width finely at a fixed slope and
    record the gap-length count against width. Expectation carried into
    the test: two only at the canonical width(s), three elsewhere. Which
    widths other than the canonical one give two is not stated here.
  - Not decided: whether the 3-length levels in that run count as "a
    logged cut run with three lengths". They come from centred windows of
    other widths, not from `strip_window_1d`.
  - Tools for the sweep: `composers.cut_and_project(weight=...)`,
    `gaussian_weight`; `generator` `cut_weighted` pipeline.
- Annotation, 2026-11-18 (Manus; predictions hashed first, `docs/prereg/`; details in `docs/adversarial_probes_2026-11-18.md`). Status: OBSERVED. Q5 stays OPEN.
  - OBSERVED (`runs/q5_width_sweep_seed0.json`, slope 1/phi, centred hard window, about 1,200 points, r = width / canonical width, 0.05 to 2.00 step 0.01): at most 3 lengths everywhere; 2 only at r = 1.0 on that grid.
  - OBSERVED (`runs/q5_special_widths_seed0.json`, EXPLORE): the 0.01 grid missed other two-length widths. At r = phi^k for k = -5..1 (0.0902, 0.1459, 0.2361, 0.3820, 0.6180, 1.0, 1.6180) the count is 2, and 20 other lattice-vector widths give 3. This does not match the 2026-11-15 expectation "two only at the canonical width(s)". The rarest gap is 0.3823 = 1/phi^2 of gaps at each two-length width.
  - OBSERVED (`runs/q5_slopes_seed0.json.gz`): at the canonical width the count is exactly 2 for 158 of 158 irrational slopes (8 named, 150 random in (-3, 3)); every 3-length reading passes `three_gap_sum`. Rational slopes are not limited to 2 (slope 3 reads 2, 4, 3 at w(1-1e-9), w, w(1+1e-9); slope 1 reads 1, 3, 2).
  - OBSERVED (8 slopes, m <= 6; 5 slopes to m <= 20 in `runs/q5_slopes_followup_seed0.json`, EXPLORE): every one-sided record approximation width |m|s| - n| gave 2; so did w = 1 and w = 1 + |s|; other lattice-vector widths tested gave 3. Moving the window off-centre changed the count in none of 55 cases.
  - So "three lengths" is answered (generic width, any slope tested). "What keeps it at two" is partly answered by the record-width list above; why those widths and not others is PROPOSED, not shown. Not tested: records beyond m = 20, non-interval windows, higher dimension.

## Prompts from recorded runs

**Q6. Fibonacci prefix periods.** In `runs/fibonacci_chain_seed0.json`,
the smallest period of each prefix lands on Fibonacci numbers. At another
irrational slope, which integer sequence do the prefix periods land on?
- Resolved when: logged runs at several slopes, each with its
  `period_profile` listed beside a sequence it matches, or marked "no match".

**Q7. Golden-angle asymmetry.** In `runs/golden_angle_seed0.json`,
golden+0.1° ranks below golden+0.5°; the ranking is not symmetric about the
golden angle. Does the asymmetry persist as the number of points grows, or
is it a finite-N effect?
- Resolved when: an N sweep logged, with `nn_cv` for golden ±0.1° and ±0.5°
  at each N.

**Q8. Orbit stall.** In `runs/generated_seed5.json` (alpha ≈ 0.2554), the
prefix period profile is 184 at both 256 and 512 steps, while seed 6 keeps
growing. Find which alphas stall at 512 steps and at what period.
- Resolved when: an alpha sweep logged, with the stall points listed.
- Tools: `composers.iterate`, `probes.period_profile`.
- Recorded beside it: `runs/orbit_exact_seed0.json` remakes this one orbit
  in exact arithmetic and carries it to 4096 steps. It is one alpha, not
  the sweep. See `docs/resolution_leak.md` rows 3a, 3b.

**Q9. Half-mass dimension.** For the normalised-Gaussian sampler in
`near_orthogonality`, at which dimension does the share of angles within
90 ± 5° cross 0.5? At 400 pairs, does the crossing move with the seed?
- Resolved when: a dimension sweep over several seeds, logged.
- Annotation, 2026-11-18 (Manus; predictions hashed first, `docs/prereg/`). Status: OBSERVED.
  - OBSERVED (`runs/q9_half_mass_seed0.json`): 100 seeds x dims 30..100 step 5 x 400 pairs; per-seed straight-line fit of the share against dimension, solved for 0.5. Pooled mean crossing 64.19, between-seed SD 1.82, range 59.5 to 68.9. So the crossing does move with the seed at 400 pairs, by about 2 dimensions (SD).
  - OBSERVED (`runs/q9_fit_diagnostic_seed0.json`, EXPLORE): the exact share (numerical integral) crosses 0.5 at 61.16. The same straight-line fit applied to the exact curve over 30..100 gives 64.02, so about 3 of the offset is the fit window, not sampling. Fitted over 45..80 the exact curve gives 61.96 and the empirical pooled mean 62.14 (SD 2.62).
  - Bound: the exact value is a Simpson integral, not a closed form.

**Q10. Two compressibility probes disagree.** Every run records both an
LZ76 phrase count and a zlib ratio of the same symbol string. Find two runs
that the two measures rank in opposite order.
- Resolved when: the pair, with both values, written beside the run files.
- Known limit: zlib's header makes its ratio exceed 1 on short strings, so
  compare runs of similar length.

## Across the two builds

**Q11. Where do the builds disagree, and which choice causes it?**
The repository holds two independent builds of one spec: Manus
(`explorative_math/`) and Claude Code (`toolkit/`). `compare/` logs every
field where they meet as AGREE / DIFFER / ONLY_IN_A / ONLY_IN_B
(`compare/runs/*.jsonl`, summary in `docs/two_builds.md`). For each DIFFER,
which design choice produces it? Is it the seeding rule, the normalisation,
the meaning of a composition, the measurement origin, or float rounding?
And which disagreements survive once that choice is aligned?
- Resolved when: a logged comparison run, for each DIFFER group, with the
  choice aligned and the field re-checked.
- Do not resolve it by making the builds identical.
- Annotation, 2026-11-18 (Manus; predictions hashed first, `docs/prereg/`). Status: OBSERVED for the groups below; the schema group was not re-checked.
  - OBSERVED (`runs/q11_aligned_seed0.json`): each DIFFER group re-read after aligning the named choice. Constants: both golden-angle floats within 1 ulp of a 60-digit value (A -0.19 ulp, B +0.81 ulp); aligned difference 0. Shell formula: A's `-expm1(n*log1p(-t))` is closer to the exact value in 20 of 21 differing cells; B's is closer at d = 20, t = 0.1 (errors 4.9e-17 against 6.2e-17). Hypercube and cross-polytope: identical after a common circumradius and sort. Simplex: same ambient dimension and same pairwise-dot multiset, so the same shape in a different orientation. phi composition: scaling by phi and rotating by +golden angle reproduces A's union to 3.1e-16 on 8 of 8 frames; -golden misses by 0.14 to 0.88. Orthogonality statistics: with A's stream replaced by `Random(0)` in memory, 400 of 400 pairs are identical at d = 2, 20, 50, 100, 200 and the mean-angle difference is 0.
  - So each DIFFER group is explained by one choice: stream, omitted rotation, vertex order and orientation, or float rounding.

**Q12. Same symmetry answer, different unions: real equality or probe
resolution?** Status: **PROPOSED** (not run).

In `compare/runs/phi_scale_vs_phi_scale_rotate.jsonl`, Build B's
`rotational_symmetry` probe returns the same list for both builds' unions on
all 8 frames. The unions are not the same: on cross-polytope frames 1–3,
Build A's union (`phi_scale_rotate`) has 16 distinct directions and Build B's
(`phi_scale`) has 8.

OBSERVED, from the jsonl:
- Cross-polytope frame 0: both `[2, 4]`.
- Cross-polytope frames 1–3: both `[2]`.
- Simplex frame 0: both `[3]`.
- Simplex frames 1–3: both `[]`.

Two readings are both open:
- *Real equality.* Rotating a k-fold set by a fixed angle, then adding the
  copy, keeps the same k, so the order really is the same.
- *Probe resolution.* The probe cannot see the difference. DERIVED from the
  code: `rotational_symmetry` tests only k in 2..`k_max` (default 12), at a
  relative tolerance (default 1e-6), about the centroid. So a 16-fold set
  could only show up as its divisors ≤ 12, and two sets whose orders differ
  above 12, or by less than the tolerance, read the same.
  - "16 vs 8" is a count of distinct directions, not a symmetry order.

- Test: run the probe on shapes whose symmetry orders are known and
  different (for example regular polygons with k = 5, 8, 13, 16, 24, and a
  k-gon plus its φ-scaled rotated copy). Report, for each pair, whether the
  probe separates them, and at which `k_max` and tolerance.
- Resolved when: that run is logged, with each shape's known order beside
  the probe's output.
- Tools: `toolkit.primitives.regular_polygon`, `toolkit.composers`
  (`phi_stack`; a scale-and-rotate copy), `toolkit.probes.rotational_symmetry`.
- Recorded beside it: `runs/symmetry_resolution_seed0.json` reads the probe
  on a regular 8-gon and 16-gon, and on the two unions, at `k_max` 12 and
  24 and tolerance 1e-6 and 1e-9. Two of the shapes this test lists, not
  all of them. The same run reads `mirror_symmetry` on the two unions;
  `runs/mirror_sweep_seed0.json` reads it on 360 frames per shape.
  See `docs/resolution_leak.md` rows 2a, 2b, 2c.
- Annotation, 2026-11-18 (Manus; predictions hashed first, `docs/prereg/`). Status line above is unchanged; note that `runs/symmetry_resolution_seed0.json` exists, so "not run" may be stale.
  - OBSERVED (`runs/q12_extended_seed0.json`): regular k-gons for k = 5, 8, 13, 16, 24 at k_max 12, 24, 32 read exactly the divisors of k up to k_max (13: [] at 12, [13] at 24 and 32). A k-gon united with its phi-scaled copy rotated by 7 deg or by 180/k deg reads the same list as the bare k-gon in all 30 union rows.
  - DERIVED: for a centred polygon, rotation by 360/k commutes with the rotate-and-scale that makes the copy, so the union is invariant under it; the equality is real, not probe resolution. This covers centred polygons only, not the cross-polytope frames in `compare/runs/`.

## Projection and the source lattice

**Q13. What survives the shadow?** Which measured properties survive
projection unchanged, and which need the source lattice to distinguish?
Take two different source lattices, with cuts and windows chosen so that
both give the same shadow (the same projected point set, or the same gap
word). Apply every probe to both. Sort the probes into those that read the
same on both shadows and those that differ only once the source is given.
- Status: PROPOSED. No run has been made. The pair of lattices is not
  chosen; choosing one is part of the prompt.
- Resolved when: a logged run for each source, the two shadows shown equal
  by a stated test, and each probe listed as "same on the shadow" or
  "needs the source", with its reading on both.
- Tools: `composers.cut_and_project` (hard window, or `weight=` with
  `gaussian_weight`), `primitives.lattice_zn`, `lattice_hex`, `probes`.
- Recorded beside it: `runs/weighted_window_seed0.json` logs one lattice
  under two windows. That is one source, so it is not an attempt at Q13.
- Pointers: `REFERENCES/related_studies.md` R1.

**Q14. Third-gap frequency against distance from a 2-gap width.**
Status: **PROPOSED** (not run).

At a window width that gives two gap lengths, the third length has
frequency zero. Near such a width it is rare
(`runs/window_extent_seed0.json`: 20 of 1996 gaps, where width x norm sits
8.598e-03 from the nearest m + n*slope with |m|, |n| <= 10). Is the
frequency of the third gap proportional to the residual of width x norm
from the nearest m + n*slope?
- Test: fix a slope. Sweep window widths near a 2-gap value. At each
  width log the third-gap frequency, the residual, the nearest (m, n), and
  the bounds the reading was taken at: number of points, gap cluster
  separation, the range of m and n searched, the sweep step.
- Resolved when: that sweep is logged with frequency beside residual at
  every width, and a stated check of proportionality with its reading
  (holds, fails, or not interpretable atm).
- Tools: `experiments/window_extent.py` (`band_lattice`, `nearest_combos`),
  `composers.cut_and_project`, `probes.three_gap_sum`,
  `probes.min_stretch_tag`.
- Known limit: a stretch too short for the frequency it is measuring
  reads zero. See `docs/resolution_leak.md`.

## Where a compression stops

Added 2026-11-30 from the mismatches of `experiments/wythoff_residual.py`
(av). Procedure and readings: `docs/where_a_compression_stops.md`.

**Q15. Alternation inside or outside the compression.** (from E1)
Ringed diagrams reach 45 distinct point sets in rank 4; the carried count is
46 with the snub 24-cell inside as an alternation. Add alternated diagrams
(remove every other vertex of a ringed form, where that is defined) to C1.
Which alternations give a point set with one profile at every vertex, which
of those are new, and is the grand antiprism then the whole residual?
- Status: PROPOSED (not run).
- Resolved when: a logged run lists every alternation tried, whether it is
  defined, its signature, and the residual under the enlarged C1, with the
  code length of the enlarged C1 beside the old one.
- Tools: `wythoff_residual.wythoff`, `signature`, `profile_count`.
- Note, 2026-11-30: run as ax (`experiments/alternation.py`). Alternation adds
  exactly the snub 24-cell (from B4[1,2,3], D4 all-ringed, F4[0,1], F4[2,3]);
  45 + 1 = 46, and the grand antiprism is then the whole residual among the
  uniform forms. The code length of the enlarged C1 was not computed: open.

**Q16. An instrument that sees cells.** (from E9)
Distance profiles cannot tell the bi-24-diminished 600-cell from a uniform
polytope. Read cells: convex hull facets, then whether each cell is a
uniform polyhedron. Does C2 then split into uniform and nonuniform outputs,
and is the nonuniform part the residual of C2?
- Status: PROPOSED (not run).
- Resolved when: facets logged for the 96-, 100- and 72-point sets (and the
  bound the hull was read at), with each cell type and whether it is
  uniform.
- Tools: `toolkit/hull4.py` (brute force; cost on 100 points not measured).
- Note, 2026-11-30: run as aw (`toolkit/cells.py`, `experiments/cell_reading.py`).
  Yes: of C2's outputs only the snub 24-cell and the grand antiprism read
  uniform. The bi-24-diminished reads closed, equal edges, one profile, cells
  not uniform (see Q23). Read at shells 2 (3 where logged); 13 of 45 controls
  above 720 vertices not read (Q21).

**Q17. Where does rounding start to merge or split points?** (from E11)
At key_digits 9 four H4 orbits are over-counted; at 5-8 none are. Sweep the
key bound per orbit and log the first value at which the count departs from
a divisor of |W|, against the orbit's radius. Do any other experiments here
deduplicate by rounding at a bound that sits near such an edge?
- Status: PROPOSED (not run).
- Resolved when: the sweep is logged per orbit, and every other dedup site
  in `toolkit/` and `experiments/` is listed with its bound.

**Q18. The same loop in rank 5.** Run C1 on A5, B5, D5 and the prisms over
rank-4 forms. Carried, not checked: Wikipedia ("Uniform 5-polytope") lists
104 known convex uniform 5-polytopes and calls the set undetermined; a
preprint dated November 2026 (hexagonmath.org, 2611.00845v1; Zenodo record
23751484) claims completeness conditional on its cited classifications and
certificate checkers. Where does C1 stop in rank 5, and does the residual
read the same as either source?
- Status: PROPOSED (not run). Neither source has been read past a search
  snippet; see `REFERENCES/related_studies.md` R6, R7.
- Resolved when: a logged run with every ring set, its signature, the
  residual, and each source's count set beside it as holds / fails / not
  interpretable atm.
- Note, 2026-11-30: run as az (`experiments/wythoff_rank5.py`). A5 19, B5 31,
  D5 8, prisms 44 new, plus the two C2 prisms: 104 distinct point sets, the
  carried count. No rank-5 alternation is new, and alternating a prism
  diagram misses equal edges: the snub 24-cell prism comes only from prism
  after alternation (Q20). Uniformity is not read in rank 5 (Q24); 104 is a
  count of point sets with one profile, not a check of either source's list.

**Q19. Does the degrees-of-freedom count fail only on hidden symmetry?**
(from ax H1b) Free ring ratios against generic edge-class conditions predicts
equal edges in rank 4 except on B4[1,2,3] and D4 all-ringed, and both give
the snub 24-cell, whose symmetry (576) exceeds the construction's kernel
(192, 96). In rank 5 the count never fails. Test in rank 3: the alternated
truncated octahedron (expected: the icosahedron, symmetry beyond B3's
rotation group). Is every failure of the count a larger symmetry of the
output?
- Status: PROPOSED (not run).
- Note, 2026-11-30: ba ran the rank-3 case as a side reading (EXPLORE). The
  alternated truncated octahedron (s B3[1,2]) gives the icosahedron with
  free 1 = conditions 1: the count does NOT fail there, though the output has
  symmetry beyond the construction's. So larger symmetry does not imply a
  failed count. In ranks 4-5 every count failure with equal edges is a
  demicube (16-cell, 5-demicube) or the snub 24-cell. The converse question
  stays open.
- Resolved when: a logged run lists every alternation solved in ranks 3-5 (at
  least ba's set), each with free ratios, generic conditions, whether equal
  edges are reached, and the output's symmetry order beside the construction
  kernel's order. The answer is no if some count failure with equal edges has
  output symmetry equal to the kernel's; yes over that set if none does, with
  the set named. (Added 2026-11-30 by Perplexity: the entry was written
  without one; Kimi's bridge-gaps scan read it as having no falsifier.)

**Q20. Alternation and prism do not commute.** (from az K3) The snub
24-cell prism is prism(alternate(F4[0,1])); alternate(prism) stops at
residual ~0.04. Which ordered compositions of ring, alternate, prism and
remove-vertices (C2) reach which point sets, and is 104 the closure under a
fixed order?
- Status: PROPOSED (not run).
- Note, 2026-11-30: ba (`experiments/loop_length.py`) answers the closure part
  for convex targets bounded at 12-gon factors: closure of {ring, product,
  alternate, remove} under any order reaches 104 core + 314 product forms in
  rank 5 (418). Without a product taken after alternation (cut B) it does not
  close. Which fixed orders reach it was not enumerated.
- Resolved when: a logged run enumerates fixed orders of ring, product,
  alternate and remove (each a sequence, the sequences listed before the run)
  and gives, for each order, the reached count and residual against the 104
  and against ba's 418, marking which orders close. (Added 2026-11-30 by
  Perplexity: the entry was written without one; Kimi's bridge-gaps scan read
  it as having no falsifier.)
- Note, 2026-11-30 (Perplexity, after ChatGPT's Q26 specification): "reaches
  104 core + 314 product forms" above is a count. ba's residual is the
  target count minus the number of distinct signatures reading uniform; which
  forms were reached was not set against a named list. Count matched,
  membership not read. See `docs/outside/2026-11-30_chatgpt-q26-spec/`.

**Q21. The cell reader's size bound.** (from aw) 600-cell 16 s, a 720-point
set 40 s; 13 of 45 controls above VMAX = 720 are void, including F4
omnitruncated and most H4 forms. For a vertex-transitive set one vertex's
star may be enough: does reading the star of vertex 0 and moving it by the
group reproduce the full reading on every set read so far?
- Status: PROPOSED (not run).
- Resolved when: a logged run reads the star of vertex 0, moves it by the
  group, and sets its vertex, edge, face and cell counts beside the full
  reading on every set aw read in full; every count equal, or each difference
  listed. (Added 2026-11-30 by Perplexity: the entry was written without one;
  Kimi's bridge-gaps scan read it as having no falsifier.)

**Q22. The widening rule.** (from aw) 600-cell minus 3 decagon pairs closed
only at shells 3; every other set closed at 2. Is failure to close at
shells 2 a sign of more than one edge length (it had three), and is there a
shell count fixed by the edge-length ratios in advance?
- Status: PROPOSED (not run).
- Resolved when: a rule giving the shell count from the edge-length ratios is
  written before a run, and a logged run reads every set aw and ba read at
  shells 2, 3 and 4, with its number of edge lengths beside; the rule holds on
  every set, or each set where it fails is listed. (Added 2026-11-30 by
  Perplexity: the entry was written without one; Kimi's bridge-gaps scan read
  it as having no falsifier.)

**Q23. Is C2 a compression of a different class?** (from aw) Bi-24-diminished
reads closed, equal edges, one profile, cells not uniform: the scaliform
condition (carried, not read). Which other vertex-removals of the 600-cell
read the same, and does C2 restricted to them match a carried list of
scaliform 4-polytopes?
- Status: PROPOSED (not run). No list has been fetched.
- Resolved when: a carried list of scaliform 4-polytopes is fetched (page and
  date logged), and a logged run reads each C2 removal (named families, k
  disjoint members) for closure, equal edges, one profile and cell uniformity;
  each scaliform reading is matched to the list or listed as not on it. (Added
  2026-11-30 by Perplexity: the entry was written without one; Kimi's bridge-
  gaps scan read it as having no falsifier.)

**Q24. Uniformity in rank 5.** (from az) The cell reader is R^4 only. Read
4-faces of a rank-5 set (each facet a 4-polytope read by `toolkit/cells.py`
after projecting to its hyperplane) and check the 104 against uniformity.
- Status: PROPOSED (not run).
- Resolved when: a logged run reads the 4-faces of each of the 104 rank-5 sets
  (each facet projected to its hyperplane and read by `toolkit/cells.py`,
  closure certificate kept) and gives uniform, not uniform, or void at the
  size bound for each set. (Added 2026-11-30 by Perplexity: the entry was
  written without one; Kimi's bridge-gaps scan read it as having no
  falsifier.)

**Q25. The loop length in non-convex rank 3.** (from ba, carried only) Under
cut A extended to Schwarz triangles (star polygons in I2(p/q)), the 75
nonprismatic uniform polyhedra need ring, product, alternation, and one more
kind for the great dirhombicosidodecahedron, which "cannot be made by the
Wythoff construction from a spherical triangle" (Wikipedia, fetched
2026-11-30). Predicted count 4 > 3: the first place the rank bound would
break. Needs: Wythoff on Schwarz triangles, a reader for self-intersecting
faces, and a declared fourth kind (the quadrilateral symbol | 3/2 5/3 3 5/2).
- Status: PROPOSED (not run).
- Resolved when: the fourth kind is declared before a run, and a logged run
  with Wythoff's construction on Schwarz triangles reads the 75 nonprismatic
  uniform polyhedra against a carried list (page and date logged), with the
  residual for every subset of kinds and the step count set beside the rank,
  3. (Added 2026-11-30 by Perplexity: the entry was written without one;
  Kimi's bridge-gaps scan read it as having no falsifier.)

**Q26. A count that does not depend on the cut.** (from ba) The same
geometry gives 3, 2, or "does not close" under two menu cuts. Is there a cut
fixed in advance by something other than the targets (for example, one kind
per operation on the diagram, its group, or its point set), and does the
count under it still meet the rank in rank 3?
- Status: PROPOSED (not run).
- Resolved when: a cut is declared before a run by a rule that does not refer
  to the targets, and a logged run under it gives the subset residuals and
  step counts for ranks 2-5 as ba does. (Added 2026-11-30 by Perplexity: the
  entry was written without one; Kimi's bridge-gaps scan read it as having no
  falsifier.)

**Q27. Does a path reading rank with ABC quality?** (from bd) On the surface
(u - v)^2 + 4uv = (u + v)^2, Stern-Brocot word length does not rank with q
(Spearman -0.019 at y <= 100); the number of runs ranks weakly against it
(-0.232), and the q > 1 points sit on few-run words. Is there a reading of
the path (run count, longest run, run lengths' square content, Berggren word)
that ranks with q, and does it hold as the bound grows?
- Status: RUN 2026-12-29, answered NO for the declared readings (was PROPOSED).
- Resolved when: the readings are declared before a run, and a logged run at
  reduced y >= 300 gives the rank correlation of q with each, every point in
  the bound (no sampling), beside the y <= 100 values of
  runs/abc_shadow_surface_seed0.json.gz; a reading counts only if its sign and
  size hold at both bounds.
- RUN 2026-12-29 (experiments/q27_path_rank.py, runs/q27_path_rank_seed0.json.gz,
  readings declared first in docs/prereg/prereg_q27_q28_2026-12-29.json):
  ANSWERED NO for the five declared readings at y <= 100 and y <= 300 (3,043 and
  27,397 points, no sampling). Only the run count, already in this entry, is at or
  above the pre-registered cut, and it falls from -0.232 to -0.202 as the bound
  triples. Report: docs/q27_q28_sweeps_2026-12-29.md.

**Q28. One form instead of a square root, and addition beside multiplication.**
(from be) In Cl(3,0) the charts that can carry integer multiplication are the
blade-spanned commuting subalgebras closed under the product; the largest has
dimension 4, and in it the walk back from a shape to its number is an exact
integer square root, because the product of a shape over its four images is
n^2, not n (OBSERVED, runs/number_shape_multiplicative_seed0.json). Two
questions follow. Is there an algebra of this family in which one quadratic
form reads the number back directly, with no square root, and every positive
integer represented? And does any chart carry addition and multiplication at
the same time, so that the sum of two shapes decodes to the sum of the two
numbers and the product to the product (in be, the digit spread carries a
restricted addition and no multiplication; the four-dimensional chart carries
multiplication and not addition)?
- Status: RUN 2026-12-29, both halves answered NO (was PROPOSED).
- Resolved when: the algebra and the decode are declared before a run, and a
  logged run gives, for every n in a stated range, whether the walk back is
  exact and whether each of the two operations is carried, with every failure
  kept and its reason given; a chart counts as carrying an operation only if
  every tested pair in the bound decodes, no sampling.
- RUN 2026-12-29 (experiments/q28_charts.py, runs/q28_charts_seed0.json, charts and
  decodes declared first in docs/prereg/prereg_q27_q28_2026-12-29.json): BOTH HALVES
  ANSWERED NO. No quadratic form <M s(M)>_0 on any of the three dimension-4 charts is
  scalar-valued, so the square root is not removable by a degree-2 form of this
  family; the eight scalar-valued forms are the two the repo already had and each
  misses infinitely many integers. No chart carries both operations: the
  four-dimensional chart carries multiplication on every pair and addition on none,
  the digit spread the reverse, and the digit spread's product decodes correctly only
  below 100 (first failure 10 x 10). Report: docs/q27_q28_sweeps_2026-12-29.md.

**Q29. One angle at every period, and it is not 45.** (from bh) Between 20 and
100 cm the temperature wave at Oakley KS reads 47 to 50 degrees and at
Shabbona IL 40 to 42 at all eight bands from a year to 10 days, where loss
or carried heat would let the short periods go back to 45. What kind of
ground does that?
- Status: PROPOSED (not run).
- Resolved when: at least two makeups of the ground (diffusivity changing
  with depth; a constant-phase law) are written down before a run, each is
  fitted at half the bands and judged on the others, and one misses by less
  than the station's own first-half / second-half difference while the other
  does not; or both miss, which is logged as such.

**Q30. What sets a place's own angle?** (from bh, bi) 28 stations keep one
angle, 40 to 49, and it repeats in the other half of the years. Mean
moisture, wetter below than above, and wet against dry do not go with it.
Two stations in Newton GA read 48.2 and 42.7.
- Status: PROPOSED (not run).
- Resolved when: a ground property (texture, mineral, stones, roots and
  burrows, frost days) is taken from a source other than the temperature
  files, the direction is stated before looking, and its rank correlation
  with the angle over the steady stations is beaten by fewer than 5 in 100
  random dealings; every property tried is logged, with the number tried.

**Q31. What bends the yearly wave at Necedah WI?** (from bj) Attenuation over
phase lag is 1.26 over ten years together, 1.14 to 1.51 year by year, and more
with depth. Wetter ground 3 m down gives 1.27; so may other things.
- Status: PROPOSED (not run).
- Resolved when: the water level at the station is measured, or the ratio
  year by year is set against the level of the pond beside it, with the sign
  expected stated first.

**Q32. A second pair of eyes on the 45 path.** (from bf to bj) All code so far
is one model family's.
- Status: PROPOSED (not run).
- Resolved when: another family, or a person, codes the angle from the
  definition in docs/ground_phase_angle_2026-12-25.md without opening
  toolkit/uscrn.py, on the same files, and logs the 78 angles beside these.

**Q33. Two starts, one net: exactly, or only to 50 digits?** (from irreversible.py) At step
0.1, two starts 2.00 apart in one weight train to nets 3e-44 apart.
- Status: PROPOSED (not run).
- Resolved when: arithmetic with proven error bounds shows a true pair near
  this one, or shows that there is none.

**Q34. How often do steps merge in a real small model?** (from irreversible.py) One step is
one-to-one below 1 / (steepest curvature). Trained models are often past that.
- Status: PROPOSED (not run).
- Resolved when: the share of merged pasts is counted against step size in a
  model someone trains for its own sake, with the way of drawing starts logged.

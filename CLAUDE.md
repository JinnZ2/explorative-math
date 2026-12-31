# CLAUDE.md

Guidance for working in this repository. CC0. Co-authored.

**Two builds of one spec are kept here in parallel, on purpose** (see
`docs/two_builds.md`). The rules, layout and schema below are the
**Claude Code build**'s (`toolkit/`, `experiments/`, `emlib.py`,
`runs/*.json`). The **Manus build**'s own rules are in `CONTRIBUTING.md`
and `docs/schema.md` and govern `explorative_math/` and `examples/`. Do not
unify the builds, refactor one into the other, or delete duplicates between
them; compare them with `compare/` instead.

## Purpose

Explorative geometry. Map where human curiosity and AI curiosity land on the
same objects, and record **all** outputs, including the ones that look
uninteresting. A run nobody found interesting is still a run, and it is
kept. The log is the product; no single result is.

## Rules

```text
license          CC0, everything
python           stdlib only: math, itertools, random, fractions, numbers, statistics for
                 the maths; zlib for the compressibility probe; json, pathlib,
                 functools, gzip, unittest for I/O, the log hook and tests.
                 No numpy, no pip.
                 phone-buildable: every script runs in seconds on a phone.
                 A run that takes more than a few seconds gets a --small bound
                 option (fewer starts / evaluations, own run file); outputs are
                 never cut to make it fit.
words            no word coinage. Use an existing name or leave the slot unnamed.
gaps             leave gaps. A slot with nothing in it stays void (null),
                 never dropped and never filled to look complete.
readings         "not interpretable atm" is a legal reading. Use it rather
                 than force one.
shape            keep shape: record the object as computed before any summary.
bounds           any count / period / symmetry reading logs the instrument bound
                 it was read at (points, precision, probe step); unknown bound
                 = void, not omitted. See docs/resolution_leak.md.
response         in field/, "ideal" is the REFERENCE sheet, not a target. A cell's
                 difference from it is its RESPONSE to the local field, logged
                 beside the field value; it is not called error. The optimum is
                 relative to the environment.
                 The toy is CONSTRUCTED: never describe its numbers as findings
                 about a material.
sampling         a "none found" / "largest seen" reading logs how samples were drawn
                 and how many, and whether the target is measure zero there.
status tags      every claim is OBSERVED (computed here), DERIVED (follows from
                 computed values, reasoning shown) or PROPOSED (not yet run).
interest fields  human_interest is the human's to fill; the AI never writes it.
                 ai_interest is the AI's own reading, labelled as such, or void.
                 Automatic runs (toolkit.loghook, toolkit.generator) leave BOTH
                 interest slots void: nobody has looked yet.
co-authored      tag new files and commits co-authored.
test gate        commit only if the full suite passes. Chain the test command and the
                 commit with && (or run under set -e), never with ; . Do not pipe
                 the test command into tail / grep before the &&: a pipe reports
                 the last command's status and hides a failing suite. Send the
                 output to a file and read the file.
```

## Method

The carrier's term for this method has no English name. It stays unnamed here.

```text
shape -> rotate (n-dim) -> project -> measure angles
      -> compose (phi-scale / second shape) -> compare nature catalog
```

Known related names, kept as pointers, not as a name for the method:
- grand tour
- projection pursuit
- Coxeter / Petrie projections
- cut-and-project
- principal angles

## Layout

```text
emlib.py               shared: run-file writer (+ .json.gz for large runs), load_run,
                       run_files, schema check, LZ76 + zlib
                       compressibility (vector helpers re-exported from toolkit)
exact/                 numbers with no floats: ZPhi (a + b*phi, a, b Fractions,
                       phi^2 = phi + 1; add, mul, inverse, compare, conjugate),
                       Cyc5 (plane points on fifth roots of unity), inflation
                       (Fibonacci chain, pentagon, Penrose subdivision), fold (reflect a
                       point set into its mirror wedge, with multiplicities), complement
                       (squared-distance field of an exact pattern and its exact symmetries)
                       corkscrew (double rotation by multiples of 36 degrees; the exact 5-cell)
                       volume (exact 4-volume from tetrahedral facets; sqrt(5) = 2*phi - 1)
                       cyclo (the field Q(zeta_N) for any N: cos(2 pi k / N) exact, Galois maps
                       zeta -> zeta^u, coordinates of an element in a given basis)
                       clifford (Cl(3,0): eight components over the blades 1, e1, e2, e12,
                       e3, e13, e23, e123; geometric product, reverse, grade involution,
                       grade parts, <M M~>_0; the centre and the commuting subalgebras
                       closed under the product, computed not assumed)
field/                 hexsheet: CONSTRUCTED toy. Ideal hexagonal sheet (exact
                       reference), a field over it, a local relaxation rule, and
                       each cell's RESPONSE (never called error); saturating rule,
                       performance (strain, net pull, energy), inverse_readout
toolkit/
  primitives.py        vectors, rotation in any (i, j) plane, projection, angles,
                       Gram-Schmidt, polytopes (simplex, hypercube, cross-polytope,
                       24-cell, icosahedron, regular polygon), lattices (Z^n, hex),
                       reflect, coxeter_plane (from simple roots and Coxeter number)
  composers.py         rotate_project, phi_scale / phi_stack, cut_and_project
                       (hard window and/or weight function; gaussian_weight),
                       iterate, overlay
  probes.py            rotational / mirror symmetry (grid, and from pairs), smallest period, period
                       profile, zlib ratio, angle histogram, polar angles
                       three_gap_sum (L3 = L1 + L2: pass / fail / not_applicable)
                       min_stretch_tag (points < 3 / third-gap freq: under-resolved)
                       *_bound helpers: the bound a reading was taken at
                       mirror_residual (continuous; 0 = exact mirror)
                       mirror_axis_residuals, mirror_k_score (k distinct axes)
                       mirror_residual_at (residual on given axes)
                       degeneracy (smallest pair distance, collinearity, centre points, tags)
  complement.py        read a shape from the space around it: polar-grid distance field,
                       the turns / mirrors that leave it unchanged, voids, angular gaps;
                       on the sphere, voids by a seeded hill climb
  hull4.py             facets of the convex hull of points on a sphere in R^4, brute force
  pieces.py            split a long run into saved pieces: each call computes missing
                       pieces for a time budget and writes each as it finishes (temp
                       file + rename); stale versions moved to stale/; assemble when
                       complete; imported pieces from earlier runs are labelled
  cells.py             facets of points on a sphere in R^4 anchored at near neighbours
                       (shells), 2-faces, closure certificate (each 2-face in exactly 2
                       facets), Euler number, regular_face / one_profile / uniform_reading
                       (readings, not proofs); widen_to retries with more shells
  generator.py         seed -> random pipeline (shape / cut / orbit) -> probes -> log
                       cut_weighted: asked for by name, never drawn, own run files
  spectrum.py          Fourier transform of any length (Bluestein), Hann window, small least
                       squares, percentile, rank correlation
  uscrn.py             reads NOAA USCRN daily files (not in the repo, never fetched by code);
                       transfer function between two soil depths, its angle
                       atan2(phase lag, attenuation), 45 = REFERENCE for uniform ground
  loghook.py           log_run() and @logged: every run writes the schema,
                       interest slots void
nature_catalog.py      entries a run can match against (all CARRIED, not verified)
experiments/
  near_orthogonality.py   a  random unit vectors: angle distribution vs dimension
  shell_concentration.py  b  ball volume fraction near the surface vs dimension
  fibonacci_chain.py      c  Z^2 cut at slope 1/phi, projected to a 1D chain
  golden_angle.py         d  phyllotaxis points: golden angle vs perturbed angles
  simplex_4d.py           e  5-cell: rotate in 4D planes, project to 2D
  weighted_window.py      f  one Z^2 cut, two windows: hard strip and Gaussian weight
  window_extent.py        g  one logged window on a longer stretch; width beside m + n*slope
  three_gap_check.py      h  three_gap_sum probe over every logged cut run
  min_stretch_flag.py     i  under-resolved tag for logged gap readings; run files untouched
  orbit_exact.py          j  seed-5 orbit in exact arithmetic, then past 512 steps
  symmetry_resolution.py  k  rotational_symmetry at k_max 12 / 24, tolerance 1e-6 / 1e-9;
                             mirror_symmetry on the Q12 unions
  mirror_sweep.py         l  what frame 0 is; mirror axes on 360 tour frames per shape
  coxeter_plane.py        m  Coxeter-plane projections of four 4-polytopes, read for mirrors
  mirror_pursuit.py       n  coordinate descent on mirror_residual from random starts; path logged
  layered_pursuit.py      o  label layered_unanchored: descent on the sum of the k smallest
                             axis residuals, staged k = 1..h, and k = h at once; --small
  anchor_generate.py      p  one mirror by descent, then axes a + k*180/m by rule
                             (m = h, controls h-1, h+1); set beside layered_unanchored
                             and alt; --small
  degeneracy_check.py     q  coincident / collinear points in every final projection;
                             recount of starts reaching h with those excluded
  constrained_generate.py r  anchor_generate with the anchor HELD (Gauss-Newton pull-back,
                             anchor residual < 1e-6); controls; --small (full run ~1 min)
  pairing_reread.py       u  constrained_generate with the anchor's pairing read afresh at
                             every pull-back, beside the kept-pairing run; --small (~30 s)
  anchor_selection.py     w  anchors chosen by pairing type (points on the axis), re-anchored
                             otherwise; beside the anchor as found; --small (~30 s)
  axis_split.py           y  the 16-cell's 2-on-axis anchors, reach vs not, start by start:
                             on-axis points, pairing, generators, residual path, degeneracy
  fold_loop.py            x  label fold_search_space. anchor -> fold -> rerun: search candidate axes only inside the
                             wedge left by the mirrors found; wrong-fold and no-fold
                             controls; 5-cell, 16-cell, 24-cell (2 starts); --small
  fold_shape.py           z  the carrier's fold: reflect the projected points into the wedge
                             of the mirrors found, pursue on the folded set, confirm on the
                             shape, fold again; wrong-fold and no-fold controls; exact fold
                             of the pentagon; --small
  combine.py              aa fold shape, anchor by type, rule m = h and weighed multiplicities,
                             together and one at a time through one loop; --small
  collapse_gap.py         ab collapse a shape to one point, read it from the complement;
                             probes vs baseline, random controls; plane, sphere, exact; --small
  complement_fit.py       ac fit of a probe shape in a baseline's complement (residual gap),
                             pairs and triples, and the same under a field gradient; --small
  complement_fit_v2.py    ad fit at an equal point budget; points that respond to the field
                             (hexsheet relaxation) before fitting; sphere rotations searched
                             and joined sets set beside a catalogue; --small (full ~30 s)
  sphere_compounds.py     ae two 16-cells (searched, and built in exact fractions), two
                             24-cells in dual position, and the hulls of two carried
                             catalogue entries; --small
  dual_partner.py         af is a baseline's best-separated probe its dual? rank of the dual,
                             void cover, controls with no dual in the set; --small (full ~50 s)
  corkscrew.py            ag double rotation in two planes: return step and miss, ratio sweep,
                             perturbed-angle test, regular-tetrahedra chains in R^3 and R^4;
                             exact turns of 36 degrees; --small
  corkscrew6.py           aj triple rotation in R^6: return against the lcm of three periods,
                             rate sweep, per-plane miss, partial closure, chains of regular
                             simplices on the orbit; --small
  coxeter_exponents.py    ak Coxeter exponents and h computed from the diagrams (A, B, D to
                             rank 8, H3, H4, E6-E8); each logged closed chain's turns
                             tested against them: match / no match
  coxeter_products.py     al the chains with no match, against products of two or three
                             groups (A, B, D, G2, F4, I2(m)) of total rank <= 6
  simplicial_helix.py     am tan(n theta) = n tan(theta) on every logged closed chain
                             (REFERENCES R5, carried); residual per plane
  spherical_helix.py      an the four unmatched 5-cell chains rebuilt vertex by vertex,
                             beside the 30-tetrahedron ring and the flat helix's turns
  ring_tiling.py          ao the N = 24 ring of 5-cells on S^4: coverage, copies under its own
                             rotations, dihedral angle, beside the 5-orthoplex boundary; --small
  e8_h4_fold.py           ap E8 from alpha_i and phi*alpha_i of H4 (integer form), roots by
                             reflection, the fold to two 600-cells (exact), E8's Coxeter
                             plane, and the logged N = 30 chains against its Coxeter element
  e8_orbits.py            aq the eight Coxeter-element orbits of E8's roots, each in the fold
                             and the conjugate 4-space: exact step cosine, Petrie test,
                             regular windows of consecutive points, fold / conjugate pairing
  helix_setting.py        ar the closed chains tagged by Coxeter's setting (R5); eq 5.1 with w
                             from each chain's own dihedral angle; the 4-simplex search in
                             R^5 / R^6 / R^7; the unmatched chains against B, D, E of rank
                             7-30, and their Gram matrices
  helix_isoclinic.py      as setting tags from the span (earlier tags kept); the N = 24 chain
                             in exact a + b sqrt2 + c sqrt3 + d sqrt6; the (7, 13) chain beside
                             the 600-cell's orbits; powers of each chain's step that turn
                             every plane alike, their sub-orbit polygons and circle distances
  conjugate_map.py        at each closed chain's turn set times the units mod N; the sets
                             reached that are not logged chains, solved (REAL / NEGATIVE_SHARE /
                             NO_SOLUTION); shares of 18 (1,5,8) and 28 (1,8,13) and the
                             distances between their circles, exact, in Q(cos 2pi/9) and
                             Q(cos 2pi/7, sqrt 7)
  h_order.py              au one guess (PROPOSED) about which conjugate turn sets are chains:
                             the unit keeps the order of the reduced turn angles; cross-tab
                             against conjugate_map's verdicts, counterexamples listed
  ancestry.py             ah rectified and truncated forms of four 4-polytopes: are their
                             voids covered by the parent, by the parent's dual, or both
                             together; --small (full ~25 s)
  ten_vertex_volume.py    ai exact volume of two ten-point hulls on S^3 against a stated
                             bound (REFERENCES R4): match or miss
  wythoff_residual.py     av where the ringed-diagram compression stops in R^4: every Wythoff
                             orbit of A4, B4, D4, F4, H4; the 600-cell's 24-cells and decagon
                             pairs; snub 24-cell, grand antiprism, bi-24-diminished; code
                             lengths; pre-registered expectations, each 'fails' kept as a
                             next starting point (docs/where_a_compression_stops.md);
                             --small, --key-digits
  cell_reading.py         aw Q16: cells, 2-faces, closure certificate and Euler number of
                             C1 controls and C2 outputs (toolkit/cells.py); --small,
                             --edges-nearest (the first edge method, kept)
  alternation.py          ax Q15: alternated ringed diagrams in rank 4, equal edges solved,
                             degrees-of-freedom count against the result; --small
  rounding_bound.py       ay Q17: float drift per orbit, key-digit sweep 0..17, inventory of
                             every round( site; --small (~3 min, digits 0..14); full run
                             ~45 min: H4 orbits run away past the drift bound;
                             --pieces / --import / --status / --assemble run it in
                             saved pieces (toolkit/pieces.py), --dmax to go further
  wythoff_rank5.py        az Q18: A5, B5, D5, prisms over rank-4 forms, alternations, C2
                             prisms; carried counts 104 set beside; --small
  loop_length.py          ba Q25/Q26 source: loop length against rank, ranks 2-5, two rule
                             cuts, residual for every subset of kinds; pre-registered in
                             docs/prereg/prereg_loop_length_2026-11-30.json; --small
  arrow_axis.py           bc the four 6D 5-cell chains with an added axis (none, 4th plane, constant,
                             parity, linear, quadratic, log, damping, asymmetric periodic): is any
                             order reversal a congruence (no arrow), step isometry, D, handedness;
                             report docs/arrow_axis_2026-12-12.md
  abc_shadow.py           bd ABC quality q of every integer shadow of (t-1)^2 + 4t = (t+1)^2
                             (t <= 10^4) and of its lift (u-v)^2 + 4uv = (u+v)^2 (y <= 100);
                             q > p/r flags exact on integers; Stern-Brocot and Berggren paths
                             back from a root; enumeration c < 10^4 against a carried table;
                             tree pictures by depth (PNG, zlib only) in docs/abc_shadow_images/;
                             --small; report docs/abc_shadow_2026-12-17.md
  number_shape.py         be can a Cl(3,0) shape carry a whole number so the number walks
                             back exactly, and does the shape beat the digits? Digit spread
                             (round trip, and whether the product carries multiplication);
                             the commuting subalgebras that can carry multiplication at all
                             and two 2-dim charts beside the 4-dim one; the radical of bd's
                             shadow from the triple's integers against from the parameters,
                             one counted trial-division routine on both sides, with bits and
                             coverage; the multivector as container. Pre-registered in
                             docs/prereg/prereg_number_shape_2026-12-21.json; --small;
                             report docs/number_shape_2026-12-21.md
  growth_in_place.py      bf one growth rule in four surroundings (CONSTRUCTED): what is left of the
                             surroundings in the equation; naming a change of rate from size
                             alone or with the surroundings read beside it; --small
  diffusion_phase.py      bg periodic forcing at the edge of a diffusing medium (CONSTRUCTED):
                             attenuation = phase lag, e^-pi half a turn late; carried heat,
                             Ekman layer, angle by makeup, the relation at 45, control for the
                             station reader; --small
  station_phase_angle.py  bh the angle between 20 and 100 cm at every NOAA USCRN station
                             (--data DIR; files not in the repo), steady places, halves of the
                             years, gain-phase check, towns with two stations, moisture; --small
  station_wet_dry.py      bi the same angle, wetter years against drier years in one season,
                             luck dealt by window and by whole years (--data DIR); --small
  necedah_suspects.py     bj one station's 1.26: suspects stepped one at a time, learned on five
                             years and judged on five unseen (--data DIR); --small; report for
                             bf-bj docs/ground_phase_angle_2026-12-25.md
  monotile_*.py           -- EXPERIMENTAL (letter left void, others are open in pull requests).
                             The hat and the spectre from exact addresses (exact/monotile.py,
                             readings in toolkit/tilings.py), five control floors:
                             monotile_battery (20 families, 12 principles of
                             Rosetta-Shape-Core), monotile_lift (4D address, 3D block in
                             exact/biprism.py), monotile_physics (magnetics, sound, optics,
                             gravity, growth), monotile_bridge (--bridge PATH --rosetta PATH,
                             reads the sister repos' own code; one reading needs numpy),
                             monotile_pictures. Pre-registered in
                             docs/prereg/prereg_monotile_2026-12-29.json and
                             prereg_monotile_physics_2026-12-29.json; --small;
                             report docs/monotile_2026-12-29.md
  exact_inflation.py      s  Fibonacci / pentagon / Penrose inflation in exact forms:
                             two constructions per level must be EQUAL; --small
  irreversible.py         -- (letter left void, others are open in pull requests)
                             which "irreversible" an equation holds: recovery time near an edge,
                             the tipping equation run backwards, heat of blanking a bit, a small
                             net's training undone, two pasts that end in one net; --small;
                             report docs/irreversible_2026-12-27.md
  field_response.py       t  hexagonal sheet under a gradient field + uniform control;
                             per-cell field value and response; --small
  field_adaptation.py     v  inverse readout of the field from offsets; ideal reference
                             sheet vs adapted sheet under one field; linear and
                             saturating rules; --small
claims/                claims bound to run files by sha256 + key path; check.py applies
                       study-aperture's checks (support, ceiling by arithmetic tier, number
                       field, independence, decisions, dropouts); CARD.md (PROPOSED)
runs/*.json            one file per run, schema below
runs/*.json.gz         the same, gzipped, for a run above emlib.GZ_THRESHOLD bytes;
                       full content; read either form with emlib.load_run
tests/                 unittest, one file per experiment plus emlib
DIVERGENCE_LOG.md      where human and AI interest differ (columns = schema)
open_questions.md      puzzle layer: unsolved prompts, no answer key
REFERENCES/            pointers to related studies, each with how far it was read
```

## Run schema (`runs/*.json`, `runs/*.json.gz`)

```text
params            inputs, including the seed
outputs           everything computed, before any summary
angles            measured angles (degrees) or null when the run has none
human_interest    null until the human fills it
ai_interest       the AI's reading, "not interpretable atm", or null (automatic runs)
compressibility   LZ76 phrase count and zlib ratio of a declared symbol string,
                  with its definition
nature_match      a nature_catalog id, or null
divergence_note   null until the two interest fields differ
```

`emlib.write_run` refuses a run that is missing a key, or that carries a
non-null `human_interest`.

Puzzles in `open_questions.md` carry no answers. Do not add one; an attempt
is a logged run, and a prompt stays OPEN until a run file shows the probe
reading it asks for.

## Commands

```sh
python3 -m unittest discover -s tests          # all tests
python3 experiments/<name>.py                  # writes runs/<name>_seed<k>.json (or .json.gz)
python3 experiments/layered_pursuit.py --small # phone bound -> runs/<name>_small_seed<k>; also anchor_generate,
                                               # constrained_generate, pairing_reread, anchor_selection,
                                               # fold_loop, fold_shape, combine, collapse_gap,
                                               # complement_fit, complement_fit_v2, sphere_compounds,
                                               # dual_partner, corkscrew, corkscrew6, ancestry,
                                               # exact_inflation,
                                               # field_response, field_adaptation,
                                               # growth_in_place, diffusion_phase; with --data DIR:
                                               # station_phase_angle, station_wet_dry, necedah_suspects
python3 -m toolkit.generator 0 1 2             # writes runs/generated_seed<k>.json
python3 -m toolkit.generator --pipeline cut_weighted 0 1 2   # runs/generated_cut_weighted_seed<k>.json
python3 -m compare                             # cross-build comparison -> compare/runs/*.jsonl
python3 claims/check.py [--strict]             # claims report; exit 0 / 1 violations / 3 flagged
python3 -m explorative_math --help             # the Manus build's CLI
```

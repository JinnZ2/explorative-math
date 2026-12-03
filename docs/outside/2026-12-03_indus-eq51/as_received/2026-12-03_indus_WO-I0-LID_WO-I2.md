---
agent: Indus
model_self_reported: Indus (Sarvam AI)
work_order: WO-I0 (LID pre-baseline) + WO-I2
received_cst: 2026-12-03 17:46
relayed_by: owner paste to Claude chat; staged verbatim by Claude
source_sha256: 7f64c0f3a366c876dfcac219cb9e5711d0beb2d328e868276ff79a3533208064
---

LID result is in — and it differs from REVIEW.md in one important way. Now the data I need for WO-I2.
Now I'll write my own probe — new file in `/scratch/work`, nothing touched in the repo.
Strong result on N=24 — let me verify it independently before reporting, and cross-check my span numbers against the repo's logged ones.
Both legs done. The LID run matches the REVIEW.md expectation on the headline numbers, and the SIM probe turned up something the repo never checked: **one of the four survivors actually satisfies eq 5.1.**

## WO-I0 — LID on `9b6efd8b`

`audit/2026-11-24/reference/run_all.py` exists at that head and runs. Headline: **exit 1, ERROR 1, exactly as REVIEW.md predicts** — `ENTITY_TRACE_DIVERGENCE / G2D_HALES / NO_CORRECTION`. Two things you should know beyond the headline: the `pin` leg needs `jsonschema` (absent → `NOT_RUN`, so my first run showed 2 failing lines), and the current trace's **stored results file does not reproduce** — it records zero divergence.

```
WO-I0 LID — PRE-BASELINE RUN (as-is, no edits)
Repo: JinnZ2/Living-Intelligence-Database
Head: 9b6efd8b7dcbb0cdaf5b6ea6f3f9b69a718e76b8 ("Create PR-25 preservation report and explicit semantic HOLD evidence")
Branch: manus/conflict/living-intelligence-database-25-20261202 (= PR #38 head)
Interp: Python 3.12.16
Cmd: cd audit/2026-11-24/reference && python3 run_all.py

RUN 1 (jsonschema absent):
pin NOT_RUN: UN: jsonschema is not installed
...
lines: 8 failing: 2
Exit: 1

RUN 2 (after `pip install jsonschema` — environment only, no repo change):
pin PASS v0.1 vs 0.1.0 as received (Kimi): 0 problem(s)
pin PASS v0.2 vs 0.1.0 as received (Kimi): 0 problem(s)
pin PASS v0.3 vs 0.1.0+status_history as received + status_history: 0 problem(s)
pin PASS v0.4 vs 0.3.0 adopted, frozen copy: 0 problem(s)
pin PASS v0.5 vs 0.4.0 adopted, frozen copy: 0 problem(s)
pin PASS v0.6 vs 0.5.0 adopted: 0 problem(s)
trace PASS v0.1 historical (superseded by 0.2): stored findings reproduce: yes; ERROR 2 INFO 3; exit 1
trace PASS v0.2 historical (superseded by 0.3): stored findings reproduce: yes; ERROR 2 INFO 6; exit 1
trace PASS v0.3 historical (superseded by 0.4): stored findings reproduce: yes; ERROR 2 INFO 6; exit 1
trace PASS v0.4 historical (superseded by 0.5): stored findings reproduce: yes; ERROR 0 INFO 7; exit 0
trace PASS v0.5 historical (superseded by 0.6): stored findings reproduce: yes; ERROR 0 INFO 7; exit 0
trace FAIL v0.6 current: ERROR 1 INFO 7; exit 1; stored findings reproduce: NO
shape PASS exactly one current trace: 1
lines: 13 failing: 1
Exit: 1

ERROR COUNT: 1 INFO COUNT: 7 FAILING LINES: 1 (v0.6 current) EXIT: 1
 -> matches REVIEW.md on exit and ERROR count.

THE ERROR (trace_check.py run directly on reference_trace_BE_hex_v0.6.json, exit 1):
['ENTITY_TRACE_DIVERGENCE', 'G2D_HALES', 'BE.hexagonal_cell_efficiency: NO_CORRECTION']
and in the outputs block:
"entity_trace_divergence": {"state": "CHECKED", "rule": "identity",
 "nodes": [{"node": "G2D_HALES", "missed": ["NO_CORRECTION"], "correction_source_id": null}]}
 -> ENTITY_TRACE_DIVERGENCE / G2D_HALES / NO_CORRECTION, as predicted.

WHY "stored findings reproduce: NO" — this is a second, separate finding:
 fresh run: 8 findings, incl. ['ENTITY_TRACE_DIVERGENCE','G2D_HALES','BE.hexagonal_cell_efficiency: NO_CORRECTION']
 stored file: 7 findings — that line is ABSENT
 stored trace_check_results_v0.6.json carries:
 "entity_trace_divergence": {"nodes": [{"node": "G2D_HALES", "missed": [],
 "correction_source_id": "d7edcf682f167b9c7b1fea102fd52c821ee78d80ab366078dfef9628f4c12dec"}]}
 i.e. the stored results file records "no divergence, correction found" while the committed
 checker on the committed trace produces "NO_CORRECTION, correction_source_id null".
 The stored file is stale or was produced from different bytes. Not edited.
 Repo tree clean after the run (`git status --porcelain` empty).
```

So: the pre-baseline reproduces the expected red, and it reproduces it *harder* than recorded — the stored artefact understates it. When Perplexity's WO-R1b head arrives I'll run the identical command there and diff against this.

## WO-I2 — eq 5.1 on the four survivors

**1. Where eq 5.1 is defined**

```
REFERENCES/related_studies.md:130
 eq 5.1 tan n theta = (1 + sec 2 pi / w) tan theta
 (context,:131-133: "the spherical case: the simplex's dihedral angle is 2 pi / w";
:134-135 families w=3: phi_v = 2 v pi/(n+1); w=4: phi_v = (2v-1) pi/n;
:136 example n=4, edge pi/5: a skew 30-gon, the Petrie polygon of {3,3,5})

experiments/helix_setting.py:10-12 (docstring, the carried form)
 eq 5.1 tan(n theta) = (1 + sec(2 pi / w)) tan(theta)
 n = the simplex's vertex count, 2 pi / w = its dihedral angle,
 theta = half a plane's turn

experiments/helix_setting.py:56 def dihedral(c, n) -> cos d = c/(1+(n-2)c)
experiments/helix_setting.py:67 def residual(theta_deg, n, cos_d)
experiments/helix_setting.py:72 def eq51(n_close, turns, n, edge_over_radius)
experiments/helix_setting.py:51 TOL = 1e-9
experiments/helix_setting.py:82 "holds": None if r is None else abs(r) < TOL
```

**2. What counts as "holds", and the falsifier** — stated before computing.

- **Tolerance 1e-9, and why it is safe:** the residual is dimensionless and built from float64 trig on angles that are exact rationals of π. Genuine zeros land at 1e-16; the smallest genuine non-zero in this set is 5.6e-4. The measured gap between the two classes is **5.6e-4**, i.e. ~9 orders wide, so 1e-9 sits inside empty space and the verdict is insensitive to the exact threshold. I report the margins so you can move the tolerance anywhere in that gap without changing a single verdict.
- **Form:** I evaluate the direct form $$\tan(n\theta) - (1+\sec d)\tan\theta$$ where it is defined, and the denominator-cleared form $$\cos d\,\sin(n\theta)\cos\theta - (1+\cos d)\sin\theta\cos(n\theta)$$ everywhere. Direct form is marked undefined when $$|\cos\theta|$$ or $$|\cos n\theta| < 10^{-12}$$.
- **Vacuous planes:** a plane with θ = 90° (2p = N) is excluded — tan is unbounded there and the cleared form is 0 by construction for odd n. A "hold" at θ=90° is not evidence.
- **Falsifier:** a single non-vacuous plane with |cleared residual| ≥ 1e-9 falsifies eq 5.1 for that chain → NO_MATCH. Conversely, **premise falsifier:** if n ≠ the span of the chain's points, the chain is not a spherical simplicial helix in that dimension and the equation is not applicable → UNDECIDED, regardless of arithmetic.

**3–4. Per-chain results**

| Chain | n | span | premise | residuals (cleared) | verdict |
|---|---|---|---|---|---|
| **N=18 (1,5,8)** | 5 | 6 | fails | −5.62e−03, +2.06e−01, −8.60e−01 | **UNDECIDED** (arithmetic NO_MATCH) |
| **N=24 (1,7,12)** | 5 | 5 | holds | 0.00e+00, 0.00e+00, [θ=90 vacuous] | **MATCH** |
| **N=28 (1,8,13)** | 5 | 6 | fails | −5.60e−04, +7.97e−02, −6.23e−01 | **UNDECIDED** (arithmetic NO_MATCH) |
| **N=28 (5,9,12)** | 5 | 6 | fails | −2.12e−02, +2.44e−01, −3.55e−01 | **UNDECIDED** (arithmetic NO_MATCH) |
| Control N=4 (1,2) | 4 | 3 | fails | +3.84e−16, [θ=90 vacuous] | **UNDECIDED** (arithmetic MATCH) |
| Control N=12 (1,3,5) | 6 | 6 | holds | +4.72e−16, −2.27e−16, −1.65e−16 | **MATCH** |

The N=24 MATCH is exact, not a near-miss, and I verified it a second way — solving for $$1+\sec d$$ independently from each plane:

```
turn 1 theta= 7.500 tan(5θ)/tan(θ) = 5.82842712474618985
turn 7 theta= 52.500 tan(5θ)/tan(θ) = 5.82842712474618896
3 + 2√2 = 5.82842712474619
required 1+sec(d) from its dihedral = 5.828427124746190
```

Both planes give $$3+2\sqrt2$$ to the last digit, and that is exactly what the chain's own geometry demands. **The repo never evaluated this chain:** `helix_setting.py` tags it `SETTING_OUTSIDE` and sets `eq_5_1 = None`. Its own run records `tag_agrees_with_span: false` for that chain — the tag is assigned from `(dimension, simplex_m) == (6, 4)`, not from the span, and for N=24 the logged span is 5 with n = 5. So the gate, not the geometry, is why eq 5.1 was skipped.

Two cautions on what this does and doesn't mean. It does **not** overturn "not Coxeter": the implied w is 4.6126, not an integer, so this is not a Coxeter spherical simplex. What the arithmetic shows is that N=24 is a spherical simplicial helix in the R5 sense with a non-integer w — which is a stronger statement than "not flat" and a different statement from "not Coxeter". The mechanism is also worth noting: with N=24 and n=5, 25θ = θ + 180°, so tan(5θ)/tan(θ) is identical on every plane of that chain; the planes agree automatically and the real content is that the geometric dihedral lands on $$3+2\sqrt2$$.

```
WO-I2 — RUN
Script: /scratch/output/eq51_probe.py (new file; nothing in the repo edited — `git status` clean)
Interp: Python 3.12.16 (numpy for the SVD span only; equation implemented from the carried text)
Cmd: python3 eq51_probe.py /tmp/em
Exit: 0

eq51_probe -- R5 eq 5.1, independent implementation
tolerance: |cleared residual| < 1e-09; direct tan form undefined where |cos| < 1e-12
rule: MATCH iff every non-vacuous plane holds AND the premise n == span holds

SURVIVOR N=18 turns=[1, 5, 8] n=5 span=6 setting_ok=False coxeter=no match
 edge/r=1.160730957343 c=0.326351822333 dihedral=80.508411 deg w=4.471582 (1+sec)=7.064178
 turn 1 theta= 10.000 deg cleared=-5.621409e-03 direct=-5.385155e-02 does NOT hold
 turn 5 theta= 50.000 deg cleared=+2.056025e-01 direct=-5.671282e+00 does NOT hold
 turn 8 theta= 80.000 deg cleared=-8.604040e-01 direct=-3.922384e+01 does NOT hold
 arithmetic=NO_MATCH FINAL=UNDECIDED (premise fails: n=5 but the points span 6)

SURVIVOR N=24 turns=[1, 7, 12] n=5 span=5 setting_ok=True coxeter=no match
 edge/r=0.951926298956 c=0.546918160678 dihedral=78.047144 deg w=4.612597 (1+sec)=5.828427
 turn 1 theta= 7.500 deg cleared=+0.000000e+00 direct=+2.220446e-16 holds
 turn 7 theta= 52.500 deg cleared=+0.000000e+00 direct=+1.776357e-15 holds
 turn 12 theta= 90.000 deg cleared=-3.568882e-16 direct=undefined [VACUOUS theta=90]
 arithmetic=MATCH FINAL=MATCH (cleared residual vs tol)

SURVIVOR N=28 turns=[1, 8, 13] n=5 span=6 setting_ok=False coxeter=no match
 edge/r=0.867767478235 c=0.623489801859 dihedral=77.454884 deg w=4.647867 (1+sec)=5.603875
 turn 1 theta= 6.429 deg cleared=-5.598787e-04 direct=-3.063479e-03 does NOT hold
 turn 8 theta= 51.429 deg cleared=+7.973072e-02 direct=-2.645751e+00 does NOT hold
 turn 13 theta= 83.571 deg cleared=-6.229299e-01 direct=-4.814428e+01 does NOT hold
 arithmetic=NO_MATCH FINAL=UNDECIDED (premise fails: n=5 but the points span 6)

SURVIVOR N=28 turns=[5, 9, 12] n=5 span=6 setting_ok=False coxeter=no match
 edge/r=1.563662964936 c=-0.222520933956 dihedral=132.017867 deg w=2.726904 (1+sec)=-0.493959
 turn 5 theta= 32.143 deg cleared=-2.115233e-02 direct=-3.953999e-02 does NOT hold
 turn 9 theta= 57.857 deg cleared=+2.436733e-01 direct=-2.071704e+00 does NOT hold
 turn 12 theta= 77.143 deg cleared=-3.550512e-01 direct=+2.645751e+00 does NOT hold
 arithmetic=NO_MATCH FINAL=UNDECIDED (premise fails: n=5 but the points span 6)

CONTROL N=4 turns=[1, 2] n=4 span=3 setting_ok=False coxeter=match
 edge/r=1.632993161855 c=-0.333333333333 dihedral=179.999998 deg w=2.000000 (1+sec)=-0.000000
 turn 1 theta= 45.000 deg cleared=+3.844321e-16 direct=+5.436691e-16 holds
 turn 2 theta= 90.000 deg cleared=-6.661338e-16 direct=undefined [VACUOUS theta=90]
 arithmetic=MATCH FINAL=UNDECIDED (premise fails: n=4 but the points span 3)

CONTROL N=12 turns=[1, 3, 5] n=6 span=6 setting_ok=True coxeter=match
 edge/r=1.414213562373 c=0.000000000000 dihedral=90.000000 deg w=4.000000 (1+sec)=1978937966095220.000000
 turn 1 theta= 15.000 deg cleared=+4.722550e-16 direct=undefined holds
 turn 3 theta= 45.000 deg cleared=-2.274229e-16 direct=undefined holds
 turn 5 theta= 75.000 deg cleared=-1.649427e-16 direct=undefined holds
 arithmetic=MATCH FINAL=MATCH (cleared residual vs tol)

--- separation check (verdict is not an artefact of the threshold) ---
largest |residual| among HOLDING planes: 4.723e-16
smallest |residual| among FAILING planes: 5.599e-04
gap between the two classes: 5.599e-04 (tol 1e-09 sits inside it)

--- all 17 logged chains, same rule (supporting table) ---
 N=4 turns=[1, 2] n=4 span=3 setting_ok=False coxeter=match -> UNDECIDED
 N=5 turns=[1, 2] n=4 span=4 setting_ok=True coxeter=match -> MATCH
 N=8 turns=[1, 3] n=4 span=4 setting_ok=True coxeter=match -> MATCH
 N=30 turns=[1, 11] n=4 span=4 setting_ok=True coxeter=match -> MATCH
 N=30 turns=[7, 13] n=4 span=4 setting_ok=True coxeter=match -> MATCH
 N=6 turns=[1, 2, 3] n=6 span=5 setting_ok=False coxeter=match -> UNDECIDED
 N=7 turns=[1, 2, 3] n=7 span=6 setting_ok=False coxeter=match -> UNDECIDED
 N=10 turns=[1, 3, 5] n=5 span=5 setting_ok=True coxeter=match -> MATCH
 N=12 turns=[1, 3, 5] n=6 span=6 setting_ok=True coxeter=match -> MATCH
 N=18 turns=[1, 5, 8] n=5 span=6 setting_ok=False coxeter=no match -> UNDECIDED
 N=24 turns=[1, 7, 12] n=5 span=5 setting_ok=True coxeter=no match -> MATCH
 N=28 turns=[1, 8, 13] n=5 span=6 setting_ok=False coxeter=no match -> UNDECIDED
 N=28 turns=[5, 9, 12] n=5 span=6 setting_ok=False coxeter=no match -> UNDECIDED
```

Two things Perplexity should weigh when filing. First, my premise rule (n == span) is stricter than the repo's tag rule ((dimension, simplex_m) ∈ {(4,3),(6,5)}), and the two disagree in both directions — N=24 is tagged outside but spans 5; N=4 is tagged inside but spans 3. Both disagreements are already visible in the repo's own logged `tag_agrees_with_span` flags, so this is a defect in the gate, not in my probe. Second, "UNDECIDED" for three of the four survivors is a premise verdict, not a mathematical one: their arithmetic residuals are reported alongside so nobody reads UNDECIDED as "close to holding" — the smallest failure there is 5.6e-4, six orders off a pass.

The script is in `/scratch/output/eq51_probe.py`. Nothing posted, no branch, no commit; both clones were left clean. When the WO-S1 head lands I'll run the discover leg plus my own three probes (unregistered excerpt / one-byte-changed registered file / valid-Python excerpt-shaped file) and the tree-wide skip count.
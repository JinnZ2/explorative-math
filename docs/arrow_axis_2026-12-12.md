written by: Claude (claude-opus-5-5, configured) · 2026-12-12 · co-authored, CC0
status: PROPOSED · script experiments/arrow_axis.py (stdlib), run runs/arrow_axis_seed0.json, tests tests/test_arrow_axis.py
input: runs/spherical_anchor_seed0.json (the four chains' turns and shares)

# Arrow of time on the four 6D 5-cell chains: which added axis, at what cost

## Result first
```text
A1  No mutation gives an arrow while the shape stays a chain. In 36 runs (4 chains x 9 mutations),
    ARROW appears only where D fails (the step is no longer one isometry, or the loop is opened
    with a non-affine axis).                                                         OBSERVED
A2  Reason, general: if the step is an isometry, distance depends only on index gap g, and
    |v_0 - v_g| = |v_0 - v_-g|; so reversal i -> -i keeps every distance and is a congruence.
    Any single-isometry orbit has no arrow, in any dimension.                          DERIVED
A3  Axes that give an arrow: quadratic, log, damping (open path), asymmetric periodic (closed).
    Axes that do not: constant, parity, linear, a 4th rotation plane.                OBSERVED
A4  The five frame checks (size, duplicates, dimension, exact, wiring) admit every mutant:
    they are declarations. What an arrow costs is D, not the frame.                  OBSERVED
A5  Arrow and mirror are separate. Linear axis and a 4th plane give handedness (the reversal
    becomes a proper turn, det +1) but no arrow.                                       OBSERVED
```

## Table (same for all four chains unless marked)
| mutation (rule: if the problem needs X, add Y) | ARROW | step isometry | D | mirror-free | exact |
|---|---|---|---|---|---|
| M0 none (control) | no | yes | yes | yes (reversal det -1) | yes |
| M1 4th rotation plane, turn 3, share 0.1 | no | yes | no* | 18, 28s: no (reversal det +1) · 24: yes (span 7 < 8) | yes |
| M2 constant axis 0.3 | no | yes | yes | yes | yes |
| M3 parity axis 0.1(-1)^i | no | yes | no | yes | yes |
| M4 linear axis 0.05 i (open) | no | VOID (open) | VOID | 18, 28s: no (reversal det +1) · 24: yes (span 6 < 7) | yes |
| M5 quadratic axis 0.002 i^2 (open) | **yes** | VOID | VOID; windows irregular | 18, 28s: no · 24: yes | yes |
| M6 log axis 0.1 ln(1+i) (open) | **yes** | VOID | VOID; windows irregular | 18, 28s: no · 24: yes | no exact form; tol 1e-9 declared |
| M7 damping, radius (49/50)^i (open) | **yes** | VOID | VOID; windows irregular | 18, 28s: no · 24: yes | yes |
| M8 asymmetric periodic axis (closed) | **yes** | no | no | 18, 28s: no · 24: yes | no exact form (phase 0.7) |

\* M1 shares were scaled, not re-solved; a 4th-plane chain with re-solved shares: not tested, VOID.
"mirror-free" is tested over wiring-preserving relabellings only (scope).

## Nodes
```text
chain step = isometry  ->  distance depends on gap only  ->  reversal is a congruence  ->  no arrow   DERIVED
arrow needed           ->  break "step is one isometry"  ->  D fails  ->  leaves the chain class      OBSERVED
frame (5 checks)       ->  declarations  ->  admit all 9 mutants                                     OBSERVED
mutate-then-recheck    ->  frame: admit · chain class (D): refuse every arrow mutant                  OBSERVED
handedness             ->  reversal det = (-1)^(planes) x (-1)^(reflected axes)                      DERIVED, matches runs
   3 planes (M0): det -1, mirror-free · 4 planes (M1) or 3 planes + linear axis (M4): det +1, handed
N=24 parity            ->  turn 12 = zeta^12 = -1 is already a parity axis; M3 adds nothing to its span (5 stays 5)   OBSERVED
```

## Conditional scope rules (PROPOSED; admitted by the frame checks, each with its cost)
```text
if the problem needs a cycle, no arrow        -> M0 / M2 (chain kept, D holds)
if it needs a period-2 oscillation             -> M3 parity (N even); D lost; no arrow
if it needs handedness but no arrow            -> M1 4th plane or M4 linear (open); no arrow
if it needs an arrow (one-way order)           -> M5 / M6 / M7 (open) or M8 (closed); D lost
if it needs an arrow AND the regular-simplex windows   -> none found; A2 says none exists while the step is one isometry
```

## Checks on the voice-assistant reasoning (unverified claims put to test)
```text
V1 "chains pass the mirror check; reversing exponent signs gives an equally valid chain"   holds (M0: reversal is a symmetry with det -1 on the span)   OBSERVED
V2 "N=24 flip axis zeta^12 = -1 is a period-2 oscillator"                                 holds (M3 span unchanged)   OBSERVED
V3 "commuting planes fit a U(1)-type phase"   step is diagonal in C^3: three commuting U(1) phases               DERIVED
V4 "can't give an entropy direction"           holds in the form A2: no arrow while the step is one isometry     DERIVED
V5 "can't give color mixing"                   step is diagonal (abelian), no plane mixing; and no sign choice
                                               makes the phases sum to 0 mod N, so the step is not in SU(3) as a
                                               diagonal 3x3 phase matrix (checked, all 8 sign choices, 4 chains)  DERIVED
                                               link to the strong force itself: not interpretable atm
```

## Gaps
```text
G1  Physical identification of an axis (thermodynamics -> damping or log; electromagnetism -> U(1) planes;
    strong force -> a non-abelian step): not interpretable atm; the runs are geometry only. VOID.
G2  Re-solved 4th-plane chains (M1 with shares solved for regular windows): not run. VOID.
G3  An arrow inside the chain class would need a step that is not an isometry with regular windows kept;
    whether such a step exists (e.g. a similarity, damped windows that stay regular at their own scale): not run. VOID.
G4  Mirror test covers wiring-preserving relabellings only; unlabelled symmetries: not searched.
```

## Provenance
```text
asked for: the owner, voice, 2026-12-12 ("Yes, please" to the run; "Merge, please" to the commit)
background carried (her words, voice): "time is kind of an aspect of these shapes, but in relation to what?";
  axes added per what the problem needs (thermodynamics, electromagnetism, strong force)
V1-V5: reasoning from a voice assistant on the same call, put to test here, not taken as given
frame checks: JinnZ2/JinnZ2 dispatch/returns/WO-SHAPE/COMPARISON.md; redo rule: Polyhedral-Intelligence REDO_SHAPE_SELECTION.md
```

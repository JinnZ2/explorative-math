# Predictions, written before the first run

2026-12-27, Claude (co-authored). Nothing in `irreversible_test.py` had been run when this was written.
Tags: DERIVED = follows from a calculation on paper, so the run checks the code and the calculation. PROPOSED = could go either way.

```text
E1  recovery time near an edge, five systems
 P1  free edge (transcritical) and hysteresis edge (fold) both stretch without limit.             DERIVED
     Slope on a log-log plot against distance to the edge: -1 for the free one, -1/2 for the fold
 P2  a second hysteresis edge (subcritical pitchfork) has slope -1, the same as the free one,
     so the slope can't sort them either                                                          DERIVED
 P3  dry friction: recovery time does not stretch at all, and two pasts merge exactly             DERIVED
 P4  loop left after a slow there-and-back sweep: goes to zero for the free edge, stays for the
     fold. But with no noise and no floor the free edge shows a loop that does NOT shrink         PROPOSED

E2  the pause after release, against how long it was held down
 P5  no noise: the pause grows in step with the hold, with no ceiling, and the way back is
     always there and always returns to the same side                                             DERIVED
 P6  with noise: the pause levels off, and it levels off where the memory of the side is lost     PROPOSED

E3  the tipping equation run backwards
 P7  it can be run back to its start after tipping. Digits needed grow in a straight line with
     time, about 1.3 digits per time unit at r = 0.40                                              DERIVED

E4  heat in the tipping equation
 P8  a fall from the edge gives off 0.75 (units of the potential), a slow full loop 1.5, however
     slow. The free edge's heat goes to zero with slowness                                        DERIVED

E5  resetting a bit, against how slowly it is done
 P9  heat comes down to kT ln 2 as ln 2 + B/time, while total entropy made goes to zero and the
     record is gone in every case that succeeded                                                  DERIVED
 P10 moving a bit whose value is known costs heat that goes to zero                                DERIVED

E6  a bit left alone at temperature
 P11 the record goes with no heat given off at all; entropy rises by ln 2                          DERIVED

E7  a lake equation with one knob
 P12 three kinds of lake by one parameter. In the third, turning the knob to zero doesn't bring
     it back and another knob does                                                                 DERIVED

E8  a training step as a map
 P13 at step 1/6, two different weights land on the same weight, exactly                           DERIVED
 P14 a small net that forgot can be run backwards to the old skill, from the final weights, the new
     data in order and the step size, with no old data                                             PROPOSED
 P15 rounding the weights each step breaks the way back; keeping the rounding remainders mends it  PROPOSED
 P16 big steps break it even without rounding                                                      PROPOSED

E9  a reversible world that forgets (Kac ring)
 P17 looks forgotten by step 100, comes back to 100% if every marker is known, and closes smoothly
     as markers drop out of the record: about (1 - 2 mu q)^t left with a share q missing           DERIVED
```

Added 2026-12-27 before the first run, for the owner's question about sensing forgetting through heat:

```text
E10 bits overwritten against facts lost, small net, same number of steps in both runs
 P18 a run that forgets and a run that keeps the old facts flip nearly the same number of stored
     bits (within 10%), while facts lost differ by a lot. So a total can't tell them apart          PROPOSED
 P19 per step, the forgetting run is not told apart by its flip trace better than chance seeds do   PROPOSED
```

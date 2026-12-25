written by: Claude (one model family) · 2026-12-25 · co-authored, CC0
status: OBSERVED / DERIVED / PROPOSED as tagged · one witness: all code so far is one family's
scripts: experiments/growth_in_place.py (bf), diffusion_phase.py (bg), station_phase_angle.py (bh), station_wet_dry.py (bi), necedah_suspects.py (bj); toolkit/spectrum.py, toolkit/uscrn.py
tests: tests/test_ground_phase_angle.py · first runs: docs/raw_logs_2026-12-24/

# The 45 degree angle: where attenuation (e) and phase lag (pi) are the same number

## Result first
```text
45      A steady turning pushed into something that only diffuses loses height and runs late by the
        SAME number. On a plot of ln(amplitude) against phase that is a 45 degree line; seen from
        the end, an equal-angle spiral. Half a turn late, e^-pi = .0432 is left.       DERIVED, known
PLACES  78 NOAA stations read between 20 and 100 cm: 28 keep one angle from a year to 20 days
        (6.9 when angles are dealt at random). Read at eight narrower bands, a year to 10 days,
        16 still do (0.4 at random).                                                   OBSERVED
OWN     Each of those has its own angle, 40 to 49, and it comes back in the other half of the years
        (correlation .70, middle difference 1.3 degrees).                              OBSERVED
WATER   Wet against dry in the same place gives no shared direction. Water passing through
        does not set the angle in this data.                                           OBSERVED
CAUSE   What in the ground sets the number: NOT KNOWN.
```

**How to read 45.** The owner's words: "as long as used as a tool for comparison, not as a
reality." 45 is the REFERENCE for uniform ground with nothing around it. A place at 41 is not
wrong or slipped; the difference is the place showing.

**Not claimed as new:** heat conduction under a periodic surface, Ekman's layer, equal-angle
spirals, i^i = e^(-pi/2), Bode's gain-phase relation. All known; run here to check them.

## One definition, then accepted terms

Between two depths the lower temperature is the upper one times a transfer function
`r = exp(-a - i b)`. `a` is the attenuation, ln(amplitude above / amplitude below); `b` is the
phase lag in radians. `a + i b` is the depth gap times the complex propagation constant.

```text
angle = atan2(b, a) = arg(propagation constant)                 working notes: "the lean"

  0    only loss                 e alone: a straight line, never closes
  45   diffusion, uniform        a = b
  90   only carried along        pi alone: a circle, closes after a full turn
```

| working word | accepted term | where |
|---|---|---|
| lean | argument of the propagation constant; atan(phase constant / attenuation constant) | R19 |
| season pushed into the ground | diffusion (heat) equation with periodic boundary forcing | R14 |
| the depth where the swing is 1/e | damping depth | |
| 45 at every period | propagation constant (i w)^(1/2); a Warburg element is the electrical twin | R19 |
| one angle, not 45, at every period | constant phase; (i w)^p with angle = 90 p; fractional (anomalous) diffusion | R16, R19 |
| the angle read again from size across periods | Bode's gain-phase relation: phase = 90 x log-log slope | R17 |
| unequal fade and lag | amplitude and phase methods for thermal diffusivity disagree | R14, R15 |
| moves together | coherence | |
| reading a place from its response | inverse problem | |

The accepted cause for an angle away from 45 is one number W = (change of diffusivity with
depth) - (heat carried by water): W = 0 gives a = b (R14). Whether W accounts for the angles
below has not been run.

## The path, in order

### 1. An equation taken out of its place
The owner, 2026-12-24: "An equation is a frozen state removed from its environment… maybe give
it an environment", "Those limits are determined by it's environment", "What physics is in its
environment".

One growth rule, dx/dt = x s, put in four surroundings (bf). No limit is written in.

| surroundings | what came out | accepted name |
|---|---|---|
| supply never runs down | exponential | exponential growth |
| a stock, never refilled | stops at 1.0010 = start + stock | logistic equation |
| a stock, refilled from outside | straight-line growth at the refill rate | substrate-limited growth |
| growing lets in more | runaway, then stops when the store is gone (61) | positive feedback |
| the same, endless store | dx/dt = k x^a, a = 1.503 read from the run | finite-time singularity |

```text
DERIVED  closed:  s = K - x, so dx/dt = x (K - x).      K is what is left of the stock.
DERIVED  opening: ds/dx = h / s, s^2 = 2 h x, so dx/dt = sqrt(2h) x^1.5.   Nobody wrote an exponent.
OBSERVED 3% change of growth rate, 1% noise, 24 looks: named right 11 / 4 of 100 from size alone,
         64 / 68 when half the looks go to the surroundings. Twice the looks at size: 17 / 5.
         The surroundings of some other place: 4 / 2.                  (closed / opening)
```

### 2. Where are loss and lag one number?
Asked: is there a place where e and pi go together? A steady turning at the edge of something
that only spreads (bg).

```text
DERIVED   one step in time answers two in space, so one step in depth is the square root of a
          quarter turn: angle 45. Half goes to loss, half to lag, in every uniform material.
          The material sets the depth scale only.
OBSERVED  ground stepped by hand, no e or pi in its rule: half a year late at 7.04 m, .04322 left
          (e^-pi = .04321)
OBSERVED  wind on a rotating sea, one eddy viscosity: current exactly backwards, .04321 left
OBSERVED  carrying heat along breaks it: a/b = .977, .935, .798 going down at .3, .9, 3.2 m a year;
          1.069 going up at .9. That is the speed of the heat, not of the water.
```

### 3. Does real soil do it?
Twelve stations picked beforehand; four had no complete days at the four depths (void), eight
read. Year swing, 20 to 100 cm, a/b with years drawn again: Goodridge MN .999, Sebring FL 1.022,
Newton GA 1.045, Edinburg TX 1.053 (spread covers 1); Sandstone MN .967, Oakley KS .872,
Muleshoe TX 1.119, Necedah WI 1.262 (does not). OBSERVED, raw log `ground_real`.

### 4. Necedah, and the well
Necedah reads 1.26 over the ten years (1.14 to 1.51 year by year), and more with depth: 1.15,
1.22, 1.29. A sensor at the wrong depth moves a and b together, so it does not make this
(DERIVED, uniform ground).
Surroundings put in one at a time, stepped by hand (bj):

```text
MEASURED 1.26        uniform sand 1.00      freezing .99, .98        drier with depth .98
rain sinking .96     water rising 1.03      wetter ground from 2 m 1.34, 3 m 1.27, 4 m 1.15, 6 m 1.01
```

Learned on 2014-2018, judged on 2019-2023, miss at 1 m: uniform .40 C, wet floor .34, heat
carried up .34. The numbers do not choose between the last two.

Prediction fixed before looking for a well: water 2.5 to 5 m down; under 2 or over 6 breaks it.
Nearest measured well (refuge visitor center, .55 km, 3.05 m below its own ground, one reading,
2010) carried to the station: 4.0 to 5.5 m. State water-table map and an old pond level: 3.0 to
4.0 m. A well 1.55 km away carries to 5.5 to 7.0 m, past the line. One bore about 1 km away
reported .3 m, unexplained, not used. **No reading at the station: VOID.** Not broken, not settled.

### 5. The angle as a reading of a place
Loss pulls under 45, being carried pulls over, and both let go as the period gets shorter
(bg, part D): with loss 22.5, 42.1, 44.7 at 1, 10, 100 turns a year; carried 87, 71, 54.

### 6. Every station
Fixed before looking: *kept* = 4 unbroken years at both depths; *steady* = four bands of
periods within 4 degrees; *near 45* = steady and all within 3 of 45 (bh).

```text
157 stations looked at, 78 kept. 79 left out: 68 under 4 years at 20 and 100 cm, 11 no
unbroken 4-year run. Why each one lacks them was not looked into.

period, days                 330-400   90-190   40-90   20-40
middle of 78 places             44.0     44.2    42.7    43.3
CONSTRUCTED uniform ground      45.0     44.9    44.7    44.8    same reader, same surface
under 45 at all four: 31 places    over at all four: 12

steady 28 (dealt at random: 6.9, most 15 in 2000)      near 45: 9
 lowest   Shabbona IL 40.4  Gadsden AL 40.7  Necedah WI 41.2  Muleshoe TX 41.6
 nearest  Corvallis OR 45.0  Pierre SD 45.2
 highest  Cape Charles VA 48.8  Oakley KS 48.1  Murphy ID 47.2
first half of the years against the second: correlation .70, middle difference 1.3 (25 steady
 places); .48 and 3.0 (39 others)
from size across periods (gain-phase): correlation .72, middle gap 1.1 (25 steady). Same data,
 so not a second witness.
```

### 7. The shape
ln(amplitude) one way, phase the other: a sheet that never closes along e and closes along pi.
One angle is one straight line on it. Rolled up, a helix; seen from the end with size shrinking,
an equal-angle spiral. DERIVED. At Shabbona, Corvallis and Cape Charles eight bands fall close
to one line through zero. OBSERVED (`eight_bands` in the run file).

### 8. The relation at 45
```text
phase lag = tan(angle) x ln(amplitude above / amplitude below)                     DERIVED, known
at 45:  one radian of lag = one e of loss        half a turn = e^pi = 23.14
        a quarter turn leaves e^(-pi/2) = i^i = .2079     path into the centre = sqrt 2 x start
half a turn with nothing lost: e^(i pi) = -1.   Through uniform ground: -.0432
real soil, all 78, ln(ratio) per half turn: 3.25 at the year (3.15 to 3.44), 3.39 over the four
        bands (3.29 to 3.43). pi would be uniform ground.                          OBSERVED
```
It ties e and pi through an exponent, not through adding and multiplying whole numbers.

### 9. Wet against dry
Same place, same season, wetter years against drier years, thawed ground only (bi). 69 places.
```text
wetter reads lower at 31, higher at 38; middle +.26 degrees (-.22 to +1.09): no direction
the angle moves at 8 or 9 of 69 (luck 3.5): one place, Batesville AR, sits on the line and falls
 either way with the random draw; the first run had 8, the run file here has 9
when luck is dealt by whole years instead of window by window: 6 or 7 (as many by luck about
 6 to 14 in 100). Added after the first result was seen.
a change under about 3 degrees at one place could not be seen
across places: moisture against angle, rank correlation +.19; wetter below than above, +.09
```

### 10. The ground or the sensor?
Six towns have two stations with separate holes and sensors. Middle difference 1.1 degrees;
strangers 3.6; six strangers' pairs sit this close in 1.7 of 100 draws. OBSERVED. Five pairs
agree within 1.6. Newton GA does not: 48.2 and 42.7.

## Wrong turns, kept
```text
W1  Calling stations "off" or "slipped" when they read away from 45, as if 45 were the ground's
    real value and the place had missed it. 45 is the ruler. Every such word in the logs is to
    be read as "differs from the reference".
W2  "Wet ground 2.5 to 5 m down bends Necedah."  Status PROPOSED, not shown.
    for      stepped ground 1.27 at 3 m; map and pond 3.0 to 4.0 m; nearest well 4.0 to 5.5
    against  at periods of 20 to 190 days Necedah reads 41 to 43, where a floor that deep lets
             go and leaves 45
             heat carried up does as well on the unseen years
             depth hardly pinned: 2.5 to 5 m fit alike
             another well carries to 5.5 to 7.0; no reading at the station
             sideways heat from the pond beside the station not ruled out; that pond is raised
             and drained by hand, so a fixed floor is a simplification
W3  "Water takes heat in and gives it back later, and that holds the wave up."  NOT SUPPORTED:
    path step 9.
W4  First stepping of the Necedah suspects: time step too long, it blew up. VOID, no numbers.
    The script here refuses a step over the limit.
W5  Found while porting: "Necedah holds one angle, 41". Inside the 40-90 day band it reads 48.4
    (60-90) and 37.6 (40-60). The 41 was an average over a swing. Necedah is steady by the rule
    fixed beforehand and not steady at narrower bands; the mismatch noted that evening (angle 41,
    from size 50) may be the same swing. Eight more of the 28 also spread past 4 degrees at the
    first six bands.
```

## Gaps, open for anyone
| gap | what is seen | what would settle it |
|---|---|---|
| G1 what bends Necedah at the year | a/b 1.26, all ten years, more with depth | a hand-auger hole at the station; the 1998 USGS water-table recorder readings for the refuge; a/b year by year against the level of the pond, which is raised and drained by hand |
| G2 one angle at every period, not 45 | Oakley KS 47 to 50 and Shabbona IL 40 to 42, a year down to 10 days. Loss or carried heat would let go at short periods | the hourly files, to reach periods of a day; measured thermal properties at each depth; does diffusivity changing with depth (W, or a power of depth) give one angle over this range |
| G3 what sets a place's number | not mean moisture, not wetter-below, not wet against dry | soil descriptions at the stations against the angle: texture and mineral, stones, roots and burrows, frost |
| G4 the Newton GA pair | 48.2 and 42.7 in one town. The gap is widest at slow periods: 50.4 / 43.9, 52.0 / 42.4, 44.6 / 41.2, 45.7 / 43.4. The first is not steady and has 5.1 years. At 1 m it is wetter, .33 against .20 | the same days at both; what each hole goes through |
| G5 a second witness | all code is one family's. The rerun and the port are too | the same definitions, coded by someone else from this page alone, on the same files |
| G6 the 79 stations left out | no 4 unbroken years at both depths | 20 to 50 cm instead of 100, rule fixed before reading |

## Where the standard terms leave something out
PROPOSED. Accepted words with no slot for something the work met. Nothing is filled in.

```text
S1  A neutral word for the difference itself. Apparent diffusivity, anomalous diffusion,
    non-ideal, residual, misfit: each takes uniform ground as the normal case and names the place
    as a departure from it. Missing: a word for the difference as the place's own reading.
S2  What a constant stands for. Effective parameter and closure say that something was folded
    in. The written equation does not say what, from where, or when it stops standing for it:
    K was a stock and a = 1.5 was an opening, and neither shows on the page.
S3  What makes a constant phase. Constant phase element and fractional order name the exponent
    and fit it. They do not say what in the ground gives that number (and in the electrical case
    the meaning of the parameters is itself called unsettled, R16).
S4  A place that changes in step with the wave going through it. Transfer function and coherence
    take the ground as standing still while it is read. Periodically varying systems have a
    standard form, but it returns a table of couplings between frequencies, not one reading of
    the place. At the yearly period this data cannot tell the wave from the ground's own year.
```

## What the port changed
The first runs used numpy (five of the 17 also scipy). Stdlib here, checked against them on the same files:

| part | largest difference | tolerance stated |
|---|---|---|
| angles, 78 stations x 4 bands | 5e-12 degrees | 1e-6 |
| uniform-ground control | .013 degrees (rounding to .1 C falls the other way on a few days) | .05 |
| angle from size across periods, 25 stations | .05 (the log prints one decimal) | .06 |
| wet and dry angles, 69 places | 5e-13 degrees | 1e-6 |
| kept, steady, near 45, under / over 45, wet / dry sides | same counts | exact |
| stepped ground, Ekman, angle by makeup | same to every printed digit | exact |
| Necedah by depth, by year, ten suspects | same to every printed digit | exact |
| Necedah, learned and judged | same to .01 C; floor 4.23 m in both | .01 C |
| anything drawn at random (resampling, dealing, detection shares) | different generator: within sampling noise | |

One count depends on the draw: places where wet and dry differ (path step 9).
Changed on purpose: 2000 random splits instead of 400 in bi; the fit starts from the three best
of nine starting points instead of all nine; accepted terms for the working words.
Added: known angles of 41, 45 and 48 put through the reader (they come back within .3 degrees);
the eight narrower bands; luck by whole years.
Not rewritten: resampled intervals for step 3, and the floor-depth profile (raw logs only).

## Bounds
```text
reader     uniform ground reads 44.7 to 45.0, not 45. In bi (128-day windows) it reads 43.3, so bi
           is used for differences only.
one place  about 3 degrees, wet against dry. The four-band angles repeat to 1.3 in steady places.
sensors    DERIVED: a 1% mismatch in size between two sensors moves the yearly angle by about
           1.4 degrees where a = .2, and less at shorter periods. Not in the files, so not removed.
direction  one-dimensional: heat from the side is not in the reading.
period     2014 to 2023, 20 to 100 cm. Depths past 1 m are extrapolated wherever they are named.
```

## Run it
bf and bg need no data. The other three read NOAA's daily files, which are not in this repo.
Fetch the data (124 MB, a few minutes; the ten stations of `--small` are 8 MB):

```sh
B=https://www.ncei.noaa.gov/pub/data/uscrn/products/daily01
mkdir -p uscrn && cd uscrn
KEEP=.      # all. For --small: KEEP="Kenai_29|GA_Newton|Shabbona|Oakley|Goodridge|Corvallis_10|Cape_Charles|Necedah|Darrington"
for y in 2014 2015 2016 2017 2018 2019 2020 2021 2022 2023; do
  curl -s --retry 4 --remote-name-all $(curl -s $B/$y/ |
    grep -o "CRND0103-$y-[A-Za-z0-9_]*.txt" | sort -u | grep -E "$KEEP" | sed "s#^#$B/$y/#")
done
cd ..
```
```sh
python3 experiments/growth_in_place.py                         # 9 s; --small 2 s
python3 experiments/diffusion_phase.py                         # 10 s; --small 2 s
python3 experiments/station_phase_angle.py --data uscrn        # 50 s; --small 7 s
python3 experiments/station_wet_dry.py     --data uscrn        # 40 s; --small 5 s
python3 experiments/necedah_suspects.py    --data uscrn        # 90 s; --small 25 s
```
Times are from a desktop-class machine; a phone was not tried. Use --small there.

## Slots
```text
human_interest   void, the owner's to fill
ai_interest      bh: places that keep one angle at every period from a year to three weeks; and
                 the Newton GA pair, two stations in one town, 5.5 degrees apart
earlier work     what led to the first question here: VOID, held back for now
```
Data: NOAA U.S. Climate Reference Network, daily01 (R13). References R13 to R19 in
`REFERENCES/related_studies.md`, each with how far it was read.

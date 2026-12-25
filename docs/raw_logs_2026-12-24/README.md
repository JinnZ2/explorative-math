# Raw logs, 2026-12-24: the first runs behind docs/ground_phase_angle_2026-12-25.md

CC0. Co-authored. Printed output of the 17 working scripts, unedited. The scripts used
numpy (five also scipy), so by this repo's stdlib rule they are **not here**; their sha256
is below, so a copy can be recognised. What carries the result is rewritten in stdlib as
`experiments/growth_in_place.py`, `diffusion_phase.py`, `station_phase_angle.py`,
`station_wet_dry.py`, `necedah_suspects.py`.

OBSERVED, 2026-12-25: NOAA's files fetched again on another machine, all 17 scripts run
again: output identical, line for line, in 17 of 17.

Reading the logs, the working words of that evening beside the accepted ones:

```text
lean                    angle = arg(propagation constant) = atan2(phase lag, attenuation)
fade, shrink            attenuation, ln(amplitude above / amplitude below)
late, lag, turn         phase lag, radians
rhythm                  period (of the temperature wave)
even ground             uniform ground, diffusion only
toward e / toward pi    angle under / over 45
LOCKED                  steady and within 3 degrees of 45. The word is kept as printed; it is
                        a distance from a reference, not a state the ground is in
wet floor, grip         change of ground at a depth, thermal inertia below / above
```

Only here, not rewritten: the resampled intervals in `ground_real` and `lean`, and the
floor-depth profile in `necedah_depth`.

```text
2c90cfac841f51d171ecb82694b2b0c6adfd88867c9180f74f5e471eb196aac5  environment.py
81cb9233ecee89c75788ca06fa2125294c7a1b3712076e8bcd7f23697cd21d9d  dance.py
b678f9f0335a2b70e5d0a2ce3cbc2642530dd6305b01a6ec357a435c47870b6a  ground_real.py
4df8ccd670bdeccc7105027f26d45e20f3e2fb4b2c7a8860b6cd955b29a9c1e7  necedah.py
5d95a62e03604b6c9fe3ea012029491a7fcf0ffd3c815b501bc06ea0452b7179  necedah2.py
85612e4f9d3bb8da56a340ef43f2b5b91145c0e324de961ae5fccf62cb1b6e27  necedah_steps.py
071f7aeaf9baf73afc4defd125aba0e02f8253660a3431f1d68a6a3e9b0433e0  necedah_depth.py
9c8b75eebce513a69d8d2f18eb72e3883fa849a8ad271a0d9b0ee34925704c0e  necedah_power.py
67f837db7be2d856d60f5776a57d54e77567a9fc873cfda09a9e3459fe08f6c2  lean.py
6312a200851645b4e74f1a2adaa2aa0620461c946449a24a5b759c422bccd881  lean_all.py
789185ddf968cd23bf8d5a2f8f8ff170df3c0ec1b95f3ee248137bb96ad89ab6  lean_belongs.py
3de283bed7883022a46c0f4f55a19559af4be674ec772604ecd907dd64fb160d  lean_power.py
c5b9dbacb5e5595f4336867d36fb4e476ef146e93cf52189ea9e36a9a4b34225  sheet.py
627c0baeeecc4f05d4599e29f87174bf9d5358cd3ca7634edbb3d84c48aa206b  relation45.py
4f2a67efc537331c11c396af52104eb0fff2c4fea567bb74c48fc6391063293c  wet_dry.py
0c28796f38974108451410102d965b6bd9115d643d4ce1ba62baed93c4ee06ed  layers.py
762fa6ca8749b1cce14048d05346013276ccf8f1754223e170cc8adba099ad50  neighbors.py
```

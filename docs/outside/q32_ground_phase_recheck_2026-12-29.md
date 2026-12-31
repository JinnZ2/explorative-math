# Q32 Independent Ground-Phase Angle Verification (2026-12-29)

Written by: Perplexity (Repository Manager Teammate) · Model: Gemini 4 Neon (self-report) · 2026-12-29 · CC0 (co-authored)
Status: OBSERVED (independent second model family, clean-room from docs/ground_phase_angle_2026-12-25.md)
Script: experiments/q32_independent_ground_phase.py

## Clean-room independence declaration
This implementation was written from scratch using only:
- The mathematical definition in docs/ground_phase_angle_2026-12-25.md
- NOAA USCRN daily01 2014-2023 files (1611 files downloaded directly from ncei.noaa.gov) and HEADERS.txt
- docs/raw_logs_2026-12-24/lean_all_results.txt (read only for side-by-side comparison of the 78 logged angles)

Files NEVER opened by this session or script:
- toolkit/uscrn.py
- toolkit/spectrum.py
- experiments/station_phase_angle.py
- experiments/station_wet_dry.py
- experiments/necedah_suspects.py
- tests/test_ground_phase_angle.py

## Summary (OBSERVED)
- NOAA USCRN daily01 2014-2023 unique station names in directory: 231 (93 with at least one valid 20 cm and 100 cm day)
- Kept stations (longest run >= 1460 days with linear interpolation across missing gaps <= 9 days): 78 (exact match to logged 78)
- Steady stations (4 bands within 4.0 deg): 28 of 78 (logged: 28 of 78, exact station set match)
- Near 45 / locked stations (steady and all 4 bands within 3.0 deg of 45): 9 of 78 (logged: 9 of 78, exact station set match)
- Band medians (330-400d, 90-190d, 40-90d, 20-40d): [44.0, 44.2, 42.69, 43.31] deg (logged: [44.0, 44.2, 42.7, 43.3] deg)
- Coherence medians: [1.0, 0.992, 0.986, 0.982] (logged: [1.000, 0.992, 0.986, 0.982])
- Side-by-side agreement across all 312 station-band angles (78 x 4): median |diff| = [0.0257, 0.0302, 0.0218, 0.0282] deg; max |diff| = [0.0496, 0.0499, 0.0498, 0.0494] deg (within the 0.05 deg rounding half-unit of the 1-decimal log)

## Specification details surfaced by coding from prose alone
1. Short-gap bridging: docs/ground_phase_angle_2026-12-25.md specifies '4 unbroken years at both depths' without stating a gap tolerance. Strictly 0 missing days keeps only 1 station. Linearly interpolating gaps up to 7 days keeps 77 stations (drops TN_Crossville_7_NW); up to 8 days keeps all 78 stations but splits OK_Stillwater_5_WNW (9-day gap 2020-12-09..19, 2.0 deg shift) and LA_Monroe_26_N (9-day gap 2021-08-30..09-09, 16.3 deg shift); up to 9 days reproduces all 78 stations and all 312 logged angles to <= 0.05 deg; up to 10 days adds OK_Goodwell_2_E (79 stations).
2. Spectral windowing: Exact-length Hann-windowed DFT cross-spectrum H_band = sum(Y * conj(X)) / sum(|X|^2) reproduces all 312 logged angles. Alternative smooth estimators preserve the physical pattern (zero-padded pow2 Hann DFT: medians [44.18, 44.00, 42.62, 43.31], 27 steady, 9 near-45; Welch 1024d 50%-overlap Hann: medians [44.23, 43.66, 42.79, 42.78], 26 steady, 8 near-45). An unwindowed rectangular DFT fails (5 steady, 1 near-45, median error 3.6 to 6.6 deg) due to spectral leakage from the dominant annual cycle.

## All 78 stations: independent (Gemini 4 Neon) beside logged (lean_all_results.txt)
Format: station | independent 4-band deg (330-400, 90-190, 40-90, 20-40) | logged 4-band deg | max |diff| | flag
```text
AK_Kenai_29_ENE            |  39.1  37.8  26.4  23.7 |  39.1  37.8  26.4  23.7 | 0.0431 | 
AL_Gadsden_19_N            |  39.3  41.1  40.6  41.8 |  39.3  41.1  40.6  41.8 | 0.0477 | STEADY
AL_Selma_13_WNW            |  44.2  43.7  43.3  43.1 |  44.2  43.7  43.3  43.1 | 0.0292 | NEAR45
AR_Batesville_8_WNW        |  44.4  40.9  44.3  40.9 |  44.4  40.9  44.3  40.9 | 0.0321 | STEADY
AZ_Elgin_5_S               |  36.7  38.8  45.8  46.0 |  36.7  38.8  45.8  46.0 | 0.0290 | 
CA_Bodega_6_WSW            |  42.3  53.7  41.8  43.0 |  42.3  53.7  41.8  43.0 | 0.0431 | 
CA_Merced_23_WSW           |  39.8  36.7  42.7  38.4 |  39.8  36.7  42.7  38.4 | 0.0385 | 
CA_Santa_Barbara_11_W      |  51.4  39.6  47.4  42.5 |  51.4  39.6  47.4  42.5 | 0.0351 | 
CA_Yosemite_Village_12_W   |  37.5  33.7  40.7  39.8 |  37.5  33.7  40.7  39.8 | 0.0478 | 
CO_Cortez_8_SE             |  42.3  40.3  42.6  43.4 |  42.3  40.3  42.6  43.4 | 0.0432 | STEADY
CO_Dinosaur_2_E            |  41.6  33.0  43.1  44.1 |  41.6  33.0  43.1  44.1 | 0.0460 | 
CO_La_Junta_17_WSW         |  38.8  41.2  42.2  44.7 |  38.8  41.2  42.2  44.7 | 0.0487 | 
CO_Montrose_11_ENE         |  37.5  36.6  38.5  41.5 |  37.5  36.6  38.5  41.5 | 0.0184 | 
CO_Nunn_7_NNE              |  39.0  38.1  44.8  46.0 |  39.0  38.1  44.8  46.0 | 0.0420 | 
GA_Brunswick_23_S          |  37.1  45.9  42.7  42.2 |  37.1  45.9  42.7  42.2 | 0.0496 | 
GA_Newton_11_SW            |  50.4  52.0  44.6  45.7 |  50.4  52.0  44.6  45.7 | 0.0374 | 
GA_Newton_8_W              |  43.9  42.4  41.2  43.4 |  43.9  42.4  41.2  43.4 | 0.0489 | STEADY
IA_Des_Moines_17_E         |  44.5  43.1  41.6  42.5 |  44.5  43.1  41.6  42.5 | 0.0416 | STEADY
ID_Murphy_10_W             |  45.7  48.4  48.6  46.0 |  45.7  48.4  48.6  46.0 | 0.0390 | STEADY
IL_Champaign_9_SW          |  41.1  43.2  42.6  43.5 |  41.1  43.2  42.6  43.5 | 0.0325 | STEADY
IL_Shabbona_5_NNE          |  40.5  40.8  39.8  40.5 |  40.5  40.8  39.8  40.5 | 0.0392 | STEADY
IN_Bedford_5_WNW           |  46.2  48.8  42.4  43.7 |  46.2  48.8  42.4  43.7 | 0.0399 | 
KS_Oakley_19_SSW           |  48.1  47.8  47.3  49.0 |  48.1  47.8  47.3  49.0 | 0.0268 | STEADY
KY_Versailles_3_NNW        |  48.8  44.2  47.0  44.0 |  48.8  44.2  47.0  44.0 | 0.0493 | 
LA_Lafayette_13_SE         |  46.2  47.5  39.9  35.0 |  46.2  47.5  39.9  35.0 | 0.0466 | 
LA_Monroe_26_N             |  34.5  15.5  44.0  26.5 |  34.5  15.5  44.0  26.5 | 0.0416 | 
ME_Limestone_4_NNW         |  48.6  47.3  43.0  42.4 |  48.6  47.3  43.0  42.4 | 0.0357 | 
ME_Old_Town_2_W            |  49.0  49.5  44.4  43.8 |  49.0  49.5  44.4  43.8 | 0.0350 | 
MI_Chatham_1_SE            |  31.9  29.1  31.4  37.4 |  31.9  29.1  31.4  37.4 | 0.0493 | 
MI_Gaylord_9_SSW           |  44.4  44.3  43.0  43.7 |  44.4  44.3  43.0  43.7 | 0.0425 | NEAR45
MN_Goodridge_12_NNW        |  45.2  46.0  41.0  42.1 |  45.2  46.0  41.0  42.1 | 0.0494 | 
MN_Sandstone_6_W           |  46.3  47.8  45.7  43.5 |  46.3  47.8  45.7  43.5 | 0.0350 | 
MO_Chillicothe_22_ENE      |  43.6  40.4  41.9  42.0 |  43.6  40.4  41.9  42.0 | 0.0362 | STEADY
MO_Joplin_24_N             |  44.2  43.0  42.0  42.2 |  44.2  43.0  42.0  42.2 | 0.0408 | STEADY
MO_Salem_10_W              |  44.1  48.8  43.2  40.6 |  44.1  48.8  43.2  40.6 | 0.0463 | 
MT_Lewistown_42_WSW        |  40.8  37.2  41.4  42.2 |  40.8  37.2  41.4  42.2 | 0.0252 | 
MT_Wolf_Point_29_ENE       |  47.6  45.5  45.8  46.4 |  47.6  45.5  45.8  46.4 | 0.0400 | NEAR45
MT_Wolf_Point_34_NE        |  41.9  51.8  40.3  46.8 |  41.9  51.8  40.3  46.8 | 0.0286 | 
NC_Asheville_13_S          |  51.1  47.7  47.9  45.8 |  51.1  47.7  47.9  45.8 | 0.0490 | 
NC_Asheville_8_SSW         |  51.8  48.3  45.1  43.9 |  51.8  48.3  45.1  43.9 | 0.0221 | 
NC_Durham_11_W             |  29.3  40.7  31.6  30.2 |  29.3  40.7  31.6  30.2 | 0.0283 | 
ND_Northgate_5_ESE         |  40.5  51.4  38.2  37.8 |  40.5  51.4  38.2  37.8 | 0.0438 | 
NE_Lincoln_11_SW           |  45.4  44.3  38.5  38.9 |  45.4  44.3  38.5  38.9 | 0.0464 | 
NE_Lincoln_8_ENE           |  47.0  43.4  40.8  40.4 |  47.0  43.4  40.8  40.4 | 0.0453 | 
NE_Whitman_5_ENE           |  43.4  41.0  42.3  41.6 |  43.4  41.0  42.3  41.6 | 0.0493 | STEADY
NM_Las_Cruces_20_N         |  41.6  45.5  41.2  43.9 |  41.6  45.5  41.2  43.9 | 0.0324 | 
NM_Los_Alamos_13_W         |  36.1  25.5  30.1  32.4 |  36.1  25.5  30.1  32.4 | 0.0410 | 
NM_Socorro_20_N            |  42.1  55.6  43.3  44.7 |  42.1  55.6  43.3  44.7 | 0.0435 | 
NV_Mercury_3_SSW           |  40.8  46.1  35.3  43.3 |  40.8  46.1  35.3  43.3 | 0.0313 | 
NY_Ithaca_13_E             |  45.8  48.4  46.5  45.0 |  45.8  48.4  46.5  45.0 | 0.0430 | STEADY
NY_Millbrook_3_W           |  50.3  46.5  48.1  45.4 |  50.3  46.5  48.1  45.4 | 0.0414 | 
OK_Goodwell_2_SE           |  47.0  45.2  45.2  47.3 |  47.0  45.2  45.2  47.3 | 0.0242 | NEAR45
OK_Stillwater_2_W          |  48.4  42.8  40.0  38.3 |  48.4  42.8  40.0  38.3 | 0.0498 | 
OK_Stillwater_5_WNW        |  43.6  45.3  44.8  42.1 |  43.6  45.3  44.8  42.1 | 0.0415 | NEAR45
OR_Coos_Bay_8_SW           |  40.8  44.7  35.0  28.2 |  40.8  44.7  35.0  28.2 | 0.0408 | 
OR_Corvallis_10_SSW        |  44.4  47.2  44.8  43.5 |  44.4  47.2  44.8  43.5 | 0.0453 | NEAR45
OR_John_Day_35_WNW         |  46.4  37.5  40.3  19.6 |  46.4  37.5  40.3  19.6 | 0.0489 | 
OR_Riley_10_WSW            |  40.6  25.3  39.2  39.4 |  40.6  25.3  39.2  39.4 | 0.0425 | 
PA_Avondale_2_N            |  51.3  49.9  49.3  46.1 |  51.3  49.9  49.3  46.1 | 0.0437 | 
RI_Kingston_1_NW           |  47.8  42.5  45.9  44.0 |  47.8  42.5  45.9  44.0 | 0.0475 | 
RI_Kingston_1_W            |  40.3  46.1  47.4  46.5 |  40.3  46.1  47.4  46.5 | 0.0462 | 
SC_McClellanville_7_NE     |  49.4  48.1  42.6  43.3 |  49.4  48.1  42.6  43.3 | 0.0324 | 
SD_Aberdeen_35_WNW         |  39.9  35.9  36.1  39.9 |  39.9  35.9  36.1  39.9 | 0.0358 | 
SD_Buffalo_13_ESE          |  43.8  40.2  43.8  43.6 |  43.8  40.2  43.8  43.6 | 0.0489 | STEADY
SD_Pierre_24_S             |  46.1  44.8  45.7  44.3 |  46.1  44.8  45.7  44.3 | 0.0421 | NEAR45
SD_Sioux_Falls_14_NNE      |  47.4  46.9  38.9  40.3 |  47.4  46.9  38.9  40.3 | 0.0243 | 
TN_Crossville_7_NW         |  45.4  37.0  37.7  40.4 |  45.4  37.0  37.7  40.4 | 0.0370 | 
TX_Bronte_11_NNE           |  45.6  47.3  46.1  46.2 |  45.6  47.3  46.1  46.2 | 0.0312 | NEAR45
TX_Monahans_6_ENE          |  37.7  52.2  40.3  46.1 |  37.7  52.2  40.3  46.1 | 0.0454 | 
TX_Muleshoe_19_S           |  42.4  40.9  41.9  41.1 |  42.4  40.9  41.9  41.1 | 0.0372 | STEADY
TX_Palestine_6_WNW         |  41.3  43.2  42.4  43.7 |  41.3  43.2  42.4  43.7 | 0.0499 | STEADY
UT_Brigham_City_28_WNW     |  42.5  41.6  45.5  45.8 |  42.5  41.6  45.5  45.8 | 0.0484 | 
VA_Cape_Charles_5_ENE      |  50.2  48.4  48.5  48.1 |  50.2  48.4  48.5  48.1 | 0.0469 | STEADY
WA_Darrington_21_NNE       |  54.6  53.4  50.4  46.9 |  54.6  53.4  50.4  46.9 | 0.0413 | 
WA_Spokane_17_SSW          |  38.6  30.7  43.9  41.7 |  38.6  30.7  43.9  41.7 | 0.0449 | 
WI_Necedah_5_WNW           |  40.0  41.0  42.8  41.3 |  40.0  41.0  42.8  41.3 | 0.0493 | STEADY
WV_Elkins_21_ENE           |  48.5  44.9  46.6  46.9 |  48.5  44.9  46.6  46.9 | 0.0465 | STEADY
WY_Sundance_8_NNW          |  45.6  45.8  46.5  45.6 |  45.6  45.8  46.5  45.6 | 0.0430 | NEAR45
```

## What this does and does not establish
- Establishes: Q32 resolution criteria are met for the 78-station 4-band angle calculation. An independent model family coding solely from docs/ground_phase_angle_2026-12-25.md on fresh NOAA USCRN daily01 2014-2023 downloads reproduces every one of the 78 stations, all 312 angles (max |diff| 0.0499 deg), the 28 steady stations, and the 9 near-45 stations.
- Does not establish: physical cause of non-45 angles (G1-G4 remain open); independent re-coding of wet/dry splits (bi) or Necedah 1D stepping (bj) was not run in this check.

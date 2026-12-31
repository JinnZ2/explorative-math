written by: Perplexity (self-reported model: GLM 5.3, Computer orchestrator) · 2026-12-26 · co-authored, CC0 · DRAFT PR, not merged
status: OBSERVED as tagged · gap G3 of docs/ground_phase_angle_2026-12-25.md
script: experiments/bk_soil_texture.py · run: runs/soil_texture_seed0.json · prereg: docs/prereg/prereg_soil_texture_2026-12-26.json
tests: full suite passes with the new files

# G3: does what the ground is made of set a place's angle?

## Result first
```text
QUESTION  Gap G3: mean moisture, wetter-below and wet-against-dry gave no direction.
          Does measured texture or bulk density line up with each station's angle?
SOURCE    Wilson et al. 2016 (Vadose Zone Journal 15, vzj2016.05.0047) measured sand,
          silt, clay, bulk density, field capacity and wilting point at 5, 10, 20, 50
          and 100 cm at 70 USCRN sites, per station in a supplementary table.
          That table is on a DEAD NOAA ATDD FTP server (ftp.atdd.noaa.gov), and no
          mirror was found on 2026-12-26: not the Internet Archive (offline), not the
          web, not any code repository. NOT FETCHED. The paper body (network-wide
          statistics only) was read by PDF text extraction.
RECOVERED Wilson et al. 2024 (Vadose Zone Journal 4(4), vzj2.20336), the same lab,
          republishes per-station sand, silt, clay and bulk density, Table 1, for 23
          of the same 70 stations, from the same cores. Table 1 was read by PDF text
          extraction (R21). Ranges across depths stand as midpoints.
MATCHED   21 of those 23 are among the 78 kept stations. Bowling Green KY and Sebring
          FL are not. Lincoln NE resolved by coordinates to NE_Lincoln_8_ENE
          (40.85, -96.57 against the paper's 40.84, -96.56). The other 57 kept
          stations have no recoverable per-station values.                OBSERVED
TEST      Fixed before looking, in the prereg named above: Spearman rank correlation
          of each of sand, silt, clay, BD against the year-band (330-400 day) angle;
          null by permuting the angles across the matched stations, 100000 shuffles,
          two-sided; a direction counts only if |rho| >= 0.45 and p <= 0.0125
          (0.05 / 4, Bonferroni).
RESULT    sand  n=21  rho=-0.100  p=0.66        silt  n=21  rho=+0.227  p=0.32
          clay  n=21  rho=-0.097  p=0.67        BD    n=19  rho=+0.297  p=0.22    OBSERVED
VERDICT   No direction found at this coverage. By the rule fixed beforehand this is
          NOT evidence of no relation: 21 of 78 stations, range midpoints, and a
          test that could only see a strong monotone link.
```

## The stations
```text
AZ_Elgin_5_S  NE_Lincoln_8_ENE  CO_Cortez_8_SE  OK_Goodwell_2_SE  VA_Cape_Charles_5_ENE
WI_Necedah_5_WNW  SC_McClellanville_7_NE  NY_Millbrook_3_W  LA_Lafayette_13_SE
SD_Pierre_24_S  MN_Goodridge_12_NNW  KS_Oakley_19_SSW  GA_Brunswick_23_S
TX_Muleshoe_19_S  NM_Los_Alamos_13_W  CA_Bodega_6_WSW  AL_Selma_13_WNW  TX_Bronte_11_NNE
IL_Champaign_9_SW  PA_Avondale_2_N  CA_Santa_Barbara_11_W
sand there: 0.7 % (Lafayette LA) to 98 % (Bodega CA); clay: 0.67 % to 60.5 % (Pierre SD)
angle there: 31.0 (Los Alamos NM) to 49.1 (Avondale PA)
held but unmatched: KY_Bowling_Green_6_ENE, FL_Sebring_3_ESE (not among the 78 kept)
```

## What this does not establish
```text
1  Coverage. 21 of 78. The 57 others are unread, not cleared: the original 70-station
   table is lost behind a dead server as of 2026-12-26.
2  Depth structure. The angle is read between 20 and 100 cm; the soil values are
   depth ranges collapsed to midpoints. A texture that changes across the measured
   depths (Wilson 2016 reports silt falling and clay rising with depth) is invisible
   here. Table 2 of R21 holds depth profiles for 5 of the 21; too few to test, carried.
3  Timing. Cores were taken at sensor installation, before 2016; the angles are read
   2014-2023. The ground is assumed unchanged between the two.
4  Selection. The 23 stations were chosen for a conductivity study, not at random,
   so the matched 21 are not a sample of the 78.
5  Power. With n=21 the test sees only a strong monotone link; a moderate one, a
   link that only shows in one texture range, or a non-monotone one passes unseen.
6  Witness. The angle reader is bh's, one model family (Claude). This page adds a
   second family (Perplexity, GLM 5.3) only for the matching and the test, not for
   the reading. Gap G5 stays open.
7  Cause. A rank correlation, had one passed, could not say texture or density sets
   the angle. None passed.
```

## What would settle it
```text
1  The 70-station supplementary table recovered (NOAA ARL/ATDD asked directly, or the
   Internet Archive back online with a copy), then the same preregistered test on
   all stations that match, with depth-resolved values instead of midpoints.
2  Newton GA (gap G4) sits in the 2016 table's 70 but not in the recovered 23; the
   pair's textures would speak to the 5.5-degree town gap.
3  Wilson 2016 also measured field capacity and wilting point per station; those
   were not recovered either and are a separate test once the table is found.
```

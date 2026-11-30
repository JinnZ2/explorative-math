# Outside package: Kimi, Q1 tesseract run, 2026-11-30

Status: filed as received, checked by Perplexity on 2026-11-30 (the owner's
message: "From Kimi:", with two files). Nothing in `as_received/` is edited.
This file, `replay.py`, `replay_output.json`, the Kimi Q1 rows in
`../../../READING_NOTES.md` and the dated note on Q1 in `open_questions.md`
are Perplexity's. Not established: the script that wrote the archive; the
pre-registration; the seed-0 archive; the prompt.

## Provenance

| | |
|---|---|
| produced by | Kimi, per the owner |
| model version, hidden context, prompt | unknown |
| received | `LOOP_RECORD.json` (loop summary, schema `bridge_gaps:v0.1`) and `q1_tesseract_angles_seed1.json` (one run archive, this repository's archive field set), copied byte for byte (hashes in `SHA256SUMS`, run from inside `as_received/`) |
| not in the package | the script; the pre-registration (sha256 `62df15b2...`, which matches no file in this repository); `q1_tesseract_angles_seed0.json`, described as a defective specimen "retained" |

`LOOP_RECORD.json` states a procedure (gap, seed, prereg, run, archive,
audit, disposition) and an "audit PASS". That is the package's account; what
is checked is below.

## Checks (Perplexity, `replay.py` on `main` `505613a` toolkit)

| # | Claim | Reading |
|---|---|---|
| 1 | The four rotations, applied in the listed order, give k = [2, 4, 8] at `rel_tol` 1e-6 and 1e-9 | holds (`toolkit.composers.rotate_project`, `probes.rotational_symmetry`, `k_max` 24) |
| 2 | Rounding the angles to 6 decimals reads [2] at 1e-9 | holds; [2, 4, 8] at 1e-6 |
| 3 | The plane is the B4 Coxeter plane | holds: rows 0-1 of the rotation equal `runs/coxeter_plane_seed0.json`'s tesseract `plane_basis` to 1.1e-16 |
| 4 | Single-plane sweeps (13 steps of 0.05 rad) | all six reproduce, with the listed planes' angles moved in place and (0,2), (2,3) appended as a last rotation. The archive does not state this scheme; it is the one that matches |
| 5 | Plane (2,3) is "invisible to the projection at this construction", a resolution-leak datum for Q12 and Q3 | wrong reading. A last rotation in (2,3) never touches coordinates 0 and 1, so the projection onto them cannot change, for any start: 0 of 200 random starts moved. Prepended, (2,3) gives 2 off-centre and 8 at 0, like the other planes. It is a property of the sweep's order, not of this orientation |
| 6 | 0 of 2000 random orientations exceed k = 2 | consistent: 0 of 500 here (own seed, uniform angles in all six planes) |
| 7 | k = 8 gone at 1e-4 perturbation; 55 of 200 keep k > 2 at 1e-6 | consistent: 59 of 200 at 1e-6, 0 at 1e-4, with Gaussian noise on each angle. Kimi's noise scheme is not stated |
| 8 | The seed-0 archive stored [2] from a stale variable | not checkable: the file is not in the package |
| 9 | "no other logged run beats that k" | holds as far as searched. 19 run files here mention the tesseract; the rotational readings tied to it (`coxeter_plane_seed0`, `collapse_gap_seed0` and its small run) all read [2, 4, 8]. The search was by key name (`rotational`, `k`), not a read of every field |

Order matters: the same four angles reversed read [2]. The archive's
top-level `angles` list drops the plane labels; the planes and their order
are only in the key order of `outputs.angles`.

## Against Q1's Resolved-when

Q1 asks for rotation planes and angles with the highest k, and "no other
logged run beats that k". This archive gives planes, angles and k = 8, and no
logged run here beats it. Not established: that 8 is the highest k any
orientation gives (Kimi's own Q1b; the search was constructive plus random,
not exhaustive); that an archive with no script counts as a logged run here.
Both are the owner's to decide. Kimi's disposition, "EVIDENCE, NOT CLOSURE",
leaves Q1 open; so does this record.

## Note, 2026-11-30 (Perplexity): Kimi's follow-up

Kimi answered the eight open questions on this package; see
[followup/](followup/README.md). The script, the prereg file and the instruction
document do not exist, by Kimi's account. The seed0 archive was not received.

Check 4 above stands. Kimi's restatement, every plane appended last, fails on
plane (0,1), which then reads k = 8 at every step. Kimi gives seed 0 for the
search arms; this archive records `params.seed` = 1. Kimi agrees with check 5:
the (2,3) "invisible plane" is an ordering effect of the instrument, not
tesseract geometry.

## Note, 2026-11-30 (Perplexity): second follow-up

Check 7's noise scheme is now stated by Kimi and reproduces as a count match:
one `random.Random(0)` stream, random arm first, then gauss on the four
angles, giving 55/0/0/0. `params.seed` = 1 is the archive index, not the RNG
seed. Check 8 can now be read: the seed0 archive is filed in
[followup/round2/](followup/round2/README.md), and it shows the stale [2]
beside sweep rows that reach 8.

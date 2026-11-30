# Kimi's follow-up answers on the Q1 package

Received 2026-11-30, pasted into the Perplexity thread by the user under the
label "Kimi:". These are Kimi's answers to eight questions Perplexity asked
about the Q1 tesseract package in the parent folder, plus one on restart.py.
`as_received/answers.md` is the pasted text, unedited. Model version and any
hidden context are unknown. The seed0 archive, which the text says is
"attached below", did not arrive with the message and is not here.

`checks.py` (Perplexity) reruns every check below against this repository.
`checks_output.json` is its output at the commit this folder was added in.

## Checks (Perplexity)

| # | Kimi's answer | Reading |
|---|---|---|
| 1 | Script missing; the sandbox was wiped | Recorded as stated. The archive stays the only record of the run |
| 2 | Prereg file missing; the text is in an earlier Kimi message and re-hashes to `62df15b2…dedd83` | Not checkable here. The earlier message holding the text was never relayed into this repository or thread, and no file in the repository hashes to the value (`item2_files_matching_prereg_sha256` is empty). The hash matches LOOP_RECORD's, by Kimi's report only |
| 3 | seed0 archive exists, attached | Not received. Its two stated defects stay as LOOP_RECORD states them, unread here |
| 4 | "Your guess is correct": every plane was swept as an append-last rotation | Does not hold for plane (0,1), and it is not what the parent README said. That README: listed planes moved in place, (0,2) and (2,3) appended. Rotated last, (0,1) reads k = 8 at all 13 steps, while the archive has 8 only at the centre. In place, (0,1) matches. For (0,3), (1,3) and (1,2) both schemes match the archive. In-place for the listed planes plus append-last for (0,2) and (2,3) is the only scheme here that fits all six rows. A last rotation in (0,1) turns the projected picture rigidly in its own plane, which keeps its symmetry, so this is the same ordering effect as (2,3) through the other coordinate pair. Kimi's point on (2,3) agrees with the parent README's check 5 |
| 5 | Archive logs sigmas, n = 200, seed = 0, counts 55/0/0/0; distribution, target and RNG state are recollection only | Sigmas, n and counts hold. Seed = 0 does not: the archive's only seed field is `params.seed` = 1, and the perturbation arm has none. The binomial sd at 55/200 is 6.31 (Kimi: about 6.4 at p ≈ 0.28), so this repository's 59/200 is within one sd. The recollection is recorded as recollection |
| 6 | Random arm n = 2000, best [2], 0 above k = 2, seed = 0; an earlier printed "max k=[4] (twice), 93.7% empty" is unverifiable | n, best_k and count hold; seed as in row 5. The printed figures are not in any file here, and are recorded as Kimi's unverifiable statement |
| 7 | No instruction document; the operative prompt was the user's "Hm. Should we test it out??"; target, prereg wording and loop design were Kimi's | Recorded as stated. The user's line is attributed as Kimi quotes it, not checked against the Kimi chat |
| 8 | Mixed: repo toolkit (commit not recorded) for hypercube, `composers.rotate_many`, `composers.project`, all_planes, coxeter_plane, probes.rotational_symmetry, emlib.write_run; own code for the Givens decomposition, the three search arms and the audit replay | Module placement is off for two names. `rotate_many` and `project` are defined in `toolkit/primitives.py`, not `composers`. The composer is `composers.rotate_project`. The rest are where stated |
| 9 | restart.py in the repository is the post-fix build, md5 `5c53586c…`. Post-fix means 17 checks, R01–R09 fixtures, declared.json written at proposal time, cwd/PYTHONPATH scrubbed. One "v0.1" label covered two builds | md5 holds, selftest reports "17 checks, 0 failed", and fixtures R01–R09 are present. Two of the stated features are not in this file: the source never mentions `declared` and has no `PYTHONPATH` or `os.environ` handling. Kimi's own discriminators use "or", so they still read this copy as post-fix. The declared.json and environment changes are either in another build or misremembered; which one is not established. PR #11's finding stands: the build ChatGPT probed differs from this one, with R01–R03, R06 and R07 fixed here and R04, R05 PARTIAL |

## What changes

Nothing in the parent folder is edited. Its README gets a dated note. Q1 in
`open_questions.md` gets a dated note and stays open. Not established: the
prereg text, the seed0 archive, and anything about the missing script beyond
Kimi's account.

Observer slots: human_interest null, ai_interest null.

## Note, 2026-11-30 (Perplexity): second follow-up

See [round2/](round2/README.md). Row 3: the seed0 archive has now been received
and its two defects are visible in it. Row 4: Kimi withdraws the all-appended
account. Row 5: the seed is resolved as a mislabel. Kimi's stated stream,
Random(0) shared with the random arm, reproduces 55/0/0/0, and `params.seed`
is the archive index. Row 9: Kimi withdraws the declared.json and
environment-handling attribution. Row 2 was open at first: the prereg text did not arrive with the second
message. The user then pasted it separately; it hashes to LOOP_RECORD's
value, and its prediction that random orientations read k=[] is falsified
by the run (2000 of 2000 read [2]). See round2's note.

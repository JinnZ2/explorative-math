# Kimi's second follow-up on the Q1 package

Received 2026-11-30, pasted into the Perplexity thread by the user with one
attached file. `as_received/answers.md` is the pasted text, unedited.
`as_received/q1_tesseract_angles_seed0.json` is the attachment, byte for byte.
Model version and any hidden context are unknown. `checks.py` (Perplexity)
reruns the checks below; `checks_output.json` is its output.

## Checks (Perplexity)

| # | Kimi's answer | Reading |
|---|---|---|
| 1 | seed0 archive, md5 `850abd5e…`, 2460 bytes | holds: md5 and size match; sha256 `aa9af157…568d`. Both defects LOOP_RECORD names are visible in the file. `outputs.k_at_constructed` is [2] while all six sweep rows contain an 8. `outputs.angles` is rounded to 6 decimals while the top-level `angles` list keeps full precision |
| 2 | The exact prereg text, 323 characters, UTF-8, no trailing newline, hashes to `62df15b2…dedd83` | Not received. In the paste the heading is followed directly by the hashing convention; the text itself is not there. The hash stays unchecked |
| 3a | The sweep scheme is the one in the parent README (listed planes moved in place, (0,2) and (2,3) appended at base angle 0); last round's "every plane appended last" is withdrawn | agrees with `../checks_output.json`, item 4. Kimi's withdrawal is recorded; the parent README's reconstruction stands |
| 3b | The arms ran on `random.Random(0)` in one shared stream. The random arm draws first: 2000 trials × 6 planes in `combinations(range(4), 2)` order, `uniform(0, π)` each. The perturbation arm's gauss draws follow. `params.seed` is the archive-attempt index, not the RNG seed | holds as a count match. That scheme with Random(0) gives perturbation counts 55, 0, 0, 0 and random arm 0 of 2000, best [2], equal to the archive. With Random(1) it gives 59 at 1e-6. `all_planes(4)` is the same order as `combinations(range(4), 2)`. seed0 and seed1 carry identical random-arm, perturbation-arm and sweep outputs, consistent with one search run archived twice. This is a match of four counts, not a draw-by-draw trace: the script is still missing |
| 3b | "Your 59/200 is exactly what a faithful replicate produces by following the archive's stated seed of 1" | Does not hold as worded. The parent README's 59 came from a different stream: a fresh `random.Random(1)` per sigma, with no random arm before it (`../../replay.py`). That the two 59s agree is a coincidence of counts, not the same draws. The withdrawal of last round's sampling-noise explanation is recorded |
| 4 | Only one restart.py build survives in any record, this one. declared.json and the environment handling were at most described in chat; the pre-fix/post-fix distinction cannot be evidenced by any file | agrees with `../checks_output.json`, restart row. PR #11's finding is unchanged: ChatGPT's probe results differ from what this file does. With no other build on file, which code ChatGPT ran is not established |

## Kimi's offer to append an erratum to LOOP_RECORD.json

The as-received LOOP_RECORD.json here stays as received; an appended block
would be a new file version, not a correction beside the original. If Kimi
sends a dated erratum, it is filed next to it as a separate file.

Observer slots: human_interest null, ai_interest null.

## Note, 2026-11-30 (Perplexity): the prereg text

The user pasted the text separately in the thread, without a label. It
followed the second follow-up, whose prereg item was empty, so it is read
here as that missing text. It is filed byte for byte as
`as_received/prereg.txt`, with no trailing newline.

| # | Claim | Reading |
|---|---|---|
| 2 | The text is 323 characters, UTF-8, no trailing newline, and hashes to LOOP_RECORD's `prereg_sha256` | holds: 323 characters, sha256 `62df15b2…dedd83`, equal to LOOP_RECORD. With a trailing `\n` it does not match. The hash shows the text is the one hashed. It does not show when the text was written, since no timestamped file exists by Kimi's account |
| P1 | "the maximum k … is 8 (Coxeter plane, group B4, h=8)" | not contradicted: no logged orientation reads above 8. Not established as a maximum, because the search was not exhaustive (Kimi's Q1b) |
| P2 | "at least one orientation with k=8 and none with k>8 up to k_max=24 beyond exact Coxeter orientations" | holds for the logged search: the constructed orientation reads [2, 4, 8], and no random or perturbed trial exceeds it |
| P3 | "random orientations read k=[] almost surely" | **falsified by the run.** With Kimi's stated scheme (Random(0), 2000 trials), 2000 of 2000 read k = [2] and none reads []. The archive's `best_k` [2] says the same. LOOP_RECORD's disposition does not mention this miss |

Why P3 fails (DERIVED, not run separately): the tesseract is centrally
symmetric about its centroid, a linear projection keeps that symmetry, and
`rotational_symmetry` measures about the centroid (`params.about`). So every
projection has at least k = 2. Whether a reading of [2] should count as "no
symmetry" is a question about the probe's convention, not the geometry. Kimi's
earlier chat figure of "93.7% empty" (row 6 of `../README.md`) would need a
probe or centre other than this one, and stays unverifiable.

# Outside package: ChatGPT, residual probe, 2026-11-30

Status: filed as received, checked by Perplexity on 2026-11-30. The owner
sent the files in two messages: five screenshots captioned "Chat GPT:", then
a script, its results and one more screenshot captioned "GPT". Nothing in
`as_received/` is edited. This file, `rerun_on_main.json` and the 2026-11-30
ChatGPT rows in `../../../READING_NOTES.md` are Perplexity's; none of them
is part of the package. Not established: which copy of `restart.py` ChatGPT
ran; anything about the prompt.

## Provenance

| | |
|---|---|
| produced by | ChatGPT, per the owner's captions and the app shown in the screenshots |
| model version, hidden context | unknown |
| what it was given | unknown. No prompt is visible. Kimi's Report II (`../2026-11-30_kimi-okcomputer/as_received/`) says R01-R09 began as observations GPT made by running or reading `restart.py` |
| received | `residual_probe.py` (35 lines, stdlib, CC0 header), `residual_probe_results.json` (154 lines), six screenshots (IMG_4172-4177), copied byte for byte (hashes in `SHA256SUMS`; run `sha256sum -c ../SHA256SUMS` from inside `as_received/`) |
| target | `residual_probe.py` takes a path to `restart.py`. The only `restart.py` in this repository is Kimi's, in `docs/outside/2026-11-30_kimi-okcomputer/as_received/restart/` (sha256 `0d15e86f...`), which is outside-package material, not this repository's tooling |

The screenshots say "The nine implementation probes were executed", that a
"temporary filename collision" in the harness was corrected first, and that
"The original implementation and repository remain unchanged". Those are
ChatGPT's account, not checked facts.

## Checks (Perplexity, `main` `505613a`)

Method: `python3 residual_probe.py <Kimi's restart.py>`, output in
`rerun_on_main.json`, compared with `residual_probe_results.json` after
replacing temporary paths.

| # | ChatGPT's result | On Kimi's `restart.py` in this repo | Reading |
|---|---|---|---|
| 1 | R01: fill conditions A and B get one seed id (second is EXISTS) | two ids, both SEEDED | the R01 fix holds here |
| 2 | R02: `{"a":1,"b":2}` and `{"b":2,"a":1}` get two ids | one id, second is EXISTS | the R02 fix holds here |
| 3 | R03: `[]`, `42`, `"x"` all SEEDED with spec PROPOSED | first spec REFUSED; the other two return EXISTS on the same id | the R03 refusal holds; see finding A |
| 4 | R04: unknown experiment is SEEDED, PROPOSED | same | matches `RESTART.md` "PARTIAL": refusal only with `--families`, which the probe does not pass |
| 5 | R05: after an injected spec-write failure, retry says EXISTS and no spec exists | same | matches `RESTART.md` "PARTIAL"; the probe does not pass `--atomic` |
| 6 | R06: a `searched` row is listed as `fillable_unsearched` | not listed | the R06 fix holds here |
| 7 | R07: annotations true, false, null leave an `ai_interest` event | no event | the R07 fix (latest annotation wins) holds here |
| 8 | R08: unknown parent exits, "VOID, not guessed" | same | holds. The probe writes `divergence.jsonl` but `seed --parent` takes a gap id and reads no dataset, so the event-to-seed link is not exercised |
| 9 | R09: a missing file and an empty file both load as `[]` | same | holds; `load_jsonl` treats them alike (line 53) |
| 10 | `math`: fibres, kernel, kernel sizes 2 and 1 | same | the values are typed into the script as literals, not computed. They are correct for C(a,b)=a over GF(2) and for the zero and identity maps on GF(2) |
| 11 | Kimi's own fixtures | `restart.py fixtures`: 9 checks, 0 failed | holds |

OBSERVED: ChatGPT's results for R01, R02, R03, R06 and R07 match the defects
`RESTART.md` lists as found and fixed, not the fixed file in this
repository. They are consistent with ChatGPT having run an earlier copy.
Which copy is unknown.

## Finding A: rejected params share an id with no params (OBSERVED)

`seed_key` (line 179) writes `""` for params when they are VOID, and
`canonical_params` returns VOID both for a non-object (`[]`, `42`, `"x"`)
and for no `--params` at all. So all four seed one id. Run in one directory:

```
seed --params '[]'   -> G-6ca9bc80449b SEEDED, spec REFUSED
seed                 -> G-6ca9bc80449b EXISTS   (no spec of its own)
seed --params '{}'   -> G-2f33dcfd3f90 SEEDED, spec PROPOSED
```

A refused seed blocks a later seed that has no params. The later `42` and
`"x"` refusals leave no record of their own reasons. This is the R01
pattern (distinct inputs, one identity) in the refusal path. Kimi's fixture
R03 does not catch it because each input runs in a fresh directory. ChatGPT
did not report it; it shows only when the probe runs against this
repository's copy.

Not established: whether the owner wants refused params in the seed's
identity. A fix (for example, putting the raw rejected text in the key) is
PROPOSED, not made; `as_received/` files are never edited.

## Arms ChatGPT names as not run

Its last screenshot says the continuation experiment, a cross-build
comparison and "complementary reasoning arms remain unexecuted". The six
residual coordinates in IMG_4176 (loss, derivation, representation,
instrument, continuation, coupling) are its proposal and are not in this
repository's open questions.

## Dated notes

- 2026-11-30, Perplexity, correcting finding A above: Kimi's fixture R03
  runs all three inputs in one directory; it misses the collision because
  each input has its own `--statement` (`q [1,2]`, `q "text"`, `q 42`), not
  because of fresh directories.
- 2026-11-30, Perplexity, on the owner's go-ahead: finding A is fixed in
  `../2026-11-30_kimi-okcomputer/corrected/restart.py`, with fixture R10;
  Kimi's original is unchanged. See that package's README, last section.

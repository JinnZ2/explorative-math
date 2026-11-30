# Outside package: Kimi (OKComputer), 2026-11-30

Status: filed as received, checked by Perplexity on 2026-11-30 at the
owner's request ("Anything good here? Kimi got it for us"). Nothing in
`as_received/` is edited. This file and `../../../READING_NOTES.md` are
Perplexity's; neither is part of the package. Not established: that the
package's author read or ran this repository; anything about the prompt.

## Provenance

| | |
|---|---|
| produced by | Kimi, per the owner; the archive name says OKComputer. The seeded demo row records `model: "Kimi K3"` (self-reported, inside the data) |
| model version, hidden context | unknown |
| what it was given | unknown. No prompt is in the package. Report I refers to "the conversation that produced this framework"; Report II to a "GPT continuation package" (G01-G04, R01-R09, Workstreams A-F) that is not in the package |
| received | one zip attached by the owner, 2026-11-30, sha256 `9bb8cba2...7b32`; 29 members, unpacked byte for byte into `as_received/` (hashes in `SHA256SUMS`). The zip itself is not committed |
| contents | two research reports (`The-Generative-Residual-*.md`), 21 figures, `restart/` (a tool, `restart.py`, its notes, and demo data) |

The reports describe the owner's statements as a framework with a "weak",
"medium" and "strong claim" and a "prize". That framing is Kimi's. The
owner's statements in the source conversation are probes, not positions.

## Checks

Against this repository at `main` `e276e92` (Manus build) and
method-layer `main` `295d4c9` (`experimental/gap-organization/gaps.py`).

| # | package says | verdict | where checked |
|---|---|---|---|
| 1 | `restart.py selftest`: 17 checks, 0 failed | holds | ran it |
| 2 | `restart.py fixtures` R01-R09: 9 checks, 0 failed | holds (that each was "verified against the code before being fixed" is stated procedure: not checkable) | ran it |
| 3 | `demo/dataset/` is a real geometry run (10 runs, 220 outputs) | holds: `python3 -m explorative_math geometry --dimensions 2,8 --samples 8 --steps 8 --seed 0` regenerates `records.jsonl` and `manifest.json` identically | e276e92 |
| 4 | seeded rows use the `gaps.py add` schema; `gaps.py pull --tier N` reads them | holds (one extra field, `provenance`) | method-layer 295d4c9 |
| 5 | `demo/gaps_v1.jsonl` is "the 5,206-row v1 register" | holds for the count; it is an older snapshot: 4,962 rows lack the `provenance` field the current register has, and 29 ids differ. `restart.py scan` runs on the current register (44 `fillable_unsearched`, 1 `ai_interest` on a fresh dataset) | method-layer 295d4c9 |
| 6 | the divergence event is `human_interest=false` against `ai_interest=true` | the `human_interest=false` value was written by observer `demo-channel` with a reason ("expected concentration, not surprising"). It is not the owner's: both sides of the divergence come from the package's session | `demo/dataset/observers.jsonl` |
| 7 | seeded question: is the 2D dot >= 0.999 pair rate "a projection artifact", "packing-tail" | wrong about the data: the records are independent normalized Gaussian pairs (`params.sampling`), no packing or projection. The rate has a closed form: 1.42e-2 in 2D, 5.2e-11 in 8D, below 1e-40 in 32D. The flagged pair (1 in 8 pairs) has chance 0.108. The seeded spec (64 pairs) sees no 2D hit with probability 0.40; ~209 pairs give a 95 % chance of one. Ran the spec at e276e92: 0 hits in 2D, 8D, 32D | ran it; cap measure computed |
| 8 | Report I: Bloem et al. 2015, `arXiv:1504.01550`, structure/noise split is model-relative | the claim holds in Bloem, de Rooij, Adriaans, "Two problems for sophistication", ALT 2015, [doi:10.1007/978-3-319-24486-0_25](https://doi.org/10.1007/978-3-319-24486-0_25); the arXiv link is a different paper ([1504.01550](https://arxiv.org/abs/1504.01550), Pehlivan, number theory) | fetched |
| 9 | Report I: Feferman 1962, `jstor.org/stable/2264445`, reflection progressions complete for true arithmetic | the paper is Feferman, "Transfinite recursive progressions of axiomatic theories", JSL 27(3) 259-316, [doi:10.2307/2964649](https://doi.org/10.2307/2964649); the JSTOR id given does not match that DOI and did not load. The completeness statement is not checked past the abstract | searched |
| 10 | Report II: Williams and Beer 2010, nonnegative partial information atoms on a redundancy lattice | holds | [arXiv:1004.2515](https://arxiv.org/abs/1004.2515) |
| 11 | Report I: "that fusion appears to be genuinely available for coinage" | conflicts with this repository: CLAUDE.md "no word coinage" and "The carrier's term for this method has no English name. It stays unnamed here." | CLAUDE.md lines 32, 65 |
| 12 | Figure 1 (`fig_loop.png`) | arrow labels are shifted by one step: C(S) -> M(C(S)) reads "compress", M -> R reads "derive" | viewed |
| - | every other citation, figure and Report II's G/R/workstream descriptions | not checked | - |

## What reads as usable here (Perplexity's reading, PROPOSED)

- `restart.py` turns `ai_interest` marks and divergence events into seeded
  gap rows without marking anything FILLED, and works on the current
  register. It is a candidate tool for method-layer's gap-organization,
  not for this repository; it is filed here only as received.
- Report I's boundary condition (iii), "the compression's model class is
  fixed and explicit", and Bloem et al. are a published form of what
  `wythoff_residual` E1 observed (PR #6): where a compression stops moves
  with what the compression may contain.
- Report I's syzygy point (the leftover-of-the-leftover terminates in at most
  n steps) suggests a test for the Wythoff loop: is the number of
  compress / take-the-residual steps bounded by rank? Not run.
- Report II's synergy atom (partial information decomposition) is a
  candidate measure for what two builds or two observers produce jointly
  and neither alone. It needs a joint run, which is a third run, not a
  merge of the builds. Not run.

## Corrected copy of `restart.py` (Perplexity, 2026-11-30)

Added on the owner's go-ahead ("Yes please"). `as_received/restart/restart.py`
is unchanged; `corrected/restart.py` is Perplexity's copy with one fix, and
`corrected/restart.patch` is the full diff (83 lines).

- Found by rerunning ChatGPT's probe on this copy
  (`../2026-11-30_chatgpt-residual-probe/README.md`, finding A): a refused
  `--params` and no `--params` both keyed as `""`, so they shared a seed id.
- `seed_key` now keys refused params as `REFUSED:` plus their canonical
  JSON (or the stripped text when it is not JSON).
- New fixture R10: in one directory, `[]`, no params and `42` get three ids;
  ` 42 ` repeats `42`. It fails on the original (1 of 10) and passes on the
  corrected copy (10 of 10). `selftest`: 17 checks, 0 failed on both.

OBSERVED with the corrected copy: ChatGPT's probe now gives three distinct
REFUSED seeds for `[]`, `42` and `"x"`. Not established: that refused
params should be part of identity at all, rather than not seeded; this is
the narrower fix.

# Outside package: Kimi, bridge gaps, 2026-11-30

Status: filed as received, checked by Perplexity on 2026-11-30 at the
owner's request (the owner's message: "From Kimi", with five files). Nothing
in `as_received/` is edited. This file and the 2026-11-30 bridge-gaps
entries in `../../../READING_NOTES.md` are Perplexity's; neither is part of
the package. Not established: that the package's author read or ran either
repository beyond what the regenerated outputs below show; anything about
the prompt.

## Provenance

| | |
|---|---|
| produced by | Kimi, per the owner. The files name no model; `cross_map.json` and the rows say `bridge_gaps.py bridge_gaps:v0.1` |
| model version, hidden context | unknown |
| what it was given | unknown. No prompt is in the package. `BRIDGE_GAPS.md` names two repositories: `Geometric-to-Binary-Computational-Bridge` ("bridge") and this one ("em") |
| received | five files attached by the owner, 2026-11-30, copied byte for byte into `as_received/` (hashes in `SHA256SUMS`) |
| contents | `BRIDGE_GAPS.md` (notes), `bridge_gaps.py` (scanner, 598 lines, stdlib), `bridge_gaps.jsonl` (162 gap rows), `cross_map.json` (7 cross-repo links), `x2_replay_evidence.json` (one replay check). `BRIDGE_GAPS.md` refers to `run-2026-11-30/` paths and an `experiments.jsonl`; those are not in the package (the tool writes `experiments.jsonl` on `emit`) |

`BRIDGE_GAPS.md` states its own procedure ("Repos read, never edited").
That is the package's account, not a checked fact; what is checked is
below.

## Snapshot it was made from (DERIVED)

`python3 bridge_gaps.py emit --bridge-root BRIDGE --em-root EM` with
bridge `main` `4795832` and this repository at `e276e92` (main before PR #6
merged) regenerates `bridge_gaps.jsonl` (162 rows, every row equal) and
`cross_map.json` byte for byte. On today's `main` (`be439bc`) the same scan
gives 174 gaps (bridge 149, em 25). So the em half of the package describes
this repository before Q15-Q26 and runs av-ba existed. The bridge commit is
the earliest one checked, not proven to be the one read.

## Checks

| # | package says | verdict | where checked |
|---|---|---|---|
| 1 | `bridge_gaps.py selftest`: 19 checks | holds: 19/19 | ran it |
| 2 | 162 gaps: 20 EBR + 4 research gaps + 125 register claims (bridge), 13 open questions (em) | holds for the snapshot above; 174 on today's main | `emit`, `scan` |
| 3 | em's open questions are "Q1-Q14", 13 of them | wrong about the repository: there are 14 (Q1-Q14) at `e276e92`. The scanner drops Q12, whose bold title runs over two lines; `Q_HEAD` matches one line only. Silent, against the package's own note that a format change "fails loudly" | `open_questions.md` line 143; `bridge_gaps.py` line 179 |
| 4 | em's 13 questions "all carry Resolved when" | holds for those 13 (Q12 has one too). On today's main, Q19-Q26 have none: the scanner reads them falsifier ABSENT. That is a real gap in entries Perplexity wrote in PR #6 and PR #8 | `scan` on `be439bc` |
| 5 | em Q1-Q14 are "runnable now, FREE" experiments | partly: the scanner reads no Status line. Q5, Q9 and Q11 have OBSERVED runs logged (Q5 "stays OPEN"); "runnable now" means a probe is declared, not that nothing was run | `open_questions.md` |
| 6 | bridge: 251 claim ids, 104 with a falsifier, 50 PROSE | holds | `python3 claims_index.py index` in bridge `4795832` |
| 7 | the 50 PROSE claims are "the bridge's cheapest gap class: each needs a check()" | framing is Kimi's. The bridge's own tool says of them: "Not an error. Bench work nobody has run, and definitions, live here legitimately." `BRIDGE_GAPS.md` item 4 does allow "or mark it definition" | `claims_index.py prose` |
| 8 | X2: `coxeter_plane` seed 0 replays with 0 diffs at 1e-9 | holds: re-ran `run(seed=0)` on today's main, 0 diffs in `outputs` | `experiments/coxeter_plane.py`, `runs/coxeter_plane_seed0.json` |
| 9 | X2: "observer slots VOID" | wrong about the repository: `human_interest` is null, `ai_interest` holds an AI reading ("OBSERVED, tolerance 1e-6: ..."). The verdict's "observer slots VOID" clause does not hold; the replay result does | `runs/coxeter_plane_seed0.json` |
| 10 | em keeps 79 seeded run families | holds at `e276e92` | `ls runs` |
| 11 | "em has no audit layer" (only the bridge audits claims against execution) | wrong about the repository: runs carry pre-registered expectations read holds / fails, with each 'fails' kept as a next starting point; `docs/prereg/` holds pre-registrations (two from 2026-11-18, already at `e276e92`); `compare/` diffs the two builds; `DIVERGENCE_LOG.md`, `docs/calibration_ledger.md`. em has no claim register in the bridge's sense (no `CLAIMS_REGISTER.json`); that part holds | `CLAUDE.md` "status tags"; `docs/prereg/`; `compare/cross.py`; on today's main also `docs/where_a_compression_stops.md` |
| 12 | "em has no claim register, so the FAIL-class census is the deliverable" (X1) | not checked: `claims_index.py` was not run with ROOT pointed at em | none |
| 13 | bridge items 2-4, 7-9 (rejection calibration, claim_tools sweep, semantic assignment, physical reading, COBOL round trip) | not checked here beyond the rows: these are bridge proposals | bridge `experiments/experiment_bridge/` |

## Corrected copy (Perplexity, 2026-11-30)

Added on the owner's go-ahead ("Yes please"). `as_received/bridge_gaps.py`
is unchanged; `corrected/bridge_gaps.py` is Perplexity's copy with one fix,
and `corrected/bridge_gaps.patch` is the full diff (48 lines).

- `Q_HEAD` lets a bold title run over lines; titles are whitespace-joined.
- `parse_open_questions` counts lines starting `**Qn.` and raises if the
  parsed count differs, so a heading miss fails loudly, as the package's
  notes say it should.
- selftest gains one check (a two-line title): 20/20 pass.

OBSERVED with the corrected copy: em `e276e92` gives 14 open questions
(Q12 included; 163 gaps), today's `main` gives 26 (175 gaps). With PR #10's
Resolved-when lines, all 26 read DECLARED (the unmodified scanner already
reads Q19-Q26 DECLARED there; it still drops Q12). The bridge rows are
unchanged (149). Not checked: other heading shapes the count would not catch,
such as a heading whose closing `**` is missing.

## Usable items (PROPOSED, not run here)

- The scanner itself, read-only over both repositories, as a census of
  which open questions declare a resolution condition. Fix first: the
  multi-line heading miss (check 3).
  Note, 2026-11-30: fixed in `corrected/` (section above).
- "Resolved when:" bullets for Q19-Q26 (check 4), added as dated notes
  beside the entries, not as rewrites.
  Note, 2026-11-30: done in PR #10.
- The X2 replay pattern as a test over every em run family, with a declared
  list of volatile keys (timing fields such as `seconds` in
  `runs/loop_length_seed0.json.gz`). One family checked so far.

The structural reading in `BRIDGE_GAPS.md` ("the two repos independently
built the two halves of one loop") is Kimi's, and rests in part on check 11,
which does not hold.

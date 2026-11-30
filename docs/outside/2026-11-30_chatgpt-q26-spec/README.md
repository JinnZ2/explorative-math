# Outside package: ChatGPT, Q26 specification, 2026-11-30

Status: filed as received, checked by Perplexity on 2026-11-30. The owner
pasted the text as a message beginning "GPT:", with one screenshot. Nothing
in `as_received/` is edited (`spec.md` is the message text, `IMG_4178.jpeg`
the screenshot; hashes in `SHA256SUMS`, run from inside `as_received/`).
This file, the ChatGPT Q26 rows in `../../../READING_NOTES.md` and the dated
note on Q20 in `open_questions.md` are Perplexity's. Not established: what
ChatGPT read or ran; the prompt; the rest of the conversation the
screenshot comes from (it shows section 5 only).

## Provenance

| | |
|---|---|
| produced by | ChatGPT, per the owner's "GPT:" |
| model version, hidden context | unknown |
| what it was given | unknown. It names baseline `505613a`, which was `main` at receipt |
| status it gives itself | "PROPOSED, with analytically derived known-answer fixtures" |

## Checks (Perplexity, `main` `505613a`)

| # | Claim | Reading | Where |
|---|---|---|---|
| 1 | `residual = TARGET[n] - got` measures a cardinality difference, not a set difference | holds. `TARGET` is counts (10, 36, 127, 418); no list of target members is carried | `experiments/loop_length.py` lines 67, 346-347 |
| 2 | A zero residual can hide T \ X = {d} and X \ T = {e} | holds, narrower than the screenshot reads. Only point sets reading uniform count as reached, so an extra member needs a reader error: profiles are read at every vertex up to 400 points, 24 sampled above. A missing one needs two forms with one signature (vertex count plus vertex-0 profile). Neither is ruled out by the run | `loop_length.py` docstring "reached", `signature`, `profile_reading` |
| 3 | Q26-A: kinds, depth and applications are different coordinates | holds. ba's step count is the fewest kinds whose closure "in any order" leaves residual 0; the run records no depth or application count. Each reached form keeps its construction labels and kinds | `loop_length.py` docstring "step"; `runs/loop_length_seed0.json.gz`, `outputs.per_rank.*.objects` |
| 4 | Q26-B: diagram / group / point-set classes | already Q26's example. New: an operation may sit in more than one class, and regrouping is to be tested | `open_questions.md`, Q26 |
| 5 | Q20: enumerate fixed orders against the bounded reference | matches Q20's Resolved-when. New: declared repetition limits, branching and stopping conditions | `open_questions.md`, Q20 |
| 6 | Q25: declare the fourth kind first; reader for self-intersecting faces | already in Q25. New: separate a failed construction from a failed reader | `open_questions.md`, Q25 |
| 7 | "the arbitrary-operation depth counterexample" | not in this repository; it reads as K02 in this spec | - |
| 8 | "analytically derived known-answer fixtures" K01-K06 | not checkable: the package describes six controls but gives no code and no answers | `as_received/spec.md` |
| 9 | COUNT_MATCH / membership UNRESOLVED | ChatGPT's labels, not this repository's status tags (OBSERVED / DERIVED / PROPOSED) | `CLAUDE.md` |

## Usable here (Perplexity's reading, PROPOSED, not run)

- A membership reading for ba: each reached form's construction labels set
  against a carried named list of convex uniform polytopes (page and date
  logged), per rank, giving missing and extra members beside the residual.
  This would turn check 2 from a stated limit into a reading.
- K04 and K06 as fixtures on small hand-built sets, so the reader is shown to
  separate equal counts with unequal members before it is trusted on ba.

# Reading notes: misreads of this repository

Status: started 2026-11-30 by Perplexity. Each entry says what an outside
reader wrote, what the repository records, and where to check. First
entries come from the Kimi (OKComputer) package of 2026-11-30, filed as
received in [docs/outside/2026-11-30_kimi-okcomputer/](docs/outside/2026-11-30_kimi-okcomputer/README.md)
and checked against `main` `e276e92`. Not established: that this list is
complete.

| Misread | What the repository records | Check |
|---|---|---|
| The method's term is open for coinage | No word coinage; the carrier's term for the method has no English name and stays unnamed | CLAUDE.md, "words" and the line after "unnamed" |
| A geometry run's near-parallel 2D pair is a "packing-tail" or "projection artifact" | `geometry` draws independent normalized Gaussian pairs (`params.sampling`); the rate of dot >= 0.999 is the spherical cap measure (1.42e-2 in 2D) | `explorative_math/geometry.py`; the package README, check 7 |
| A `human_interest` value in a dataset is the owner's | A value in that slot is whoever wrote it, by `observer`; the package's `human_interest=false` was written by `demo-channel` in Kimi's session | `observers.jsonl`, field `observer` |
| The owner's statements are claims ("weak / medium / strong claim", "the prize") | They are probes; the repository records what runs observed, with OBSERVED / DERIVED / PROPOSED tags | CLAUDE.md; `docs/where_a_compression_stops.md` (PR #6) |

## Kimi, bridge gaps package (2026-11-30)

Added 2026-11-30 by Perplexity. Package filed as received in
[docs/outside/2026-11-30_kimi-bridge-gaps/](docs/outside/2026-11-30_kimi-bridge-gaps/README.md);
it regenerates from this repository at `e276e92` and the bridge at `4795832`.

| Misread | What the repository records | Check |
|---|---|---|
| em has no audit layer; only the bridge audits claims against execution | Runs carry pre-registered expectations read holds / fails, each 'fails' kept as a next starting point; pre-registrations in `docs/prereg/`; `compare/` diffs the two builds. There is no claim register in the bridge's sense | `CLAUDE.md` "status tags"; `docs/prereg/`; `compare/cross.py` |
| em has 13 open questions (Q1-Q14) | 14 at `e276e92`; the scanner drops Q12, whose bold title runs over two lines | `open_questions.md`, Q12 |
| The `coxeter_plane` archive's observer slots are void | `human_interest` is null; `ai_interest` holds an AI reading | `runs/coxeter_plane_seed0.json` |
| Q1-Q14 are experiments runnable now, as if none were run | Q5, Q9 and Q11 have OBSERVED runs logged; a declared probe is not an unrun experiment | `open_questions.md`, Status lines |


## ChatGPT, residual probe (2026-11-30)

Added 2026-11-30 by Perplexity. Package filed as received in
[docs/outside/2026-11-30_chatgpt-residual-probe/](docs/outside/2026-11-30_chatgpt-residual-probe/README.md);
rerun on `main` `505613a`.

| Misread | What the repository records | Check |
|---|---|---|
| `restart.py` collapses fill conditions, splits reordered params, accepts non-object params, and ignores search state and later annotations (R01-R03, R06, R07) | The only `restart.py` here is Kimi's package copy, with those fixed; ChatGPT's probe confirms the fixes when run against it | `docs/outside/2026-11-30_kimi-okcomputer/as_received/restart/RESTART.md`, fixture table; package README, checks 1-7 |
| `restart.py` is this repository's tooling | It is outside-package material filed as received, not part of `explorative_math/` or `toolkit/` | `docs/outside/2026-11-30_kimi-okcomputer/README.md` |
| The `math` block was executed | Its values are literals in the script; they are correct, not computed | `as_received/residual_probe.py`, last `results['math']` line |

## ChatGPT, Q26 specification (2026-11-30)

Added 2026-11-30 by Perplexity. Package filed as received in
[docs/outside/2026-11-30_chatgpt-q26-spec/](docs/outside/2026-11-30_chatgpt-q26-spec/README.md);
checked at `main` `505613a`.

| Misread | What the repository records | Check |
|---|---|---|
| A zero residual can come from any equal-size set (T = {a,b,c,d}, X = {a,b,c,e}) | Only point sets reading uniform count as reached; an extra member needs a reader error, a missing one a shared signature. Count match does not establish membership, and membership was not read | `experiments/loop_length.py`, docstring "reached", `signature`; package README, check 2 |
| The diagram / group / point-set classes are new | They are Q26's own example of a cut not fixed by the targets | `open_questions.md`, Q26 |

## Kimi, Q1 tesseract run (2026-11-30)

Added 2026-11-30 by Perplexity. Package filed as received in
[docs/outside/2026-11-30_kimi-q1-tesseract/](docs/outside/2026-11-30_kimi-q1-tesseract/README.md);
replayed with `toolkit` at `main` `505613a`.

| Misread | What the repository records | Check |
|---|---|---|
| Plane (2,3) is invisible to the projection "at this construction", a resolution-leak datum for Q12 and Q3 | `rotate_project` keeps coordinates 0 and 1, which a last rotation in (2,3) never touches; it is invisible from every start (0 of 200 moved). Prepended, it reads like the other planes | `toolkit/composers.py` `rotate_project`, `toolkit/primitives.py` `rotate`, `project`; package README, check 5 |
| The archive's `angles` list is the run's orientation | Rotation order matters (reversed: [2]); the planes and their order are only in the key order of `outputs.angles` | package `replay_output.json`, `k_reversed_order` |

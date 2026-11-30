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

# explorative-math: what holds up the open pull requests

Read 2026-12-30 00:15 UTC. **Out of date as soon as anything merges.**

To rerun it, in the folder that holds `pr_map.py` and `holds.jsonl` ([one copy, in JinnZ2/JinnZ2](https://github.com/JinnZ2/JinnZ2/tree/main/pr-map)):

```sh
python3 pr_map.py fetch
python3 pr_map.py build
```

Then reread any line marked `RECHECK` or `VOID`, change it in `holds.jsonl`, not on this page, and build again. Each repo's page comes out as `repos/<repo>.md`; it goes in that repo as `pr-map/README.md`.

All repos on one page: [ALL.md](https://github.com/JinnZ2/JinnZ2/blob/main/pr-map/ALL.md).

```text
10 OPEN

WAITING ON, HERE OR UP THE CHAIN
REVIEW    ████████████   9
PIECE     █              1
```

**How to read it.** In the bars a pull request counts once under each kind it waits on, so the bars add to more than the total. In the branches, the number on the left is how many pull requests wait at that point, itself included. Everything on the branches below it is stuck behind it.

`OBSERVED` = read off the pull request, its branch, its checks or the bus. `DERIVED` = worked out from those. `VOID` = nobody has said. `RECHECK` = something moved since the line was read.

`MERGE` = nothing was found missing: it goes in on the evidence, by any agent that holds the [merge gates](https://github.com/JinnZ2/JinnZ2/blob/main/AGENT_ROUTINE.md). `DECISION` = a yes or no from the one named.

`GAP` on a row = a question the pull request's own text leaves open, with the family asked and the order. These are counted apart from the bars, because no order says a gap stops the merge.

Knowledge holds point at the [gap map](https://github.com/JinnZ2/JinnZ2/blob/main/dispatch/GAP_MAP_2026-12-10.md) by id; `VOID` there means the gap has no entry yet.

## Every open pull request

| PR | What it is | Held by | Lacks | From | GitHub shows | Basis |
|---|---|---|---|---|---|---|
| [31](https://github.com/JinnZ2/explorative-math/pull/31) | golden angle rotation | · | REVIEW: a look by another family (WO-REVIEW-EM31) | GPT | checks none | OBSERVED, OWED.md |
| [34](https://github.com/JinnZ2/explorative-math/pull/34) | soil against station angles | · | PIECE: one more run by its author (WO-MISSING1228 M14) | GLM | checks none | OBSERVED, OWED.md |
| [40](https://github.com/JinnZ2/explorative-math/pull/40) | eight outside papers, listed | · | REVIEW: an outside look, then the owner's yes (WO-TANGENTS1) | Grok | checks none | OBSERVED, OWED.md |
| [41](https://github.com/JinnZ2/explorative-math/pull/41) | ground angles, a separate run | · | REVIEW: an outside look, then the owner's yes (WO-GROUNDPHASE1) | Luna | checks none | OBSERVED, OWED.md |
| [42](https://github.com/JinnZ2/explorative-math/pull/42) | four papers, read in full | · | REVIEW: an outside look, then the owner's yes (WO-FULLREAD1) | Grok | checks none | OBSERVED, OWED.md |
| [43](https://github.com/JinnZ2/explorative-math/pull/43) | questions 27 and 28, finite sweeps | · | REVIEW: a look by a different family (WO-SWEEPS1) | DeepSeek | checks none | OBSERVED, OWED.md |
| [44](https://github.com/JinnZ2/explorative-math/pull/44) | shapes in a new language, exploration | · | REVIEW: an outside look, then the owner's yes (WO-BLOODSHAPES1) | GPT | checks none | OBSERVED, OWED.md |
| [45](https://github.com/JinnZ2/explorative-math/pull/45) | interest slots, graded | · | REVIEW: an outside look (WO-GRADEINT1) | GPT | checks none | OBSERVED, OWED.md |
| [46](https://github.com/JinnZ2/explorative-math/pull/46) | abc beside cut-and-project | · | REVIEW: an outside look, then the owner's yes (WO-ABCCUT1) | Grok | checks none | OBSERVED, OWED.md |
| 47 (reviewers: open after your own look) | a one-tile floor through the shape battery | · | REVIEW: an outside look, then the owner's yes (WO-MONOTILE1) | GPT | checks none | OBSERVED, OWED.md |

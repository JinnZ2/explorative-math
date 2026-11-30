Status: v0.1, co-authored, 2026-11-30. Implemented in restart.py (scan / seed / spec / children / selftest — 17 checks, 0 failed; fixtures R01–R09 — 9 checks, 0 failed). NOT established: that a candidate event should open a gap; that a PROPOSED spec's params fit its fill condition; that any seeded gap will be filled. A scan or search hit never sets FILLED; audit does (register rule, unchanged).

# restart: the loop's last verb

```
reads    gaps register (gaps_v1.jsonl / native.jsonl)     marks, not findings
         explorative_math dataset (records/observers/divergence.jsonl)
writes   native.jsonl    NATIVE gap rows, identical schema to `gaps.py add`
         specs.jsonl     PROPOSED experiment specs (or REFUSED records)

pipeline: scan → seed → spec → run → annotate → divergence → scan …
```

## Event kinds (scan)

```
fillable_unsearched   OBSERVED   fill_condition set AND never searched
                                 (search_state VOID and last_searched VOID)   [R06]
state_change          OBSERVED   audit set FILLED / PARTIAL — what does the fill open?
divergence            DERIVED    divergence.jsonl event opened/changed, rule named per row
ai_interest           OBSERVED   LATEST annotation for (entry, ai_interest) is true   [R07]
                                 (replay rule: latest_annotation_wins:v0, named in evidence)
```

All four are candidates. `scan` never seeds; `seed` is a decision and is attributed
(raised_by channel, model, session) at the moment it is made.

## What an AI consumer needs (design contract)

```
1  one entry point, complete --help; JSONL on stdout, chatter on stderr
2  deterministic ids (sha256 of parent|statement|experiment|canon(params)|fill_condition)
   → seed is idempotent: re-running appends nothing, returns {"status":"EXISTS"}
   → the fill condition is part of identity: same question + different
     fill condition = a different investigation, survives          [R01]
   → params are canonicalized (sort_keys): key order/whitespace
     never affect identity                                          [R02]
3  no silent inference: edges are read-time DERIVED with a named method;
   spec params are caller-supplied JSON objects or VOID —
   arrays/numbers/strings REFUSE, never guessed from prose           [R3]
4  append-only: parent rows never mutated; opens_next = inverse of
   provenance.reconstructs (and native_fields.restart_from for
   event-sourced seeds), computed by `children`, labeled DERIVED      [R08]
5  VOID discipline: empty → null, never dropped, never invented
6  provenance at write time: raised_by is a channel/context, never a name
7  refusal is data: missing family, unknown family (with --families),
   or invalid params each leave a REFUSED record with a named reason  [R04]
8  write staging: --atomic stages both rows in one tmp file before
   appending; an interrupted write leaves the tmp as a recovery
   record with the failed pair replayable                            [R05]
```

## Row additions vs `gaps.py add`

```
blocked_by: [parent]                  the seed waits on the gap it restarts from
reconstructs: <parent id>             register-row parents: a restart edge
native_fields.restart_from: <id>      divergence-event parents (events live in
                                      datasets, not registers; R08)          [R08]
specs.jsonl                           new file; one row per seed, S-<same hash> id
spec.family_validated                 true only when --families was supplied   [R04]
```

Everything else is the gaps.py add schema verbatim, so the existing register
tooling reads seeded rows without changes:

```
GAPS_REG=gaps_v1.jsonl GAPS_NATIVE=native.jsonl python3 gaps.py pull --tier N
```

## Fixture table (fixtures R01–R09, external review 2026-11-30)

```
R01  seed id omitted fill condition      FIXED     fill condition now in seed key
R02  raw JSON text identity              FIXED     canonical json.dumps(sort_keys)
R03  non-object JSON params              FIXED     arrays/numbers/strings REFUSE
R04  unknown experiment families         PARTIAL   REFUSES when --families supplied;
                                                  else PROPOSED + family_validated=false
R05  two-file write                      PARTIAL   --atomic tmp-stages the pair;
                                                  two appends remain non-transactional
R06  search-state semantics              FIXED     searched rows excluded from
                                                  fillable_unsearched
R07  stale positive annotations          FIXED     latest_annotation_wins:v0 (same
                                                  replay rule the repo itself uses)
R08  event→seed identifier               FIXED     native_fields.restart_from carries
                                                  the divergence id; children follows it
R09  missing-input detection             VERIFIED  unknown parent exits; nothing written
```

## Demo (demo/)

```
demo/gaps_v1.jsonl   the 5,206-row v1 register
demo/dataset/        real geometry run (10 runs, 220 outputs) + 2 annotations
                     + 1 divergence event (human=false vs ai=true)
demo/native.jsonl    1 seeded row (rebuilt with v0.1; parent = divergence event)
demo/specs.jsonl     its PROPOSED spec, family-validated
```

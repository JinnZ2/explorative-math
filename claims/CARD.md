# Claims card: study-aperture's checks applied to exploratory geometry

**Status: PROPOSED.** `claims/check.py` passes its own tests
(`tests/test_claims_check.py`) within tested scope, and the seeded record
`claims/claims.json` checks VALID · INCOMPLETE. **Not established:** that the
vocabulary is complete for shape searches, that the ceiling rules catch every
overclaim, or that any run not bound here is correct. Co-authored, CC0.

## Why

study-aperture grades claims made by papers: what supports each claim, how far
each source was read, how independent the checks are, and which decisions are
still open. Shape searches make claims too (a chain closes, an equation holds
on every plane, nothing was found under some bound), and the same checks can be
run on them. This card sets the two side by side and adds one thing that
mathematics needs and papers don't: **the number field a claim holds in**.

## Map

```text
study-aperture                  here                                         slot in claims.json
──────────────────────────────────────────────────────────────────────────────────────────────
status OBSERVED/DERIVED/PROP.   same words, same meaning                       status
claim support (closed set)      same set, reused, no new words                 support
read-depth ceiling (Card 07)    arithmetic tier caps the claim:                tier + kind
                                  IDENTITY needs EXACT          else FLAGGED
                                  NONE_FOUND on any tier needs sampling,
                                    grade <= PARTIALLY_SUPPORTED else FLAGGED,
                                    unless EXACT + exhaustive search
                                  PROPOSED (not run) carries no grade
                                  FLOAT + SUPPORTED needs a tolerance
lab evidence hash-bound         every claim binds to a run file by sha256       bindings
  (labref)                        + JSON key path + expected value; a changed
                                  run file is a violation, not a silent update
Card 03 independence            SAME_BUILD · SECOND_BUILD · INDEPENDENT_CODE ·  independence
                                  CROSS_FAMILY_RERUN · SAME_FAMILY_RERUN;
                                  a route counts only with a family from a
                                  closed set (not the writer's), a return held
                                  here by sha256 that names the route's work
                                  order, one route per return; each family once; SUPPORTED with no counted
                                  route = FLAGGED; UNDECLARED = not independent
error types E1-E4               same four, reused                              error_types
decisions D1...                 same states; RESOLVED needs answer AND by      decisions
incompleteness printed first    same; UNDECLARED kept as a value, never filled report order
(new) number field              Q · Q(phi) · Q(sqrt2,sqrt3) · Q(zeta_N) ·       field
                                  Q(cos 2pi/9) · R_float
(new) field move                a claim carried from one field to another       from_field +
                                  names both and says how (the partial carried    transfer_note
                                  back in); no note = violation
(new) dropout log               where a pattern drops out, with its N, kept     dropouts
                                  as data; an entry with kept: false = violation
```

Why the field tag carries weight: `cos(2 pi / N)` lives in a field whose
degree over Q is phi(N)/2 (Euler phi). Whether a regular N-gon is
constructible, whether a value can be written with square roots only, and
which leftovers a computation has to carry all follow from that field. A
claim that names its field says which of those rules applies. `exact/cyclo.py`
and `exact/zphi.py` are where those fields are computed here.

## Checks of this checker

- 2026-12-05, PR #21 head 61f84f0: Indus (Sarvam AI) and Kimi K3.1 each reran the suite and
  the planted breaks (hash change, IDENTITY on FLOAT): MATCH. Indus found three holes and
  Kimi found one of the same: the NONE_FOUND ceiling applied only to tier SAMPLED; an
  UNDECLARED independence route hid the gap and suppressed the flag; status PROPOSED could
  carry SUPPORTED. All three fixed in the next commit, each with a test. The work order
  named Grok; Grok's return had not arrived, so the routes are recorded as Indus and Kimi.
- 2026-12-05, Grok (xAI), head not stated in the return: check.py output and planted breaks
  MATCH; suite run on a partial tree (411 tests, 5 failures, 28 errors from missing files),
  so the suite result is not a check. Grok noted SUPPORTED with an empty independence list
  was listed as incompleteness but not FLAGGED: same state as hole 2, fixed with a test.
  Attribution (corrected 2026-12-05 after Kimi WO-K5): Indus's WO-GR4 return showed both
  cases side by side (empty list -> incompleteness line, no flag; one explicit UNDECLARED
  route -> nothing) and named the UNDECLARED case as the hole; it used the empty-list case as
  the baseline and did not name its missing flag. Grok named the empty-list case as a gap.
  So: fix 2 from Indus + Kimi; fix 4 from Grok, on a case already visible in Indus's output.
  Indus's full return is held in the session record, not filed in this repo; the PR #21
  comment summarises it.
- 2026-12-05, Indus at 7d4df81: suite 598 OK; all four fixes re-run with Indus's own claims:
  fixed. Merged as #21. Suite evidence at 61f84f0: Indus 591 OK and Kimi 591 OK (full
  head 61f84f0e47ac); Grok's 411-test run was on a clone missing files and is not counted.
- 2026-12-05, Kimi K3.1 and Grok (xAI) at 7d4df81: Kimi suite 598 OK, all four fixes with its own
  probes; Grok claims tests 28 OK, fixes 1 and 4 with its own probes, full suite not rerun.
- Residual (Indus): tier EXACT + sampling.method "exhaustive" lifts the NONE_FOUND ceiling on a
  declared word; the checker does not verify the search. Consistent with declare-and-bind, so
  kept, but now listed as incompleteness on every such claim. A SUPPORTED grade still needs an
  independent route, so the word alone does not carry it.

## Open gaps in this checker (recorded, not built)

- ~~Independence routes carry no family field~~ built 2026-12-06 after Indus's notes: each
  route names `family`, `head_sha` and `return` {path, sha256}. Live result: C1 counts the
  Indus probe only. The Grok WO-GR3 route stays listed, not counted: that return was pasted
  in chat and exists here only as Claude's summary in a PR comment, which is the near-miss
  Indus named (WO-GR4 was also nearly credited to Grok). Not checked: that a `family`
  string is true; it is a label the owner's routing supplies, and the held return is what
  a reader can open.
- GPT WO-GR12 (2026-12-06) at a461a5a: three routes counted that should not have: a
  lower-case alias of a family (counted twice), the writer's family in lower case
  (counted as independent), and a held return handed to a route it did not belong to.
  Now: families from a closed set (alias = vocabulary violation); the route's
  `work_order` must appear in the return's text; one return backs one route. Still
  open, same class as formula-audit's held copies: a return's attribution cannot be
  authenticated by code (the Indus probe names WO-I2 in its own docstring; the runner's
  name appears only in Claude's staging header). Every counted route says so.
- Kimi WO-K10 (2026-12-06) at b034063: all GR12 cases MATCH; new: a route rejected early
  never registered its return, so another route reused it and counted. Now every route's
  return is registered before any route is judged; a return backing two routes is a
  violation and neither counts.
- GPT WO-GR13 (2026-12-06) at 2b85184: all earlier cases MATCH; new: the writer set was
  built per claim from SAME_BUILD fields, so blanking that field let an ANTHROPIC witness
  count. Now the record declares `writer_family` (closed set, required), joined with every
  SAME_BUILD family in the record.
- Grok 4.5 WO-X2 (2026-12-06) at a3a7baf: steps 1-4 MATCH; new: a copy of a held return
  with the work-order string appended, rehashed, counted for the XAI route. Now a counted
  return must be filed: under docs/outside/<filing>/ and listed by hash and name in that
  filing's SHA256SUMS. A forger must then also edit a filing manifest, a visible change in
  history; code does not read history, so the counted line still says attribution is not
  authenticated.
- The route vocabulary has no slot for an independent source-and-code check that does not
  rerun anything. Such checks go in `reviews` (not counted as independence) until a word
  that already exists is found for it; none is coined here.
- tests/test_claims_check.py mutates the live record (`decisions[0]` etc.); an isolated
  fixture record would decouple the tests from the live claims (Indus, minor).

## Commands

```sh
python3 claims/check.py              # report; exit 0 VALID, 1 violations
python3 claims/check.py --strict     # exit 3 when FLAGGED (valid, not clean)
python3 -m unittest discover -s tests -p "test_claims_check.py"
```

## Seeded claims (2026-12-05)

- **C1** spherical eq 5.1 holds in bounded cross-multiplied form on every plane of the
  N=24 (1, 7, 12) chain, tol 1e-9 (on the 90-degree plane the tangents are undefined; only
  the bounded form is asserted there). Corrected 2026-12-05: the first text named the flat
  equation tan(n theta) = n tan(theta), which is Coxeter's eq 6.1, not 5.1.
  FLOAT, R_float, SUPPORTED; three routes (same build, Indus's own code, Grok
  rerun). Bound to `runs/spherical_anchor_seed0.json`.
- **C2** the three other 6D 5-cell chains stay UNDETERMINED; their dropouts
  are logged with N.
- **D1** "4-simplex" vs "5-simplex" wording (PR #20): RESOLVED 2026-12-05 by evidence from two
  families (Coxeter p.388, read by Kimi and by Indus): "4-simplex" / "5-cell" in derived text;
  received files stay verbatim.
- **D2** lift C1 to EXACT in Q(sqrt2,sqrt3) via `helix_isoclinic.py`: DETECTED.

## In progress (additions, not built)

These are open projects. Their slots exist in every claim and stay `null`;
the checker lists a filled slot as incompleteness until the route is built.

```text
P1  narrative intake        claims that arrive spoken or written as prose     narrative_source
                            (oral accounts, verbal tech descriptions) are
                            condensed to a claim record; the source is kept
                            verbatim beside it, never edited
P2  Lojban round trip       the condensed claim is put into Lojban place      lojban_form
                            structure, so each slot (what, from what, under
                            what condition, by what measure) is explicit and
                            an empty slot shows; then back to numerics
P3  COBOL record            the numeric form is carried as a fixed-field      cobol_record
                            COBOL record, so the exact equation and every
                            field's width and precision are declared, not
                            inferred
```

Prior work to build on, in JinnZ2/Geometric-to-Binary-Computational-Bridge:
`experiments/experiment_bridge/` (an audited notebook, explicitly **not** a
working NCM-Lojban-COBOL integration; its README and AUDIT.md say what is
usable). The Lojban word-slot reference there (`raw/lojban_wordslot_reference.json`,
30 place-structure rows, 11 evidential rows) is the starting table for P2.
Nothing in P1-P3 is claimed to work yet.

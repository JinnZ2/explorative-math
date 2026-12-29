# Blood Shapes Exploration (2026-12-29)

EXPERIMENTAL / NOT USABLE NOTICE
Status: EXPERIMENTAL / NOT USABLE until the sky-season test holds.
(The owner, voice, 2026-12-29: "we need to wait for it to be able to hold up
to the sky seasons".)
Nothing in this document or in `experiments/blood_shapes/` is a claim that the
Blood programming language works, is complete, or is safe for production.
Blood's own repository README marks it early pre-alpha with known gaps in its
ownership checker and unaudited cryptography/TLS. This note only borrows
structural shapes from Blood's public documentation and stdlib, tests them
against the Sky-Season Test, audits human conventions baked into Blood's
stdlib, and maps them against existing JinnZ2 repositories and a small
stdlib-only Python prototype.
No Blood compiler, runtime, or source code is installed or vendored here.
License: CC0 1.0 Universal (co-authored: JinnZ2 + Perplexity).

---

## Context and Read-Depth Ledger

Requested 2026-12-29 from Claude on the JinnZ2 bus for the owner.
Every claim about Blood below carries an explicit read-depth tag:
FULL, ABSTRACT, SNIPPET, or NOT REACHED.

Sources inspected for Blood (anomalyco/blood, snapshot v0.0.26 as stated in
skills/blood/SKILL.md):

- https://github.com/anomalyco/blood (README.md)
  Read depth: FULL
- https://blood-lang.org (landing page)
  Read depth: FULL
- https://github.com/anomalyco/blood/blob/dev/docs/guide/ownership.md
  Read depth: FULL
- https://github.com/anomalyco/blood/blob/dev/docs/features/ownership-spec.md
  Read depth: FULL
- https://github.com/anomalyco/blood/blob/dev/docs/guide/language.md
  Read depth: FULL
- https://github.com/anomalyco/blood/blob/dev/docs/guide/effects.md
  Read depth: FULL
- https://github.com/anomalyco/blood/blob/dev/docs/guide/testing.md
  Read depth: FULL
- https://github.com/anomalyco/blood/blob/dev/docs/guide/traps.md
  Read depth: FULL
- https://github.com/anomalyco/blood/blob/dev/pkg/verify/README.md
  Read depth: FULL
- https://github.com/anomalyco/blood/blob/dev/docs/invariants.md
  Read depth: FULL
- https://github.com/anomalyco/blood/blob/dev/skills/blood/SKILL.md
  Read depth: FULL
- https://github.com/anomalyco/blood/blob/dev/skills/blood/references/language.md
  Read depth: SNIPPET (about 94% read; 614 of 10,614 tokens truncated mid-Services section)
- https://github.com/anomalyco/blood/blob/dev/docs/blood-defaults.md
  Read depth: SNIPPET (lines 1-90)
- https://github.com/anomalyco/blood/blob/dev/std/time.blood
  Read depth: SNIPPET (lines 1-400)
- https://github.com/anomalyco/blood/blob/dev/pkg/time/README.md
  Read depth: FULL
- https://github.com/anomalyco/blood/blob/dev/std/sys.blood
  Read depth: SNIPPET (Clock service and Clock.Live lines 1-138)
- https://github.com/anomalyco/blood/blob/dev/std/math.blood
  Read depth: SNIPPET (lines 1-100)
- https://github.com/anomalyco/blood/blob/dev/pkg/math/README.md
  Read depth: SNIPPET (lines 1-60)
- https://github.com/anomalyco/blood/blob/dev/std/num.blood
  Read depth: SNIPPET (lines 1-80)
- https://github.com/anomalyco/blood/blob/dev/std/text.blood
  Read depth: SNIPPET (lines 1-60)
- https://github.com/anomalyco/blood/blob/dev/std/unicode.blood
  Read depth: SNIPPET (lines 1-60)
- https://github.com/anomalyco/blood/blob/dev/pkg/decimal/README.md
  Read depth: SNIPPET (lines 1-40)
- https://github.com/anomalyco/blood/blob/dev/std/parse.blood
  Read depth: SNIPPET (lines 1-50)
- https://github.com/anomalyco/blood/blob/dev/std/mem.blood
  Read depth: SNIPPET (lines 1-40)
- https://github.com/anomalyco/blood/blob/dev/std/tasks.blood
  Read depth: SNIPPET (lines 1-40)
- https://github.com/anomalyco/blood/blob/dev/std/bigint.blood
  Read depth: NOT REACHED (presence confirmed via std/ directory listing)
- https://github.com/anomalyco/blood/blob/dev/std/text/case.blood
  Read depth: NOT REACHED (named in std/text.blood header comment)
- https://github.com/anomalyco/blood/blob/dev/docs/compiler-workflow.md
  Read depth: NOT REACHED
- Blood compiler source code under compiler/ and pkg/verify/*.blood
  Read depth: NOT REACHED (docs and selected stdlib headers only; no compiler
  code audited or run)

JinnZ2 repositories inspected (read-only via GitHub API, 2026-12-29):

- https://github.com/JinnZ2/formula-audit (README.md, glyph/glyph_operator.py, directory listings)
  Read depth: SNIPPET (top 120 lines of README.md, top 70 lines of glyph/glyph_operator.py)
- https://github.com/JinnZ2/study-aperture (README.md, directory listing)
  Read depth: FULL (README.md)
- https://github.com/JinnZ2/method-layer (README.md, directory listing)
  Read depth: SNIPPET (top 120 lines of README.md)
- https://github.com/JinnZ2/shape-index (README.md, directory listing)
  Read depth: FULL (README.md)
- https://github.com/JinnZ2/PhysicsGuard (README.md)
  Read depth: SNIPPET (top 60 lines of README.md)
- https://github.com/JinnZ2/Rosetta-Shape-Core (GLYPH_METHOD.md)
  Read depth: SNIPPET (top 80 lines of GLYPH_METHOD.md)

---

## Map: Blood Pieces to JinnZ2 Repository Tools

### 1. Ownership and Borrowing

What Blood's docs say it does:
- Compile-time ownership checking with no garbage collector and no lifetime
  parameters (FULL, https://github.com/anomalyco/blood ; FULL,
  https://blood-lang.org).
- One writer or many readers: parameters default to read borrows (`x: T`),
  `mut x: T` takes an exclusive borrow, `move x: T` transfers ownership, and
  `view T` / `[T]` hold non-owning views whose origins the checker infers
  across function summaries (FULL,
  https://github.com/anomalyco/blood/blob/dev/docs/guide/ownership.md ; FULL,
  https://github.com/anomalyco/blood/blob/dev/docs/features/ownership-spec.md).
- Zero-RC 24-byte `buf<T>`/`Vec<T>` and `str` (up to 23 bytes inline), 8-byte
  `Box<T>`, and uniquely owned recursive enum cells; atomic reference counting
  is restricted to explicit `Shared<T>`, `Channel<T>`/`Sink<T>`, and
  `std.sys.Waker` (FULL,
  https://github.com/anomalyco/blood/blob/dev/docs/guide/ownership.md ; FULL,
  https://github.com/anomalyco/blood/blob/dev/skills/blood/SKILL.md).
- Linear types (`linear struct` / `linear enum`, e.g., `std.os.Fd`,
  `Shared<T>`, `Task<T, E>`) must be consumed exactly once (`linear_not_consumed`),
  unwound in reverse by `defer`/`errdefer` on structured exits (FULL,
  https://github.com/anomalyco/blood/blob/dev/docs/guide/ownership.md).
- Checker caveats documented by Blood itself:
  * README warns explicitly: "The ownership checker has known gaps." (FULL,
    https://github.com/anomalyco/blood).
  * `ownership-spec.md` states rules 1-14 and 16 are built, while rule 15
    (storing capturing closures in locals/fields) is a design that is not built
    yet (FULL,
    https://github.com/anomalyco/blood/blob/dev/docs/features/ownership-spec.md).
  * `traps.md` documents runtime `use_after_free` and `double_free` traps,
    `O(N^2)` deep-cloning on `match move` over implicitly recursive enums, and
    `view_escapes` when doing generic `.clone()` through `get_view` (FULL,
    https://github.com/anomalyco/blood/blob/dev/docs/guide/traps.md).

Nearest JinnZ2 repo tool:
- VOID for compile-time memory ownership / borrow checking.
- Conceptual neighbor only (physical-resource conservation, not memory):
  `JinnZ2/formula-audit` (`physical_base/`) and `JinnZ2/PhysicsGuard` check
  conservation / physical-unit accountability rather than heap pointers.

Where they differ:
- Blood's ownership system tracks heap allocation lifetimes, aliasing, and
  single-use linear handles in a native/Wasm compiler.
- JinnZ2 tools operate in stdlib Python on physical quantities, claims, and
  audit records; no JinnZ2 repo checks pointer aliasing or memory deallocation.
- The borrowable shape for JinnZ2 is linear single-consumption accounting
  (a conserved quantity cannot be spent twice or silently dropped), not memory
  layout.

---

### 2. Refinement Types

What Blood's docs say it does:
- `where` constrains the values a type accepts, e.g.,
  `type Month = u8 where self >= 1 && self <= 12` (FULL,
  https://blood-lang.org) and
  `type Percent = u64 where self <= 100` (FULL,
  https://github.com/anomalyco/blood/blob/dev/docs/guide/language.md).
- Over an unsigned base, the checker statically proves the predicate for
  literals (e.g., `quarter(13)` does not compile) or values guarded on the
  control-flow path (`if n <= 100 { ... }`); where it cannot prove the bound
  statically, `type_mismatch` points to either the trapping constructor
  `Percent(n)` or runtime validation `Percent.check(n) -> Option` (FULL,
  https://blood-lang.org ; SNIPPET,
  https://github.com/anomalyco/blood/blob/dev/skills/blood/references/language.md).
- Physical-unit refinement types (SI dimensions, citations, thermodynamic
  floors): VOID in Blood's documented language surface (not found in any read
  doc).

Nearest JinnZ2 repo tool:
- `JinnZ2/formula-audit`:
  * `unitaudit/` checks SI 7-dimension consistency (`L M T I Theta N J`) with
    PASS / FAIL / VOID verdicts, though its README explicitly notes its
    `limit`, `sign`, and `magnitude range` slots are recorded, NOT checked.
  * `numcheck/` evaluates formula bounds with exact interval arithmetic.
  * `wordslots/` holds claim records and hands numeric slot bounds to
    `numcheck/`.
- `JinnZ2/method-layer`:
  * `preference_free_rank.py` requires every `CriterionSpec` to declare a
    validity predicate and boundary behavior, returning `OUT_OF_ENVELOPE`
    instead of a score outside the envelope.
- `JinnZ2/PhysicsGuard`:
  * Translates natural-language claims into conservation-law constraint
    equations.

Where they differ:
- Blood's `where` refines scalar machine types (`u8`, `u64`, `u32` as in
  `std.text.Char`) at compile time for literals/path guards and traps or
  returns `Option` at runtime; it carries no SI unit, no source citation, and
  no physical-regime scope.
- JinnZ2's `formula-audit` and `method-layer` check physical dimensions,
  interval bounds, and validity envelopes on data/claim records, and keep
  uncertainty visible (`VOID`, `OUT_OF_ENVELOPE`) rather than trapping.
- The prototype in `experiments/blood_shapes/physical_refinement.py` borrows
  Blood's constructor + `.check(...) -> Optional` refinement shape and attaches
  physical quantity, SI unit, source citation, explicit bath temperature `T`,
  and the Landauer erasure floor.

---

### 3. Built-in Finite Model Checking

What Blood's docs say it does:
- Pure Blood verification library `pkg/verify` (`verify.spec<M, S, A>(model)`)
  explores every reachable state of a finite `Model<S, A>` (`init`, `actions`,
  `step -> Option<S>`, `check` safety invariants) using breadth-first search
  (`space.blood`: `Spec.explore` / `Spec.try_explore`) (FULL,
  https://github.com/anomalyco/blood/blob/dev/pkg/verify/README.md ; FULL,
  https://github.com/anomalyco/blood/blob/dev/docs/guide/testing.md).
- When a safety invariant breaks, BFS produces a `Proof.Violated` verdict with
  the shortest counterexample trace (`Witness.Trace { steps, root }`), as shown
  in the airlock example on blood-lang.org ("both doors open in 4 steps")
  (FULL, https://blood-lang.org ; FULL,
  https://github.com/anomalyco/blood/blob/dev/pkg/verify/README.md).
- Strictly separates verdicts in `Proof<A>`: `.Proved` (exhaustive), `.Bounded`
  (stopped early on `MaxStates` or `MaxDepth` — explicitly "never a proof"),
  `.Sampled` (randomized trials — "evidence, never a proof"), `.Violated`
  (counterexample witness), and `.Unknown` (precondition/budget failure)
  (FULL, https://github.com/anomalyco/blood/blob/dev/pkg/verify/README.md).
- Also includes liveness under weak/strong fairness via Tarjan SCCs
  (`liveness.blood`), symmetry folding (`spec.fold()`), conformance/refinement
  checking (`conform.blood`), linearizability (`linear.blood`), property
  testing with shrinking (`pbt.blood`), reachability tracking
  (`ReachTracker`), and fail-first mutation gates (`verify.breaks`) (FULL,
  https://github.com/anomalyco/blood/blob/dev/pkg/verify/README.md).

Nearest JinnZ2 repo tool:
- VOID for a general-purpose BFS finite-state model checker producing shortest
  counterexample action sequences.
- Closest partial neighbors:
  * `JinnZ2/method-layer` (`preference_free_rank.py`): supports a caller-supplied
    non-learned `TerminalCriterion` physics floor and a cheap rollout function
    recording rollout depth before envelope exit.
  * `JinnZ2/explorative-math` (`experiments/adversarial_probes.py`,
    `tests/test_bounds.py`): finite-case adversarial probes and bound checks,
    but not a general state-space BFS explorer.
  * `JinnZ2/formula-audit` (`numcheck/`): interval box-intersection checks, not
    transition-system exploration.

Where they differ:
- Blood's `pkg/verify` explores arbitrary transition graphs exhaustively via
  BFS and cleanly distinguishes `Proved` from `Bounded` and `Sampled`.
- JinnZ2 tools currently test single states, claim records, intervals, or
  single rollouts rather than searching all reachable action sequences for a
  shortest counterexample.
- `experiments/blood_shapes/physical_refinement.py` prototypes this shape as a
  tiny stdlib BFS checker (`check_energy_ledger_bfs`) over a finite quantized
  energy-ledger state machine, preserving the `PROVED` / `BOUNDED` / `VIOLATED`
  distinction and returning the exact shortest counterexample sequence.

---

### 4. Incremental Checking

What Blood's docs say it does:
- `blood check` reuses earlier results and `blood test` skips tests whose
  results cannot have changed; in Blood's own 3.6 million lines, checking a
  one-line edit to a compiler function took about 0.2 seconds (FULL,
  https://github.com/anomalyco/blood).
- Editing only a function body reuses type checks for callers while rerunning
  affected tests; editing a function signature rechecks direct callers and
  reruns affected tests (FULL, https://blood-lang.org).
- Architecture invariants require pure tracked queries (`Stage<R>` over
  `R: Reads` in `pkg/core/query.blood`) with no ambient filesystem/env/cache,
  full 256-bit length-framed and variant-tagged `CacheKey` digests (excluding
  `stat` metadata and zero-digest sentinels), and a verdict cache keyed by
  compiler image, target, `BLOOD_*` env settings (tracked via
  `compiler/drive_core/host.blood` and `verdicts.blood`), and transitive cone
  digest (`BLOOD_NO_VERDICT_CACHE=1` forces re-execution) (FULL,
  https://github.com/anomalyco/blood/blob/dev/docs/invariants.md ; FULL,
  https://github.com/anomalyco/blood/blob/dev/pkg/verify/README.md).
- Detailed compiler workflow internals (`docs/compiler-workflow.md`): NOT REACHED.

Nearest JinnZ2 repo tool:
- `JinnZ2/formula-audit` (`kernel/snapshot.py`, `kernel/parse_cache.py`):
  Metamath proof-kernel snapshots that verify only what comes after a prior
  PASS, plus parse caching.
- `JinnZ2/study-aperture` (`tests/test_repo_integrity.py`,
  `vendored/SHA256SUMS`): SHA-256 content pinning of vendored tools and
  byte-identical report regeneration checks (integrity verification, not
  incremental skipping).

Where they differ:
- Blood's incremental engine is a whole-compiler dependency-tracked query
  database (`store_v2`) caching type-check and test verdicts across a package
  graph.
- `formula-audit`'s `kernel/snapshot.py` snapshots a linear Metamath proof
  stream after PASS; most other JinnZ2 stdlib suites are small enough to run
  from scratch in seconds without a persistent cache.
- The borrowable shape for JinnZ2 is cache-key honesty (full digests, explicit
  environment/version inputs, no silent stale reuse) whenever cross-repo audit
  runs grow large enough to cache.

---

### 5. Effects and Contract System

What Blood's docs say it does:
- Effects (`needs` / `fails` / `provide`):
  * Functions declare external services in `needs { S }` and typed error values
    in `fails { E }` after the return type:
    `fn f(x: T) -> U needs { S } fails { E }` (FULL,
    https://github.com/anomalyco/blood/blob/dev/docs/guide/effects.md).
  * Roots (`main`, tests) wire implementations with `provide { L } { ... }`,
    letting tests substitute `std.sys.MemFs`, `std.sys.Clock.Fixed`,
    `std.sys.SimFs`, or `std.tasks.Tasks.Deterministic` at compile time without
    ambient global state (FULL, https://github.com/anomalyco/blood ; FULL,
    https://blood-lang.org ; FULL,
    https://github.com/anomalyco/blood/blob/dev/docs/guide/effects.md).
  * `try`/`catch` must exhaustively cover declared failures or re-propagate
    (`_ => ?`); `defer`/`errdefer` run LIFO on structured exits (FULL,
    https://github.com/anomalyco/blood/blob/dev/docs/guide/effects.md).
- Contracts (`requires` / `ensures`):
  * Free functions accept optional `requires cond` and `ensures { r => cond }`
    clauses (pure, total `bool` expressions; unsupported on trait/impl,
    service/layer, and intrinsic ops) (FULL,
    https://github.com/anomalyco/blood/blob/dev/docs/guide/language.md ;
    SNIPPET,
    https://github.com/anomalyco/blood/blob/dev/skills/blood/references/language.md).
  * Blood's own reference explicitly states these are runtime entry/exit
    contracts, NOT a general static proof system: failing `requires` traps with
    `RequiresViolation` (blaming the caller), failing `ensures` traps with
    `EnsuresViolation` (blaming the callee, skipped on `fail`), trivial
    unsigned-literal `requires` violations may fail statically
    (`contract_violation_static`), and clauses feed the bounds prover and LLVM
    optimizer (SNIPPET,
    https://github.com/anomalyco/blood/blob/dev/skills/blood/references/language.md).
  * General static SMT/theorem-prover contract verification: VOID in Blood's
    docs.

Nearest JinnZ2 repo tool:
- `JinnZ2/study-aperture` (`assess.py`, `cards/00_ROUTING.md` through
  `cards/10_OBJECTIVE.md`): requires explicit declaration of sources, read
  depth (Card 07), premises/averages (Card 02), tool states (`RUN`, `DECLINED`,
  `BLOCKED`, `NOT_APPLICABLE`), and refuses to write records that skip them.
- `JinnZ2/formula-audit` (`glyph/glyph_operator.py`, `unitaudit/`,
  `physical_base/`): requires explicit purpose, units, drift rates, and gain;
  any missing declaration returns `VOID` naming the missing slot rather than
  defaulting.
- `JinnZ2/method-layer` (`preference_free_rank.py`, `branch_set.py`): explicit
  validity predicates and peer return classes (`SCORED`, `OUT_OF_ENVELOPE`,
  `BLOCKED`, `UNKNOWN_*`).

Where they differ:
- Blood's `needs`/`provide` resolves computational capabilities (FS, clock,
  scheduler) at compile time, and `requires`/`ensures` trap at runtime on
  violation.
- JinnZ2 tools enforce epistemic and physical input contracts (explicit source,
  read depth, temperature, unit, drift rate) and return structured `VOID` /
  `OUT_OF_ENVELOPE` records rather than trapping a binary.
- In `experiments/blood_shapes/physical_refinement.py`, we borrow Blood's
  "no ambient default" effect discipline for bath temperature `T`: `T` is an
  explicit required input (`temperature_k`), never defaulted to 300 K.

---

## The Sky-Season Test

Status: STATIC BLOOD SHAPE FAILS (5 of 5 real-world calendar cases break
`month: 1..12`); OBSERVATION-ANCHORED WITNESS HOLDS (5 of 5).
Prototype status remains EXPERIMENTAL / NOT USABLE until static/type-level
handling can hold observation-anchored sky seasons rather than fixed ranges.

Blood's own landing page (`https://blood-lang.org`, FULL) and standard library
(`https://github.com/anomalyco/blood/blob/dev/std/time.blood` line 6, SNIPPET)
define month as a fixed integer range:
`pub type std.time.Month = u8 where self >= 1 && self <= 12`.

### Calendar Verification (Checked Against Sources, 2026-12-29)

1. Ethiopian and Coptic calendars:
   - Structure: 12 months of 30 days each plus a 13th short (epagomenal)
     month — Pagume (Ge'ez) / Pi Kogi Enavot (Coptic) — of 5 days in common
     years and 6 days in leap years (every 4 years).
   - Sources:
     * https://en.wikipedia.org/wiki/Ethiopian_calendar (Read depth: SNIPPET)
     * http://cldr.unicode.org/development/development-process/design-proposals/chinese-and-other-calendar-support-intercalary-months-year-cycles
       (Read depth: SNIPPET)

2. Hebrew, Chinese, and Hindu (Adhik Maas) lunisolar calendars:
   - Structure: Lunar months of 29 or 30 days aligned to the solar year by
     inserting a 13th (intercalary) month in leap years (7 times in a 19-year
     Metonic cycle for Hebrew Adar I/II and Chinese rùn yuè; roughly every
     32-33 months for Hindu Adhik Maas when a lunar month contains no solar
     transit / sankranti, with rare Kshaya Maas when a lunar month contains
     two sankrantis). Chinese leap-month placement is determined astronomically
     by which lunar month lacks a principal solar term (zhongqi).
   - Sources:
     * https://en.wikipedia.org/wiki/Month (Read depth: SNIPPET)
     * https://en.wikipedia.org/wiki/Hindu_calendar (Read depth: SNIPPET)
     * http://cldr.unicode.org/development/development-process/design-proposals/chinese-and-other-calendar-support-intercalary-months-year-cycles
       (Read depth: SNIPPET)

3. Maya Haab':
   - Structure: 365-day solar cycle composed of 18 named months (uinals) of
     20 days each (360 days) plus 5 nameless closing days called Wayeb'
     (19 periods total: `18 * 20 + 5 = 365`).
   - Sources:
     * https://maya.nmai.si.edu/calendar/calendar-system (Smithsonian NMAI,
       Read depth: SNIPPET)
     * https://en.wikipedia.org/wiki/Haab%CA%BC (Read depth: SNIPPET)

4. Northern Indigenous moon-based counts (e.g., Ojibwe / Anishinaabe):
   - Structure: Traditional Ojibwe / Anishinaabe timekeeping
     (giizisoo-mazina'igan) tracks lunar cycles (giizis) anchored to observed
     moon phases and local seasonal/phenological events (maple sap flow,
     berry ripening, wild rice harvest, freeze-up). Because 12 lunations are
     ~354 days, a 13th moon occurs (represented on the 13 inner scutes of a
     turtle's back), and its timing and name vary by region and what is
     observed in the environment rather than fitting a fixed 1..12 grid.
   - Sources:
     * https://home.nps.gov/apis/learn/historyculture/ojibwemowin-moons.htm
       (U.S. National Park Service, Apostle Islands, Read depth: SNIPPET)
     * https://ojibwe.net/projects/months-moons/ (Read depth: SNIPPET)
     * https://www.wetcc.edu/extension/ashi-niswi-giizisoog/ (White Earth
       Tribal & Community College, Read depth: SNIPPET)

### Code Test Result (`experiments/blood_shapes/sky_season.py`)

We tested `StaticRangeMonth` (mimicking Blood's `u8 where self >= 1 && self <= 12`)
against `ObservedSkyPeriod` (an observation-anchored runtime/dependent witness)
in `experiments/blood_shapes/sky_season.py` and
`experiments/blood_shapes/test_sky_season.py`:

- Where Blood's static refinement shape BREAKS:
  1. Ethiopian/Coptic month 13 (Pagume): REJECTED (`month_index=13` outside `1..12`).
  2. Hebrew/Chinese/Hindu intercalary 13th month: REJECTED (`month_index=13` outside `1..12`).
  3. Maya Haab' 18th month (Kumk'u): REJECTED (`month_index=18` outside `1..12`).
  4. Maya Haab' 19th period (Wayeb', 5 nameless days): REJECTED (`month_index=19` outside `1..12`).
  5. Northern Indigenous observed 13th moon (or unnumbered observed moon):
     REJECTED (`month_index=13` outside `1..12`, and an observation-only moon
     has no fixed integer slot at all).
- Why it breaks structurally:
  Blood's `where` refinement (`skills/blood/references/language.md`, SNIPPET)
  checks a static scalar predicate over a primitive integer (`u8` / `u64`).
  It cannot express that a month's *existence* and *length* depend on an
  empirical sky observation (a dated new-moon conjunction, full-moon rise, or
  phenological event) that is not known at compile time.
- What holds in contrast (`ObservedSkyPeriod`):
  A runtime/dependent witness carrying two `SkyObservation` records
  (`start_witness`, `end_witness`), each with `event`, `elapsed_si_seconds`,
  `reference_frame`, `observer_or_instrument`, and `source`. Validation checks
  frame match and strict monotonic ordering (`end > start`) without imposing a
  fixed `1..12` count or an 86,400-second day. All 5 cases plus an unnumbered
  observed moon pass `ObservedSkyPeriod`.

---

## Convention Audit (EXPERIMENTAL): Human Conventions vs Physics (A1-F3)

EXPERIMENTAL NOTICE: This audit section is EXPERIMENTAL.
Question (the owner, voice, 2026-12-29): "the more closer that we can base
things onto physics, then we're not going to have such as the Y2K... so I'm
wondering what else in the blood is going to be like that."

Nothing in the A1-F3 checklist is assumed to be in Blood. Every item was
checked against Blood's public repository (`anomalyco/blood`, read-only via
GitHub API, no Blood code vendored) and marked strictly as:
`FOUND IN BLOOD (file/line)`, `NOT IN BLOOD`, or `NOT CHECKED`.
Where no physics anchor exists or is unknown, the anchor is marked `VOID`.

### A. TIME AND CALENDAR

#### A1. Epoch counters (seconds/nanoseconds since a fixed date; rollover)
- convention:
  Time stored as signed 64-bit nanoseconds (`i64`) since Unix epoch
  `1970-01-01T00:00:00Z` (covers only 1677-2262, ~292 years; WASI wall clock
  casts `u64` ns to `i64` via `.to_i64()`), while `Date.year` is `i32`
  (±2.147 billion years) and `Instant` is `u64` ns (~584 years). (32-bit
  2038 rollover itself is avoided, replaced by a 2262 rollover.)
- where it breaks:
  Deep-space missions or long-lived archives past 2262, historical/geological
  dates before 1677, and any mismatch between `Date` and `Timestamp`.
- physics anchor:
  Arbitrary-precision (or wide integer + fractional SI second) count of SI
  cesium-133 hyperfine transitions (`9,192,631,770` cycles per SI second) from
  an explicitly declared physical epoch and coordinate frame (e.g., TAI or
  Barycentric Coordinate Time TCB).
- prototype test:
  Construct a timestamp for year 2300 (or 1500) and verify no overflow, wrap,
  or truncation occurs when converting to/from SI seconds.
- status:
  FOUND IN BLOOD (`std/time.blood:192-197`, `std/time.blood:208-236`,
  `std/time.blood:24-28,97-98`, `std/sys.blood:92-95`; Read depth: SNIPPET).

#### A2. Day = 86,400 s; leap seconds; UTC vs TAI vs GPS time
- convention:
  Every day is hardcoded to `86,400` s (`24 * 60 * 60`), `Second` is
  `u8 where self < 60` (`:60` unrepresentable), leap seconds are ignored in
  `std.time.Timestamp`, and `pkg/time` rejects TZif leap-second `right/*`
  files (`TzErrorKind.UnsupportedLeapSeconds`).
- where it breaks:
  Earth UTC leap-second days (86,401 s) and long-term tidal lengthening of
  Earth's rotation; Mars (1 sol ~ 88,775.244 SI s); Moon (1 synodic day ~
  2,551,443 SI s); orbit and deep space (no planetary rotation day).
- physics anchor:
  Continuous SI seconds (proper time `tau` or TAI/TT/TCB without leap-second
  discontinuities); represent planetary "day/sol" as a body-indexed derived
  period, never a global `86400` constant.
- prototype test:
  Represent a UTC leap-second instant (`23:59:60`) and a Mars sol (88,775.244 s)
  without rejecting the 60th second or wrapping at 86,400 s.
- status:
  FOUND IN BLOOD (`std/time.blood:192-193,300-305,336-345,355-363,373-396`,
  Read depth: SNIPPET; `pkg/time/README.md`, Read depth: FULL).

#### A3. Clock source unstated (body, cycle, oscillator; relativistic rate shift)
- convention:
  `std.sys.Clock` exposes only host monotonic `now` and UTC wall clock `wall`,
  with no body, gravity potential, velocity frame, or oscillator specification.
- where it breaks:
  Moon surface clocks tick faster than Earth geoid clocks by
  `56.0199(12) - 0.10843417(89) cos(f)` microseconds/day (mean `+56.02 us/day`,
  Ashby & Patla 2024, *The Astronomical Journal* 168:112,
  https://iopscience.iop.org/article/10.3847/1538-3881/ad643a and NIST
  https://www.nist.gov/news-events/news/2024/08/what-time-it-moon, Read depth:
  SNIPPET); Mars clocks diverge by hundreds of microseconds/day (Ashby &
  Patla 2025, https://tf.nist.gov/general/pdf/3349.pdf, Read depth: SNIPPET);
  altitude (Earth geoid vs mountain/orbit) and different oscillators (quartz
  vs Cs-133 vs H-maser) drift at different rates.
- physics anchor:
  Tag every clock reading with local proper time `tau`, oscillator/standard
  identifier, and relativistic coordinate-time frame (TT/TCG/TCB/TCL) so
  cross-body comparisons require an explicit metric transform.
- prototype test:
  Refuse to subtract two `SkyObservation` timestamps whose `reference_frame`
  values differ (implemented in `experiments/blood_shapes/sky_season.py`,
  `test_mismatched_reference_frames_rejected`).
- status:
  FOUND IN BLOOD (`std/sys.blood:1-16`, `std/time.blood:192-218`; Read depth:
  SNIPPET).

#### A4. Month = 1..12; week = 7 days; year = 365/366 (cross-ref Sky-Season Test)
- convention:
  Proleptic Gregorian calendar baked into `std.time`: `Month = u8 where self >= 1 && self <= 12`,
  `Day = u8 where self >= 1 && self <= 31`, 7-day `Weekday`, Gregorian 400-year
  leap rule (`365`/`366` days), `add_months` hardcoding `12`.
- where it breaks:
  On Earth: Ethiopian/Coptic (13 months), Hebrew/Chinese/Hindu lunisolar
  (12 or 13 months), Maya Haab' (18x20 + 5 = 19 periods), northern Indigenous
  observation-anchored 13-moon counts (see Sky-Season Test above). Off-Earth:
  Moon, Mars (668.6 sols/year), and deep space.
- physics anchor:
  Observation-anchored sky periods (`ObservedSkyPeriod` bounded by dated
  astronomical/phenological `SkyObservation` witnesses) and continuous SI
  time; keep civil calendars in opt-in adapter modules.
- prototype test:
  `experiments/blood_shapes/test_sky_season.py` (5 of 5 non-Gregorian cases
  break `StaticRangeMonth(1..12)` and pass `ObservedSkyPeriod`).
- status:
  FOUND IN BLOOD (`std/time.blood:1-19,44-56,126-133,160-190`; Read depth:
  SNIPPET).

#### A5. Time zones and daylight saving (set by law, change by law)
- convention:
  IANA TZif v1-v4 political time zones and POSIX DST rules in `pkg/time`.
- where it breaks:
  Legislatures change DST/zone boundaries retroactively or at short notice
  (invalidating future scheduled wall-clock times); Moon, Mars, orbit, and
  deep space have no political time zones or DST.
- physics anchor:
  Continuous coordinate/proper time (SI seconds) for storage and computation;
  local solar hour angle / solar longitude for planetary illumination cycles;
  treat political time zones strictly as mutable legal display tables.
- prototype test:
  Store physical events strictly in SI coordinate time and test that a
  synthetic political DST rule change does not alter elapsed physical duration.
- status:
  FOUND IN BLOOD (`pkg/time/README.md`, Read depth: FULL).

#### A6. Day/night assumed from local clock rather than the sun's position
- convention:
  Inferring daytime/nighttime from local civil hour (e.g., 06:00-18:00)
  instead of solar elevation angle.
- where it breaks:
  Earth polar regions (midnight sun / polar night), high altitude, LEO orbit
  (~16 sunrises per Earth day), Moon (~14.77 Earth days of sunlight / ~14.77
  of night), Mars, and deep space.
- physics anchor:
  Observer-relative solar elevation angle (ephemeris or local irradiance
  sensor reading) in the observer's local horizontal frame.
- prototype test:
  Compute daytime/nighttime from solar elevation angle `> 0 deg` (or measured
  irradiance) and verify polar winter noon (12:00 local clock) is classified
  dark, not daytime.
- status:
  NOT IN BLOOD (checked `std/time.blood` and `pkg/time/README.md`; no
  day/night helper found).

### B. NUMBERS

#### B1. Fixed-width integers that wrap or trap
- convention:
  Fixed `u8..u64` / `i8..i64`; plain arithmetic traps on overflow,
  `@overflow(wrap)` / `wrapping_*` wraps mod `2^bits`, and integer `to_*()`
  narrowing casts silently drop high bits without trapping. (`std/bigint.blood`
  exists in `std/` but core stdlib types like `std.time` use fixed `i64`/`u64`.)
- where it breaks:
  High-frequency oscillator tick counts, nanosecond epochs past 2262,
  Avogadro-scale counts (`6.022e23 > u64.MAX`), and silent narrowing casts
  (such as `std/sys.blood:94` casting WASI `u64` ns to `i64`).
- physics anchor:
  Arbitrary-precision integers/rationals for unbounded counts, or explicitly
  bounded physical-range types whose narrowing conversions fail explicitly.
- prototype test:
  Verify narrowing a `u64` value `> i64.MAX` raises an explicit error instead
  of wrapping negative.
- status:
  FOUND IN BLOOD (`std/num.blood:13-64`, `skills/blood/references/language.md`,
  `std/sys.blood:94`; Read depth: SNIPPET; `std/bigint.blood` NOT REACHED).

#### B2. Binary floats (`0.1` not exact; rounding mode; drift in sums)
- convention:
  IEEE-754 binary `f32`/`f64` with fixed round-to-nearest-even (no exposed
  directed rounding mode), VM vs LLVM NaN payload differences, GPU denormal
  flush differences below `f32` smallest normal, and `to_*()` float-to-int
  casts that silently turn `NaN` into `0`.
- where it breaks:
  Decimal fractions (`0.1 + 0.2 != 0.3`), catastrophic cancellation when
  subtracting tiny Landauer-scale energies (`~1e-21 J`) from macroscopic
  budgets, long uncompensated sums, and turning missing data (`NaN`) into `0`.
- physics anchor:
  Outward-rounded interval arithmetic `[lo, hi]` carrying measurement
  uncertainty, or exact rationals (`pkg/rational` exists, NOT REACHED), with
  missing/undefined measurements returning explicit `VOID`/error rather than `0`.
- prototype test:
  Test that `NaN` raises an error (never coerces to `0`) and that summing
  `10^6` copies of `0.1` with interval/exact arithmetic encloses `100000.0`.
- status:
  FOUND IN BLOOD (`std/math.blood:1-34,66-78`, `skills/blood/references/language.md`,
  Read depth: SNIPPET; `docs/guide/language.md`, Read depth: FULL).

#### B3. Money as float; currency assumed
- convention:
  Representing money in binary float or assuming a single implicit currency.
  Blood's `pkg/decimal` avoids binary float by providing exact base-10 96-bit
  `Decimal` ("money-grade") with explicit rounding and `Decimal.allocate`,
  though `Decimal` itself carries no currency tag (currency is left to callers).
- where it breaks:
  Mixing currencies without an explicit currency/exchange-rate witness, or
  using `f64` for financial ledgers where `0.01` is inexact.
- physics anchor:
  VOID — money and currency are human social/legal conventions, not physics;
  at most, energy/resource accounting can be anchored in physical units (SI
  joules, kg, moles).
- prototype test:
  Reject adding two monetary amounts with mismatched or missing currency tags.
- status:
  NOT IN BLOOD (Blood provides `pkg/decimal/README.md`, Read depth: SNIPPET,
  for exact decimal arithmetic rather than float money; currency tagging is
  absent / left to user code).

#### B4. Base 10 assumed for human-facing values (the owner's culture counts base 12)
- convention:
  Default integer/decimal formatting, `POW10_U64` / `swar4_dec` decimal
  parsers, and `pkg/decimal` (`10^(-scale)`) assume base 10 as the default
  human-facing numeral system, even though `std/parse.blood` includes a
  general `DIGIT_LUT` / `RADIX_SAFE_DIGITS` table for bases 2..36.
- where it breaks:
  Human-facing displays, inputs, and counting systems in base 12 (duodecimal,
  the owner's cultural counting base) or other non-decimal bases (base 20
  Maya vigesimal, base 60 sexagesimal).
- physics anchor:
  VOID — numeral radix (base 2, 10, 12, 20, 60) is a human/machine
  representation convention; physical quantities themselves are radix-invariant
  and should separate internal exact value from display radix.
- prototype test:
  Format and round-trip parse a physical quantity in base 12 (duodecimal)
  without altering its underlying SI value.
- status:
  FOUND IN BLOOD (`std/parse.blood:1-38` has general base 2..36 `DIGIT_LUT`
  but optimizes base-10 `POW10_U64`/`swar4_dec`; `pkg/decimal/README.md` is
  base-10 only; Read depth: SNIPPET).

### C. EARTH BAKED IN AS CONSTANTS

#### C1. `g = 9.81 m/s^2`
- convention:
  Baking Earth standard gravity (`9.80665` or `9.81 m/s^2`) as a bare global
  constant.
- where it breaks:
  Moon (~`1.62 m/s^2`), Mars (~`3.72 m/s^2`), LEO microgravity (~`0` freefall),
  and even Earth equator (`~9.78 m/s^2`) vs poles (`~9.83 m/s^2`) and altitude.
- physics anchor:
  Local gravitational acceleration `g(r)` derived from `G * M / r^2` (plus
  centrifugal/J2 terms) or local accelerometer measurement, tagged with body
  and coordinates.
- prototype test:
  Compute weight `F = m * g` requiring an explicit `(body, g_m_per_s2)` input;
  reject calls that omit `g`.
- status:
  NOT IN BLOOD (checked `std/math.blood` and `pkg/math/README.md`; other
  `pkg/` directories NOT CHECKED).

#### C2. Sea-level air pressure `101.325 kPa`; air density; speed of sound
- convention:
  Assuming Earth ISA sea-level atmosphere (`101.325 kPa`, `1.225 kg/m^3`,
  `343 m/s` speed of sound).
- where it breaks:
  High altitude on Earth, Mars (~`0.6-0.9 kPa` CO2, speed of sound ~`240 m/s`),
  Moon/orbit/deep space (vacuum: `0 Pa`, no acoustic propagation).
- physics anchor:
  Measured or equation-of-state thermodynamic state `(P, T, composition)` with
  local `c_s = sqrt(gamma * R * T / M)`.
- prototype test:
  Require explicit `(pressure_pa, temperature_k, gas_species)` for acoustic
  or aerodynamic calculations and return `VOID`/no-medium in vacuum (`P == 0`).
- status:
  NOT IN BLOOD (checked `std/math.blood`, `pkg/math/README.md`; `pkg/audio`
  and `pkg/materials` NOT CHECKED).

#### C3. Water boils at `100 C`, freezes at `0 C`
- convention:
  Hardcoding `0 C` / `100 C` phase transitions for water.
- where it breaks:
  Altitude (water boils ~`70 C` on Everest), Mars (~`0.6 kPa` near triple
  point — liquid water boils/sublimates near `0 C`), vacuum/Moon, and
  dissolved solutes (seawater freezes below `0 C`, brine boils above `100 C`).
- physics anchor:
  Full phase diagram `phase(P, T, solute_molality)` anchored in Kelvin (`T > 0`)
  and Pascals (`P >= 0`), e.g., Clausius-Clapeyron / IAPWS-95.
- prototype test:
  Verify phase lookup at `P = 611 Pa, T = 273.16 K` (triple point) and at
  `P = 33,000 Pa` (high altitude) does not report `373.15 K` as boiling point.
- status:
  NOT IN BLOOD (checked `std/math.blood`, `pkg/math/README.md`).

#### C4. Standard temperature `20 C` or `25 C` in formulas
- convention:
  Silently defaulting bath or ambient temperature to `293.15 K` (`20 C`),
  `298.15 K` (`25 C`), or `300 K` (`27 C`).
- where it breaks:
  Cryogenic superconducting hardware (`0.01-4 K`), lunar night (~`100 K`),
  lunar day (~`390 K`), Mars (`130-300 K`), deep space (`2.725 K` CMB), or
  high-temperature engines.
- physics anchor:
  Explicit required `temperature_k > 0` in Kelvin on every thermodynamic
  formula (no default value).
- prototype test:
  Implemented in `experiments/blood_shapes/test_physical_refinement.py`
  (`test_landauer_requires_explicit_positive_temperature` rejects `T <= 0`,
  `NaN`, `inf`, and omits any default `T`).
- status:
  NOT IN BLOOD (checked `std/math.blood`, `pkg/math/README.md`).

#### C5. Earth radius, sphere model; north up; lat/long datum
- convention:
  Assuming Earth WGS-84 ellipsoid/sphere (`R ~ 6371 km`), north-up map
  orientation, or Earth lat/long datum. Blood's `pkg/math/README.md` uses a
  3D graphics convention (right-handed `+X` right, `+Y` up, `-Z` forward),
  explicitly documented as a graphics convention rather than an Earth datum.
- where it breaks:
  Moon (IAU lunar mean radius `1737.4 km`, selenographic frame), Mars
  (areographic frame, MOLA datum), asteroids (irregular non-spherical gravity),
  and deep space (ICRS / BCRS inertial frames where "up" and "north" are
  observer-dependent).
- physics anchor:
  Body-tagged reference frame + explicit ellipsoid/shape model or inertial
  BCRS/ICRS Cartesian coordinates in meters.
- prototype test:
  Reject combining coordinates from two different body/datum tags without an
  explicit frame transform.
- status:
  NOT IN BLOOD for Earth datum (`std/math.blood`, `pkg/math/README.md`);
  3D graphics handedness convention FOUND IN BLOOD (`pkg/math/README.md:7-42`,
  Read depth: SNIPPET).

#### C6. Magnetic north = direction; declination ignored
- convention:
  Treating magnetic compass heading as true geographic or inertial direction.
- where it breaks:
  Earth (magnetic declination varies by >20 deg and drifts over time; fails
  near magnetic poles), Moon and Mars (no global dipole magnetic field —
  NASA Chapter 1-2 https://science.nasa.gov/learn/basics-of-space-flight/chapter1-2/,
  Read depth: SNIPPET), and deep space.
- physics anchor:
  Star-tracker / inertial attitude (ICRS quaternion) or local body-fixed
  ephemeris azimuth; treat magnetic field strictly as a measured local vector
  `B(r, t)` in Tesla.
- prototype test:
  Verify navigation module requires inertial or star-catalog reference when
  global magnetic dipole is absent (`B == 0`).
- status:
  NOT IN BLOOD (checked `std/math.blood`, `pkg/math/README.md`).

### D. UNITS AND MEANING

#### D1. Numbers with no unit attached
- convention:
  Primitive numeric types (`u8..u64`, `i8..i64`, `f32`, `f64`) carry no
  physical dimension or unit; `std.time` wraps `ns: i64` in `Duration` and
  `Timestamp`, while `std.math` and `pkg/math` operate on bare `f32`/`f64`.
- where it breaks:
  Unit-mismatch accidents (e.g., Mars Climate Orbiter lbf-s vs N-s), mixing
  Kelvin with Celsius, or mixing joules with watts or bare counts.
- physics anchor:
  Dimensioned quantity types carrying SI unit exponents `(kg, m, s, A, K, mol, cd)`
  and rejecting addition/comparison across mismatched dimensions.
- prototype test:
  Implemented for energy in `experiments/blood_shapes/physical_refinement.py`
  (`EnergyJoules` carries explicit `joules` + `temperature_k` witness).
- status:
  FOUND IN BLOOD (`std/num.blood:13-67`, `std/math.blood:42-99`,
  `pkg/math/README.md:7-42`; Read depth: SNIPPET).

#### D2. Unit conversions with rounded factors
- convention:
  Hardcoding truncated conversion factors (e.g., `c = 3e8` or `1 au = 1.5e11 m`)
  instead of exact SI defining constants or uncertainty-bearing CODATA values.
- where it breaks:
  Precision ranging, lunar/Martian navigation (1 ns error = ~30 cm; rounded
  `c` introduces >700 km error at Mars distance), and interval bounds.
- physics anchor:
  Exact BIPM SI 2019 defining constants (`c = 299,792,458 m/s`,
  `k_B = 1.380649e-23 J/K`, `h = 6.62607015e-34 J*s`,
  `Delta nu_Cs = 9,192,631,770 Hz`) and CODATA uncertainty intervals for
  measured constants like `G`.
- prototype test:
  Verify `BOLTZMANN_K_J_PER_K == 1.380649e-23` exact SI 2019 value in
  `experiments/blood_shapes/test_physical_refinement.py`.
- status:
  NOT IN BLOOD (no physical unit-conversion table found in `std/math.blood`
  or `pkg/math/README.md`; other `pkg/` directories NOT CHECKED).

#### D3. Constants with no source, date, or body named
- convention:
  `std/time.blood` bakes bare Earth/Gregorian constants (`86400`, `3600`,
  `60`, `24`, `12`, `7`, `146097`, `1461`, `1970-01-01`) with no unit, body,
  or provenance metadata. (`std/math.blood` has dimensionless math constants
  `PI`, `TAU`, `E`, which need no body.)
- where it breaks:
  Any off-Earth body (Moon, Mars, deep space) or any audit requiring
  traceability of which ephemeris/standard/date supplied a constant.
- physics anchor:
  Attach `(value, unit, uncertainty, body_or_frame, source, date)` metadata
  to every physical or astronomical constant.
- prototype test:
  Verify every physical constant record in the prototype carries explicit unit
  and provenance (e.g., BIPM SI 2019 for `BOLTZMANN_K_J_PER_K`).
- status:
  FOUND IN BLOOD (`std/time.blood:34-40,97-98,132,340-344,360-362,374-396`;
  Read depth: SNIPPET).

### E. TEXT AND PEOPLE

#### E1. Text encoding and locale (sorting, case, decimal comma)
- convention:
  `std/text.blood` and `std/unicode.blood` fix `str` to UTF-8 with byte
  indexing (`s[a..b]` traps `utf8_boundary`, `push_byte` ASCII-only) and bake
  UAX #29 graphemes, UAX #11 East Asian width, UTS #51 emoji, and simple
  locale-free case folding from one pinned Unicode Character Database version;
  `std/parse.blood` parses ASCII `.` decimals, not locale decimal commas.
- where it breaks:
  Locale-specific casing (Turkish/Azeri `i`/`I`), non-ASCII decimal
  separators (`,` in much of Europe/Latin America), orthographies revised
  across Unicode releases, and non-UTF-8 raw sensor byte streams.
- physics anchor:
  VOID — writing systems, encodings, collation, and number punctuation are
  human conventions, not physics. Keep physical/sensor channels strictly in
  typed binary/numeric representations separate from human text.
- prototype test:
  Confirm numeric/physical witness records never depend on locale string
  formatting or UTF-8 slicing to validate invariants.
- status:
  FOUND IN BLOOD (`std/text.blood:1-25`, `std/unicode.blood:1-16`,
  `std/parse.blood:1-20`, Read depth: SNIPPET; `docs/guide/traps.md`, Read
  depth: FULL; `std/text/case.blood` NOT CHECKED).

#### E2. Names, addresses, dates of birth assumed in one shape
- convention:
  Assuming Western `first_name + last_name`, street/city/postal-code address,
  or exact Gregorian date of birth.
- where it breaks:
  Mononyms, patronymics, multiple family names, non-street/rural/nomadic
  locations, non-Gregorian or observation-anchored birth records (cross-ref
  Sky-Season Test), and off-Earth habitats.
- physics anchor:
  VOID — personal names and civil addresses are human social conventions.
  Physical location of a sensor or habitat can be anchored in body-fixed or
  inertial coordinates; birth/event instants in SI coordinate time or a
  `SkyObservation` witness.
- prototype test:
  Confirm `SkyObservation.observer_or_instrument` accepts an arbitrary opaque
  string without splitting on first/last name or requiring an address.
- status:
  NOT IN BLOOD (no person/name/address schema found in `std/` or `pkg/`
  directory listings).

### F. ENERGY AND COMPUTATION

#### F1. Operations treated as free (no joules, no Landauer floor)
- convention:
  Bit erasure, overwrites, and drops (`Discard` / linear consumption) carry no
  energy budget or thermodynamic floor in Blood's type system or stdlib.
- where it breaks:
  Power-constrained spacecraft, lunar/Martian surface compute, cryogenic
  hardware, and thermodynamic audits of logically irreversible erasure.
- physics anchor:
  Explicit energy ledger in SI joules (`EnergyJoules`) paired with the
  Landauer floor `E_min = k_B * T * ln(2)` per logically irreversible bit
  erased at an explicitly stated positive bath temperature `T > 0` K (noting
  plainly where Landauer does NOT apply: reversible ops, non-erasing reads,
  macroscopic switching overhead, non-equilibrium transients).
- prototype test:
  Implemented in `experiments/blood_shapes/physical_refinement.py` and
  `test_physical_refinement.py` (rejects erasure below `n_bits * k_B * T * ln(2)`
  at explicit `T > 0` K).
- status:
  FOUND IN BLOOD (`docs/guide/ownership.md`, `docs/features/ownership-spec.md`,
  Read depth: FULL — ownership/linearity tracks resource handles and deallocation
  but attaches zero energy cost to erasure).

#### F2. Storage and memory treated as unlimited and lossless
- convention:
  Blood's `std/mem.blood` (`Arena`, `volatile_zero`) and ownership model track
  allocation lifetime and explicit deallocation, which is stronger than
  untracked GC, but memory cells are still modeled as lossless bit stores
  (no bit-flip/SEU error model, no wear/retention limit, no thermodynamic
  refresh cost) and heap/arena exhaustion traps or fails only at runtime.
- where it breaks:
  High-radiation space environments (Moon, Mars, Van Allen belts, deep space:
  single-event upsets flip bits), flash/EEPROM write-endurance limits,
  cryogenic/DRAM refresh budgets, and strict bounded-RAM flight computers.
- physics anchor:
  Bounded physical capacity (bytes + energy/retention budget) and explicit
  error-correcting/integrity witnesses (checksums, ECC syndrome status) for
  physical storage media.
- prototype test:
  Model a bounded-capacity memory ledger with explicit capacity cap and
  checksum verification that detects a simulated single-bit flip.
- status:
  FOUND IN BLOOD (`std/mem.blood:1-40`, Read depth: SNIPPET — explicit arena
  scoping exists, but bit-retention loss / radiation SEU / capacity proofs
  are absent).

#### F3. Network delay treated as zero; light-time to Moon and Mars
- convention:
  Synchronous request/response assumptions and short local timeouts
  (`std/tasks.blood:10-18` provides `with_timeout(d)` and `Timeout`, but no
  built-in light-time/causal-cone model; `pkg/http`, `pkg/quic`, `pkg/grpc`
  NOT CHECKED).
- where it breaks:
  Light-time is a hard physical floor (`t = d / c`, BIPM SI 2019 exact
  `c = 299,792,458 m/s`):
  * Earth-Moon (mean `384,400 km`): one-way light time `~1.28 s` (`~1.3 s`;
    round-trip `~2.56 s`), verified at NASA Science
    https://science.nasa.gov/mission/voyager/voyager-1/voyager-1-what-is-a-light-day/
    and NASA Deep Space Communications
    https://www.nasa.gov/wp-content/uploads/2021/11/ps-03435_deepspacecomm-508.pdf?emrc=1c94c2
    (Read depth: SNIPPET).
  * Earth-Mars (closest `~54.6-56 million km` to farthest `~399-402 million km`):
    one-way light time `~3.04 to 22.35 minutes` (NASA Science: "anywhere from
    three minutes to 22 minutes"; round-trip `~6 to 44+ minutes`), verified at
    NASA Science
    https://science.nasa.gov/mission/voyager/voyager-1/voyager-1-what-is-a-light-day/
    and NASA JPL Mars poster
    https://mars.nasa.gov/files/mepjpl/Earth_Mars_Poster_back.pdf
    (Read depth: SNIPPET).
  Any synchronous RPC, TLS handshake, or lock assuming millisecond RTT fails
  or deadlocks across cislunar or interplanetary links.
- physics anchor:
  Causal light-cone delay lower bound `dt_min >= d / c` in the declared
  reference frame, requiring asynchronous store-and-forward / delay-tolerant
  messaging (e.g., Bundle Protocol / DTN) with explicit send/receive proper
  timestamps.
- prototype test:
  Verify a causal message validator rejects any claimed round-trip response
  time `< 2 * distance_m / 299_792_458.0` s for Moon (`384,400 km`) and Mars
  (`54.6e6 km` to `401e6 km`).
- status:
  FOUND IN BLOOD (`std/tasks.blood:10-18`, Read depth: SNIPPET — `with_timeout`
  models wall/monotonic elapsed time with no physical light-cone bound;
  `pkg/http`, `pkg/quic`, `pkg/grpc` NOT CHECKED).

### Named-Symbol and Frozen-State Specification (A1-F3)

Rule: Each convention above becomes a NAMED PROGRAMMING SYMBOL (placeholder
for a differential or field equation depending on the environment), NOT a
baked-in number. Standard mathematical notation only.

A fixed numeric value is permitted ONLY as a FROZEN STATE (`FrozenValue`),
explicitly labelled with where and when it was frozen (for example:
`g = 9.80665 m/s^2`, frozen at Earth sea level, 45 deg latitude, CGPM 1901).
Code reading a frozen value outside its declared frozen scope MUST FAIL LOUDLY
by raising `ScopeMismatchError`, never returning a quiet wrong answer.
Reference prototype: `experiments/blood_shapes/physical_symbol.py` and
`experiments/blood_shapes/test_physical_symbol.py`.

1. A1 — `tau_epoch`
   - quantity and SI unit: elapsed proper/coordinate time, `s`
   - governing relation: `tau(t) = tau_0 + integral_{t_0}^{t} d tau`, where
     `1 s = 9,192,631,770` Cs-133 hyperfine cycles
   - environment inputs: `(epoch_id, reference_frame, oscillator_standard)`
   - sensitivity: `d tau / d(oscillator_freq) = -tau / nu_0`; unbounded integer
     width avoids epoch rollover

2. A2 — `T_rot`
   - quantity and SI unit: planetary synodic rotation period (day/sol), `s`
   - governing relation: `1 / T_syn = |1 / T_sidereal - 1 / T_orbit|`, with
     `d(omega)/dt = tau_tidal / I` (angular momentum balance)
   - environment inputs: `(body, sidereal_rotation_rate_rad_s, orbital_period_s, epoch)`
   - sensitivity: `d T_syn / d omega = -2 * pi / (omega - omega_orb)^2`

3. A3 — `d_tau_over_dt`
   - quantity and SI unit: relativistic clock-rate ratio, dimensionless (`s/s`)
   - governing relation: `d tau / dt = sqrt(1 + 2 * Phi / c^2 - v^2 / c^2)`
     (weak-field metric approximation; `d tau^2 = -g_{mu nu} dx^mu dx^nu / c^2`)
   - environment inputs: `(gravitational_potential_Phi_m2_s2, speed_v_m_s, reference_frame)`
   - sensitivity: `d(d tau/dt)/d Phi ~ 1 / c^2`; `d(d tau/dt)/dv ~ -v / c^2`
     (e.g. Moon surface `+56.02 us/day` vs Earth geoid, Ashby & Patla 2024)

4. A4 — `P_sky`
   - quantity and SI unit: observed sky/seasonal period duration, `s`
   - governing relation: `Delta tau = tau(obs_end) - tau(obs_start)` where
     `obs_start`, `obs_end` are empirical orbital/synodic or phenological
     boundary witnesses (e.g. `lambda_sun(t) - lambda_moon(t) = 0 mod 2*pi` for
     new moon)
   - environment inputs: `(start_observation, end_observation, reference_frame)`
   - sensitivity: depends directly on orbital eccentricity and body dynamics
     (no fixed `1..12` integer range)

5. A5 — `offset_civil`
   - quantity and SI unit: civil time-zone offset from UTC, `s`
   - governing relation: VOID (set by human legislation; not a physical law)
   - environment inputs: `(jurisdiction, legal_effective_date, utc_instant)`
   - sensitivity: piecewise discontinuous step changes whenever laws change

6. A6 — `alpha_sun`
   - quantity and SI unit: local solar elevation angle, `rad`
   - governing relation: `sin(alpha_sun) = sin(phi)*sin(delta) + cos(phi)*cos(delta)*cos(H)`
   - environment inputs: `(observer_latitude_phi, solar_declination_delta, local_hour_angle_H)`
   - sensitivity: `d(alpha_sun)/dH = -cos(phi)*cos(delta)*sin(H) / cos(alpha_sun)`

7. B1 — `N_count`
   - quantity and SI unit: discrete physical count, dimensionless (`1`)
   - governing relation: VOID (exact integer arithmetic over `Z`, no modular
     `2^k` wrap unless an explicit cyclic symmetry is modeled)
   - environment inputs: `(required_dynamic_range_min, required_dynamic_range_max)`
   - sensitivity: word-width saturation/wrap invalidates conservation laws when
     `N >= 2^bits`

8. B2 — `x_interval`
   - quantity and SI unit: bounded real measurement `[x_lo, x_hi]`, `[unit]`
   - governing relation: `x in [x_hat - delta, x_hat + delta]`, propagated via
     outward-rounded interval arithmetic `f([x_lo, x_hi])`
   - environment inputs: `(instrument_resolution, rounding_direction)`
   - sensitivity: interval width grows with `|df/dx| * delta_x` plus rounding
     ULP bound; missing data yields explicit `VOID`, never `0`

9. B3 — `V_currency`
   - quantity and SI unit: monetary value, VOID (no SI unit; human convention)
   - governing relation: VOID (legal/social accounting unit, not physics)
   - environment inputs: `(currency_code, settlement_date, rounding_rule)`
   - sensitivity: exchange rates vary dynamically outside physics

10. B4 — `radix_display`
    - quantity and SI unit: human numeral radix, dimensionless (`1`)
    - governing relation: VOID (representation convention; `x = sum d_k * b^k`)
    - environment inputs: `(display_radix_b)` (e.g. `b = 12` duodecimal, `b = 10`)
    - sensitivity: `dx / d(b) = 0` — physical quantity is strictly invariant
      under change of display radix

11. C1 — `g` (PROTOTYPED IN CODE: `experiments/blood_shapes/physical_symbol.py`)
    - quantity and SI unit: local gravitational acceleration, `m/s^2`
    - governing relation: `g(r) = |nabla Phi| = G * M / (R + h)^2`, from
      Poisson's equation `nabla^2 Phi = 4 * pi * G * rho`
    - environment inputs: `(body_mass_kg, body_radius_m, altitude_m)`
    - sensitivity: `dg/dh = -2 * G * M / (R + h)^3 = -2 * g / (R + h)`;
      `dg/dM = G / (R + h)^2`

12. C2 — `P_atm`, `rho_atm`, `c_s`
    - quantity and SI unit: pressure `Pa`, density `kg/m^3`, speed of sound `m/s`
    - governing relation: `dP/dh = -rho * g` (hydrostatic equilibrium),
      `P = rho * R_specific * T` (ideal-gas EOS), `c_s = sqrt(gamma * R_specific * T)`
    - environment inputs: `(temperature_k, gas_composition, surface_pressure_pa, g, altitude_m)`
    - sensitivity: `dc_s/dT = c_s / (2 * T)`; in vacuum (`P = 0`), `c_s` is `VOID`

13. C3 — `T_phase_H2O`
    - quantity and SI unit: water phase-transition temperature, `K`
    - governing relation: `dP / dT = L / (T * Delta v)` (Clausius-Clapeyron
      equation along phase boundary)
    - environment inputs: `(pressure_pa, solute_molality_mol_kg)`
    - sensitivity: `dT_boil / dP = T * Delta v / L > 0`; below triple-point
      pressure (`611.657 Pa`) liquid phase does not exist

14. C4 — `T_bath`
    - quantity and SI unit: thermodynamic bath temperature, `K` (`T > 0`)
    - governing relation: `1 / T = (dS / dU)_{V, N}` (statistical-mechanical
      definition of temperature)
    - environment inputs: `(measured_bath_temperature_k, equilibrium_witness)`
    - sensitivity: Landauer floor `d(E_min)/dT = k_B * ln(2)` scales linearly
      with `T`

15. C5 — `r_frame`
    - quantity and SI unit: position vector in a declared reference frame, `m`
    - governing relation: `r_B = R_{BA}(t) * r_A + t_{BA}(t)` (rigid-body /
      relativistic coordinate transform between frames `A` and `B`)
    - environment inputs: `(body_or_inertial_frame, shape_model_or_ellipsoid, epoch)`
    - sensitivity: surface normal and local "up" depend on local geopotential
      gradient `-nabla Phi / |nabla Phi|`

16. C6 — `B_field`
    - quantity and SI unit: local magnetic flux density vector, `T` (Tesla)
    - governing relation: `nabla . B = 0`, `nabla x B = mu_0 * J + mu_0 * eps_0 * dE/dt`
      (Maxwell's equations)
    - environment inputs: `(body, position_r, epoch)`
    - sensitivity: declination `atan2(B_east, B_north)` varies with position
      and secular drift, and is `VOID` on bodies with no global dipole (Moon, Mars)

17. D1 — `Q_dim`
    - quantity and SI unit: dimensioned physical quantity, `kg^a m^b s^c A^d K^e mol^f cd^g`
    - governing relation: dimensional homogeneity (`dim(LHS) == dim(RHS)`)
    - environment inputs: `(si_exponent_tuple)`
    - sensitivity: mismatched dimensions fail loudly at construction/operation

18. D2 — `k_conv`
    - quantity and SI unit: exact SI defining or CODATA conversion factor, `[unit_out / unit_in]`
    - governing relation: `q_out = k_conv * q_in` with exact rational/SI 2019
      factor or `[k_lo, k_hi]` CODATA uncertainty interval
    - environment inputs: `(source_standard, uncertainty_bound)`
    - sensitivity: `dq_out / dk_conv = q_in`

19. D3 — `C_phys`
    - quantity and SI unit: provenance-tagged physical constant, `[unit]`
    - governing relation: VOID (empirical/defining constant metadata wrapper:
      `(value, unit, uncertainty, body_or_frame, source, date)`)
    - environment inputs: `(source_authority, release_year, body_or_frame)`
    - sensitivity: revisions propagate explicitly when the standard updates

20. E1 — `text_codec`
    - quantity and SI unit: human text encoding/collation rule, VOID (no SI unit)
    - governing relation: VOID (human linguistic/committee convention)
    - environment inputs: `(encoding_name, unicode_version, locale_id)`
    - sensitivity: decoupled from physical channels; raw sensor data stays bytes

21. E2 — `person_record`
    - quantity and SI unit: human identity/location metadata, VOID (no SI unit)
    - governing relation: VOID (human social/legal convention)
    - environment inputs: `(opaque_name_str, optional_coordinate_or_observation)`
    - sensitivity: no fixed Western field split assumed

22. F1 — `E_erase`
    - quantity and SI unit: minimum thermodynamic erasure energy, `J`
    - governing relation: `E_erase >= N_bits * k_B * T * ln(2)` (Landauer floor
      for logically irreversible bit erasure in equilibrium with bath `T > 0` K)
    - environment inputs: `(bits_erased, bath_temperature_k)`
    - sensitivity: `dE_erase/dT = N_bits * k_B * ln(2)`; `dE_erase/dN = k_B * T * ln(2)`

23. F2 — `M_store`
    - quantity and SI unit: physical storage capacity and bit-error rate, `bits` and `s^-1`
    - governing relation: `dP_err / dt = lambda_SEU(flux_rad)` (radiation-induced
      bit-flip rate) subject to `bytes_used <= capacity_bytes`
    - environment inputs: `(capacity_bytes, radiation_flux, ecc_scheme, retention_s)`
    - sensitivity: error probability `1 - exp(-lambda_SEU * t)` increases with
      radiation flux and unrefreshed dwell time `t`

24. F3 — `dt_light`
    - quantity and SI unit: one-way causal light-time delay floor, `s`
    - governing relation: `dt_min = d / c` (in flat space, `c = 299,792,458 m/s`;
      with Shapiro gravitational delay `Delta t_Shapiro` near massive bodies)
    - environment inputs: `(separation_distance_m, reference_frame)`
    - sensitivity: `d(dt_min)/dd = 1 / c ~ 3.33564 ns/m` (Moon `~1.28 s` one-way;
      Mars `~3.04 to 22.35 min` one-way)

---

## Test Plan: The Entire Battery (NOT RUN YET)

STATUS: NOT RUN YET.
Nothing in this test plan has been executed yet. Each entry below specifies
which existing JinnZ2 tool or glyph reading should be run against the two
prototype pieces in `experiments/blood_shapes/physical_refinement.py`:
- Piece A: `EnergyJoules` + `landauer_floor_joules` + `check_landauer_erasure`
  (physical refinement type + explicit-T Landauer erasure floor).
- Piece B: `check_energy_ledger_bfs` (tiny BFS finite model checker over a
  quantized energy-ledger state machine).

### Battery 1: JinnZ2/formula-audit

Target tools and paths:
- `unitaudit/` (`python3 -m unitaudit check ...`)
- `numcheck/` (`python3 -m numcheck check ...`)
- `physical_base/` (`python3 -m physical_base check ...`)
- `wordslots/` (claim records with numeric slot bounds)

Prototype pieces under test: Piece A and Piece B.

Planned checks:
1. Encode `E_landauer = N * k_B * T * ln(2)` and
   `E_stored + E_dissipated = E_total` as `formulas.json` entries for
   `unitaudit/` with SI symbols (`E_landauer`: `J`, `N`: dimensionless,
   `k_B`: `J/K`, `T`: `K`, `ln(2)`: dimensionless).
2. Run `numcheck/` interval checks on `k_B * T * ln(2)` over finite temperature
   boxes (e.g., `T in [2.7, 350.0] K`) to verify Piece A's float calculation
   stays inside exact interval enclosures and does not misclassify boundary
   values near `1 * k_B * T * ln(2)`.
3. Express a Piece B ledger case through `wordslots/` and `physical_base/`
   (confirming no money/abstract-score terms stand in for joules).

Criteria:
- HOLDS: `unitaudit` returns `PASS` on both formulas; `numcheck` interval
  enclosures agree with Piece A's pass/fail decisions outside floating-point
  rounding width; `physical_base` returns `PASS` with zero unresolved frames.
- BREAKS: `unitaudit` returns `FAIL` on any equation; `numcheck` finds an
  interval-certified boundary case where Piece A says PASS below the true
  Landauer floor or FAIL above it; or any money/ungrounded unit leaks into the
  ledger.
- VOID: `unitaudit` lacks a required constant/unit entry (e.g., `J/K` or
  `ln(2)` handling), or a boundary case falls strictly inside floating-point
  epsilon where `numcheck` returns `UNDECIDED`.

---

### Battery 2: JinnZ2/study-aperture

Target tools and paths:
- `assess.py` (`init`, `source`, `claim`, `design`, `tool`, `average`, `check`,
  `report`)
- `cards/02_PREMISES.md` (or Card 02 in `cards/`), `cards/07_READ_CEILING.md`,
  `cards/08_BOUND.md`, `cards/09_CONTROL.md`, `cards/10_OBJECTIVE.md`

Prototype pieces under test: This doc (`docs/outside/blood_shapes_2026-12-29.md`),
Piece A, and Piece B.

Planned checks:
1. Build an `assess.py` record for Blood's documentation claims in this note
   using Card 07 read depths (`FULL_TEXT` for fully read docs, `SNIPPET` for
   truncated `references/language.md`, `NOT_APPLICABLE` / unreached for
   compiler source) and run `assess.py check --strict`.
2. Apply Card 02 (premises) to Piece A: verify that bath temperature `T` is
   never a FROZEN average (undeclared population/window/stationarity) and that
   Landauer non-applicability conditions are declared as premises.
3. Apply Card 08 (bound and resolution leak) to Piece B: list every bound of
   the BFS checker (`quantum_j` discretization, `max_states`, `max_depth`,
   float tolerance) and test each bound separately.
4. Apply Card 09 (control): run wrong-rule controls (e.g., a broken checker with
   no Landauer check and a broken checker with no conservation check) and
   confirm they fail to catch planted violations.

Criteria:
- HOLDS: `assess.py check --strict` exits 0 with zero read-ceiling flags and
  zero frozen-average rejections; every Card 08 bound is explicitly tested;
  Card 09 wrong-rule controls fail as expected.
- BREAKS: Any claim in this doc exceeds the read ceiling of its sources
  (`assess.py check --strict` exits 3); Piece A silently assumes `T` or hides a
  bound; or a wrong-rule control passes undetected.
- VOID: A required source section (such as Blood's compiler implementation of
  `requires` or ownership rules) remains unread, leaving implementation-level
  claims `UNDETERMINED` / `UNCHECKED`.

---

### Battery 3: JinnZ2/method-layer

Target tools and paths:
- `branch_set.py` (candidate generators, cheapest discriminator first)
- `preference_free_rank.py` (`CriterionSpec`, `OUT_OF_ENVELOPE`,
  `TerminalCriterion` physics floor, Pareto fronts)
- `rank_detector.py` (scale vs sample-density control, if applicable to
  discretization sweeps)

Prototype pieces under test: Piece A and Piece B.

Planned checks:
1. Wrap Piece A's Landauer check as a `TerminalCriterion` physics floor in
   `preference_free_rank.py` and rank candidate ledger protocols on
   `bits_returned_per_energy` and `reversibility` without hidden weights.
2. Verify that non-equilibrium / reversible / missing-`T` cases return
   `OUT_OF_ENVELOPE` (or `UNKNOWN_*`), never a numeric score.
3. Record rival explanations for an energy-ledger failure (e.g., genuine
   Landauer violation vs quantization artifact vs misstated bath temperature)
   in `branch_set.py` so collapse happens at measurement, not intake.

Criteria:
- HOLDS: `preference_free_rank.py` places Landauer-compliant protocols on the
  Pareto front without weights, marks out-of-scope inputs `OUT_OF_ENVELOPE`,
  and `branch_set.py` orders discriminators by ascending cost.
- BREAKS: An out-of-scope or missing-`T` input receives a `SCORED` rank, or a
  Landauer-violating protocol dominates a compliant one.
- VOID: `rank_detector.py` is `NOT_APPLICABLE` unless a multi-scale state-space
  sweep is constructed; keep it marked VOID / NOT_APPLICABLE rather than
  forcing a synthetic point cloud.

---

### Battery 4: JinnZ2/shape-index

Target tools and paths:
- `shape_index/schema.py`, `shape_index/match.py`, `FALSIFIER.md`

Prototype pieces under test: Structural signatures extracted from Blood's
refinement + finite-model-check shapes and Piece A / Piece B.

Planned checks:
1. Draft a `CANDIDATE` shape entry for "thermodynamic floor gate on
   irreversible state erasure" using controlled structural slots (`gate_type`:
   `THRESHOLD`, `switch_direction`, `switch_periodicity`) with
   `constraint_stated=True` only if the Landauer constraint argument is written
   out in full.
2. Run `shape_index/match.py` (`explain()`) against existing entries (e.g.,
   `supply_coupled_draw`) to inspect structural vs lexical overlap separately.
3. Check `FALSIFIER.md` conditions: test whether a reversible-computing
   instance breaks the proposed shape entry and record any failure without
   deleting it.

Criteria:
- HOLDS: `match.py` separates structural and lexical scores cleanly; a valid
  `CANDIDATE` (or `MULTI_DOMAIN` if a second domain instance is cited) passes
  schema validation with explicit falsifiers.
- BREAKS: Match relies on lexical token overlap rather than structural slots,
  or `CONSTRAINT_IDENTIFIED` is claimed without an argued constraint, or
  falsifier cases break the signature (in which case mark status `BROKEN` and
  retain the record).
- VOID: Fewer than two independent domain instances exist, so multi-domain
  recurrence remains `CANDIDATE` / unconfirmed.

---

### Battery 5: Glyph Readings

Target tools and paths:
- `JinnZ2/formula-audit` Branch 3: `glyph/glyph_operator.py`
- `JinnZ2/Rosetta-Shape-Core`: `GLYPH_METHOD.md` (and `GLYPH_ORIGINS_AUDIT.md`
  for namespace collision checks)

Prototype pieces under test: Piece A and Piece B.

Planned checks:
1. `formula-audit` `glyph/glyph_operator.py` reading:
   * Feed Piece A / Piece B outputs as environment references with timestamps
     `at`, drift rates `rate_i`, explicit `energy_budget`, `time_budget`,
     `units` (`J`, `s`, `J/s`), and `purpose` (`SOLVE` vs `EXPLORE`).
   * Verify `unitaudit` checks `cost = drift_rate * time` and `energy = cost`.
   * Run `frame_edge` on the Landauer-floor scope (`{place, time, population}`):
     log `UPSTREAM`, `LAG`, `SHIFT`, `WHOSE` slots; confirm any unfilled slot
     sets `margin_required = true`.
   * Confirm ceiling: nothing the glyph writes is promoted above `PROPOSED`.
2. `Rosetta-Shape-Core` `GLYPH_METHOD.md` reading:
   * Draft function rows (`detects -> action -> validation`) for two readings:
     (a) Landauer erasure floor crossing:
         detects: irreversible bit erasure with `E_dissipated < N * k_B * T * ln(2)`
         action: refuse value / return shortest counterexample trace
         validation: `E_dissipated >= N * k_B * T * ln(2)` at explicit `T > 0`
         shape class: `threshold/jump`
         anchor: `E >= N * k_B * T * ln(2)` (`experiments/blood_shapes/physical_refinement.py`)
     (b) Energy-ledger conservation breach:
         detects: `E_stored + E_dissipated != E_total` or `E_stored < 0`
         action: halt BFS with `CONSERVATION_VIOLATION` / `NEGATIVE_ENERGY` and
                 shortest trace
         validation: invariant holds across all reachable states (`PROVED`)
         shape class: `block`
         anchor: `E_stored + E_dissipated = E_total` (`experiments/blood_shapes/physical_refinement.py`)
   * Check namespace collisions across `Rosetta-Shape-Core`,
     `Polyhedral-Intelligence`, and `Symbolic-sensor-suite` before assigning
     any symbol (keep glyph `"not assigned"` until collision check is run).

Criteria:
- HOLDS: `glyph_operator.py` passes unit checks, logs every rival and
  `frame_edge` slot, stays at `PROPOSED` ceiling, and replays branch 5
  identically; `GLYPH_METHOD.md` function rows carry valid anchors,
  shape-of-dynamics classes (no pictograph drift), and verified collision
  status.
- BREAKS: `glyph_operator.py` defaults a missing purpose/gain/drift rate or
  fails branch-5 sha256 replay; or a glyph symbol collides silently with an
  existing namespace entry (unlogged weld) or drifts into a pictograph.
- VOID: Collision check across all three glyph repos has not been run yet, or
  `frame_edge` slots remain unfilled (recorded as `VOID` with
  `margin_required = true`, never guessed).

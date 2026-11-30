# Bridge gaps — AI-actionable assessment of two repos

**Status: PROPOSED tooling over OBSERVED scans. Co-authored, CC0, stdlib only.**
Date of scan: 2026-11-30. Repos read, never edited:
`Geometric-to-Binary-Computational-Bridge` ("bridge") and `explorative-math` ("em").

`bridge_gaps.py` scans both repos' gap surfaces, assesses every gap on the axes
an AI consumer needs, and emits register-native rows plus experiment specs.
Derived by scanning — there is no hand-maintained gap list here to drift.

```sh
python bridge_gaps.py selftest                                   # 19 checks
python bridge_gaps.py scan  --bridge-root BRIDGE --em-root EM    # assessment table
python bridge_gaps.py emit  --bridge-root BRIDGE --em-root EM --out NEW_DIR
python bridge_gaps.py cross --bridge-root BRIDGE --em-root EM    # augmentation map
```

## What an AI needs to assess a gap (the four axes)

Each gap row is scored on:

| axis | values | meaning |
|---|---|---|
| `falsifier_state` | RUNNABLE / DECLARED / ABSENT | RUNNABLE: the repo's own `claims_index.py` finds a `check()` that exits nonzero on this claim. DECLARED: a refuter / "Resolved when" / falsifier text exists. ABSENT: VOID — recorded, never invented. |
| `evidence_state` | HARNESS / SNAPSHOT / NONE | a reproduction harness exists / only run artifacts exist / nothing |
| `cost_class` | FREE / TOOLCHAIN / ARTIFACT / JUDGMENT | FREE: stdlib, local, synthetic. TOOLCHAIN: needs GnuCOBOL. ARTIFACT: needs a checkpoint, dataset, or physical measurement. JUDGMENT: needs independently judged labels. Highest cost signal wins. |
| `runnable_now` | bool | falsifier declared AND (FREE, or TOOLCHAIN with `cobc` present) |

These axes answer the only questions an AI agent has before spending compute:
*can I tell if this is resolved? can I run it with what I have? what blocks it?*

## Scan results (2026-11-30, both repos)

- **162 gaps harvested**: 20 EBR rows + 4 research gaps + 125 live/open root-register
  claims (bridge); 13 open questions (em).
- **125 runnable now**, 25 with falsifier ABSENT, the rest blocked by cost:
  TOOLCHAIN 3, ARTIFACT 8, JUDGMENT 2.
- The bridge's own scanner classified **251 claim ids**: 104 have an executable
  falsifier pointed at them, 50 are PROSE — written down, nothing can fail on them.
  Those 50 are the bridge's cheapest gap class: each needs a `check()`, not a study.
- em's 13 open questions all carry "Resolved when:" probes — the rarest shape in
  the v1 gap register (44 of 5,206 rows had a fill condition). Harvesting them
  raises fill-condition coverage with zero new writing.

Important reading note: most of the 104 RUNNABLE register claims are *resolved
refutations* (ASF-*, ENG-*, TRD-* — known defects kept as specimens), not open
gaps. The genuinely open frontier is smaller and the axes separate it:
EBR_006 (UNVERIFIED), the four research gaps, and em's Q1–Q14.

## Actionable experiments, in order

**Runnable now, FREE:**

1. **em Q1–Q14** — 13 experiments with declared resolution probes and named
   toolkit pieces. Each is: run the named tools, log through `toolkit.loghook`,
   compare against the probe. This is the largest stock of fully-specified,
   zero-dependency experiments in the ecosystem.
2. **Rejection calibration (bridge RG-rejection-calibration)** — gated vs ungated
   threshold calibration on the pinned RVQ toy across seeds 0–9, with the
   deliberately broken rejector as control. The method paragraph in
   RESEARCH_GAPS.md is already a protocol; it needs a new harness importing the
   unchanged specimen, per the repo's own rule.
3. **claim_tools sweep** — run the bridge's `claim_tools.py` against every
   claim-emitting script in the repo, not just the round-1 toy. Closes the
   STRUCTURAL-hardcode class systematically instead of per-specimen.
4. **PROSE-claim conversion** — for each of the 50 PROSE claims, either write a
   `check()` or mark it definition. Mechanical, high-yield.

**Runnable now, cross-repo (see cross_map.json):**

5. **X2 replay sweep** — apply the bridge's printed-vs-executed pattern to all
   em run families. Proven live on `coxeter_plane` (see
   `run-2026-11-30/x2_replay_evidence.json`: 0 diffs at 1e-9, no volatile keys,
   observer slots VOID → CONTEXT_FREE_EXACT under the bridge's own T4 taxonomy).
6. **X1 claims-index on em** — the scan ran as part of this assessment; em has
   no claim register, so the FAIL-class census is the deliverable.

**Blocked, with the blocker named:**

7. **Semantic assignment (bridge, NOT_STUDIED)** — needs an identified NCM
   checkpoint and independently judged labels (ARTIFACT + JUDGMENT). The sim's
   planted-semantics protocol is the ready-made method; the blocker is purely
   the artifact. X6 in the cross map: em's probes become the measurement
   instruments once the checkpoint exists.
8. **Physical reading (bridge, UNDEFINED)** — needs a declared energetic system
   and a measurement protocol before any effort–flow vocabulary is allowed.
   Not an experiment yet; a contract.
9. **Representation contract / COBOL round trip** — TOOLCHAIN: runnable the
   moment `cobc` is on PATH (absent in this sandbox, so correctly marked blocked).

## Where the repos augment each other

Full machine-readable version: `run-2026-11-30/cross_map.json` (7 links, each
with a proof check and observed support counts). The short version:

| link | direction | augmentation |
|---|---|---|
| X1 | bridge → em | `claims_index.py` scanner gives em a FAIL-class census of its claims |
| X2 | bridge → em | replay-harness pattern verifies every seeded em run archive (proven live) |
| X3 | bridge → register | EBR refuters are register fill conditions; EBR_006 becomes a seedable gap |
| X4 | bridge → em | snapshot classes (T4) become resume rules for em run families |
| X5 | em → register | "Resolved when" probes are fill conditions — free coverage for the register |
| X6 | em → bridge | emlib probes as instruments for the semantic-assignment gap (blocked: checkpoint) |
| X7 | restart.py → both | one scanner over both repos' divergence/status logs seeds next experiments |

The structural finding: **the two repos independently built the two halves of
one loop.** em generates observations and questions (the forward half);
the bridge audits claims against execution (the adversarial half). The gap
register is the shared memory; restart.py is the verb that connects a marked
gap to the next run. Neither repo alone closes the loop — em has no audit
layer, the bridge has no question generator — and the joining tissue already
exists in the schemas: both write JSONL, both refuse to edit received
material, both treat disagreement as data.

## Limits of this scan

- Cost classification is a text heuristic; it misfiles a row when a gap's prose
  mentions a costly thing incidentally (EBR_005 reads ARTIFACT for the word
  "dataset"). The class is recorded with the row and cheap to override; it is
  an assessment aid, not a gate.
- The EBR parser reads the `— status —` heading format of the current
  CLAIM_TABLE.md; a format change fails loudly (zero rows parsed), not silently.
- `runnable_now` means *runnable in principle by a stdlib-Python agent with no
  credentials*; it says nothing about scientific priority, which is an audit
  decision, not a scan output.

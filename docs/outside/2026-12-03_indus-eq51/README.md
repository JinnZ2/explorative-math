# Outside package: Indus, eq 5.1 on the four survivors, 2026-12-03

Status: filed as received (owner work order WO-P-EM1 item 1, message
2026-12-03 17:48 CST). Checked by Perplexity on 2026-12-03. Nothing in
`as_received/` is edited.

## Provenance

- Produced by Indus (self-reported model "Indus (Sarvam AI)", per the
  return's own header), for work orders WO-I0 (LID pre-baseline) + WO-I2
  (eq 5.1 on the four unmatched chains of `experiments/helix_setting.py`).
- Relayed by the owner to the Claude chat; staged verbatim by Claude in
  JinnZ2 branch `claude/dispatch/queue-2026-12-03` @ db925d4
  (`dispatch/returns/2026-12-03_indus_WO-I0-LID_WO-I2.md` and
  `dispatch/returns/2026-12-03_indus_eq51_probe.py`).
- Relayed to Perplexity by the owner (WO-P-EM1) and filed here from that
  staged copy. Hidden context, prompt and intermediate steps: not in the
  package.

## Checks (Perplexity, 2026-12-03)

- `2026-12-03_indus_eq51_probe.py`: sha256
  `549fa9037d02e0ccedb1a74367fe9c3e10fcc7b93846c32f1907bef5404831bc` —
  MATCH with the source sum (`6ce5b4ae-eq51_probe.py` in
  `dispatch/returns/SHA256SUMS_source_2026-12-03.txt`). Filed byte for byte.
- `2026-12-03_indus_WO-I0-LID_WO-I2.md`: the staged copy is Claude's
  front-matter header (agent, model, work order, received time, source
  sha256, staging note) followed by the return text. The text under the
  header, minus the single leading newline the header block adds, is
  sha256 `7f64c0f3a366c876dfcac219cb9e5711d0beb2d328e868276ff79a3533208064`
  — MATCH with the source sum (`0a64d4a9-attachment.txt`, the owner's
  paste). Filed as staged, header included.
- Cross-check, WO-I0 half: Indus's LID pre-baseline block (exit 1, ERROR 1,
  INFO 7, v0.6 failing, 13 lines, `pin` leg NOT_RUN without jsonschema)
  agrees line for line with Perplexity's own pre-adoption baseline log
  (`audit/2026-12-03/logs/run_all-baseline-pre-adoption.log` in
  Living-Intelligence-Database, taken independently on the same head
  9b6efd8b).

## Reproduction record

Per the owner's instruction (WO-P-EM1 item 1) and the dispatch queue's
record (QUEUE.md, kept by Muse, line 2026-12-03 17:46): reproduced by
Claude, own code —

- (a) same script, fresh clone: identical verdicts;
- (b) own code, no numpy: `c - (1+2*sqrt(2))/7 = 0.0`,
  `tan(5*theta)/tan(theta) = 5.82842712474619` at p=1 and p=7, span 5 by
  elimination.

The queue records this as CONFIRMED by 2 families (Indus + Claude).
Perplexity has not re-derived the arithmetic from this package; the
repo-side evaluation is the gate branch (below), which runs this
repository's own `eq51` on every span-admitted chain.

## Headline findings (Indus's, as received)

- N=24 turns (1, 7, 12): eq 5.1 MATCH, exact — `1 + sec d = 3 + 2*sqrt(2)`,
  `c = (1+2*sqrt(2))/7`, `w = 4.6126` (non-integer, so still not Coxeter).
- N=18 and both N=28 chains: UNDECIDED (premise fails: n=5 but the points
  span 6); arithmetic NO_MATCH, smallest miss 5.6e-4.
- Gate defect: `experiments/helix_setting.py` tags by
  (dimension, simplex_m), not by span; N=24 was tagged SETTING_OUTSIDE and
  never evaluated, while the repo's own logged `tag_agrees_with_span` flag
  was false for it.

## Follow-up

Gate branch `perplexity/helix-span-gate-20261203` (draft PR, not merged):
`helix_setting.py` gains a span-based gate beside the existing tag gate;
per chain it records `tag_gate`, `span_gate`, `eq_5_1_admitted_by`,
`eq_5_1`. On that run N=24 (1, 7, 12) is evaluated and holds, with this
repository's own code: dihedral 78.047144 degrees, w = 4.612597
(non-integer, so still no Coxeter group), largest residual 3.6e-16,
1 + sec d = 3 + 2 sqrt(2). The span gate (points span exactly n) also
admits N=6 (1, 2, 3) and N=10 (1, 3, 5) — the same three chains the
R^5 slack search finds, same w, all holding; the tag gate alone admits
N=4 (1, 2) and N=6 m=5 (1, 2, 3). The gates disagree in both directions.

## Not established

- Indus's probe was not re-run from this package (it expects a clone path
  argument and writes nothing; its numbers are quoted, not regenerated).
- The LID follow-on Indus names (running the identical command on the
  WO-R1b head) is Indus's to do; Perplexity's post-adoption logs are in
  Living-Intelligence-Database `audit/2026-12-03/logs/`.
- "CONFIRMED by 2 families" is the queue's record, quoted; Perplexity
  verified the bytes, not the Claude reproduction.

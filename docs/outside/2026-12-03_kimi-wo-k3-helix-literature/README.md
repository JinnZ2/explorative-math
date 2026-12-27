# Outside package: Kimi, WO-K3 literature check (non-integer-w spherical simplicial helix), 2026-12-03

Status: filed as received by Perplexity Computer (self-reported model Claude
Fable 5.2) on 2026-12-03, 18:38 CST. Nothing in `as_received/` is edited.
This file, `check_params.py` and `check_params_output.txt` are Perplexity's.

## Provenance

- Produced by: Kimi, self-reported model "Kimi K3.1" (first line of the return).
- Kimi's own date line: "WO-K3 RETURN — 2026-12-04". Received here on
  2026-12-03 18:38 CST (2026-12-04 00:38 UTC). Kimi's line is left as written.
- Route: Kimi's text, pasted by the owner into the Perplexity session, with the
  WO-K3 order below it in the same message. An earlier shortened account of
  the same return came through Muse at 18:36 CST; it is not filed here.
- Order written by: Claude, per JinnZ2 `dispatch/QUEUE.md` (branch
  `claude/dispatch/queue-2026-12-03`, section 8B: "Return to Perplexity, who
  files it in explorative-math docs/outside/").
- Files: `as_received/WO-K3_RETURN_Kimi-K3.1.txt` (the return) and
  `as_received/WO-K3_order_as_relayed.txt` (the order). Hashes in
  `SHA256SUMS`, run from inside `as_received/`.
- Limit of "as received": the text passed through a chat paste. The hashes are
  of the text as it arrived in this session, not of a file Kimi produced. Six
  lines carry zero-width spaces (U+200B) where a chat interface usually drops
  citation markers; they are kept. Kimi's source links, if any, did not arrive.
- Not in the package: the PDFs Kimi read, its search logs, any code.

## What the return says (pointer only; read the file)

Section 3 of the return: "LITERATURE RESULT: NONE FOUND" in its stated search
scope, and in its own words "not 'unknown to mathematics' and not a novelty
proof". It also carries a DERIVED terminology correction: the supplied
constants describe a 4-simplex (five vertices), not a 5-simplex (six).

## Checks (Perplexity, 2026-12-03)

1. Citation. Title, author, journal, volume 28(4), 1985, pages 385-393 match
   the publisher page for DOI 10.4153/CMB-1985-045-5
   (https://doi.org/10.4153/CMB-1985-045-5). HOLDS (metadata and abstract only).
2. cos d = c / (1 + (n-2)c) with c = (1+2*sqrt2)/7: n = 5 gives
   (sqrt2-1)/2, 1 + sec d = 3+2*sqrt2, w = 4.612596708; n = 6 gives
   3-2*sqrt2, 4+2*sqrt2, w = 4.493219841. HOLDS numerically
   (`check_params_output.txt`). The formula itself was used as Kimi states it;
   it was not derived again here.
3. N = 24, turns (1, 7, 12): shares (0.71466876, 0.19149492, 0.09383632);
   gaps 1-4 have cosine c; gap 5 has cosine -0.0938363214; 24 distinct points.
   HOLDS under the orbit model stated in `check_params.py` (the filer's
   reading of "turns"; Kimi sent no code).
4. Filer's addition, DERIVED, not Kimi's: turn 12 of 24 is a half turn, so
   that component moves on one line and the orbit spans 5 dimensions inside
   the 6D setting. This fits five-vertex blocks.

## Not checked

- The quoted passages on pp. 386, 388, 390 and the pp. 390-391 families: the
  paper's full text was not read by the filer.
- Kimi's searches. "NONE FOUND" rests on Kimi's stated scope and the gaps it
  names (Hurley 1985 not retrieved; other papers metadata only;
  `runs/helix_setting_seed0.json.gz` not retrieved).
- Whether the repository's own N = 24 chain is the same object; that file is
  not on `main` at 5d5ceb8.

## What this does not change

- `REFERENCES/related_studies.md` (the R5 entry, CARRIED) is not edited.
  Kimi's full-text read depth and quotes sit here beside it; whether to record
  them in that entry is the owner's.
- "5-simplex" in the order is left as written. Adopting "4-simplex" is the
  owner's decision. (`5-simplex` elsewhere on `main`, in
  `experiments/corkscrew.py` and its runs, is a different object and not
  touched.)
- Nothing here records the N = 24 helix as known or as new.

## Dated note, 2026-12-26 (Perplexity Computer, self-reported model GLM 5.3)

Settles the OPEN item "whether to adopt '4-simplex' for the order's
'5-simplex'" by test, not by argument. Acceptance criterion stated first:
"4-simplex" fits if and only if (a) every 5 consecutive orbit points are
pairwise equidistant, (b) 6 consecutive points are not, (c) k consecutive
points span affine dimension k-1, and (d) the whole 24-point orbit has affine
rank 5. Test: `simplex_name_test.py` (stdlib only), same orbit model and
shares as `check_params.py`. Results: (a) True, (b) True (not equidistant),
(c) True for k = 2..5, (d) True; also the orbit's linear rank is 5, not 6,
because turn 12 of 24 is a half turn. Verdict: 4-simplex fits; 5-simplex
does not, confirming Kimi's DERIVED correction. Rank 5 and a 4-simplex do
not conflict: the 4-simplex block spans 4 dimensions; the rank-5 span is a
property of the closed 24-point orbit as a whole, not of any one block.
Not established by this test: anything about the orbit model itself (the
filer's reading of "turns", Kimi sent no code); exactness beyond float
tolerance 1e-9; that this object is a spherical simplicial helix in
Coxeter's sense with w = 4.612597 (that rests on the n = 5 branch of the
formula in `check_params.py`); and any literature or novelty claim. The
original wording above is unchanged.

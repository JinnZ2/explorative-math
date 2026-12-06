#!/usr/bin/env python3
"""claims/check.py -- check a claims record against the run files. CC0. Co-authored.

Status: PROPOSED. Passes its own tests within tested scope. Not established:
that the vocabulary below is complete for exploratory geometry, or that the
ceiling rules catch every overclaim.

What it does
------------
Reads claims/claims.json (or --file), and for every claim:

  vocabulary   status, support, tier, kind, independence routes, error types,
               decision states are closed sets (study-aperture's, reused;
               no new words except the field tag, which names a number field)
  binding      each binding names a run file, its sha256 and a JSON key path;
               the file must exist, hash the same, the path must resolve and
               the value must equal `expect` (floats: within the binding's tol)
  ceiling      the arithmetic tier caps what a claim may say:
                 IDENTITY  needs tier EXACT                      else FLAGGED
                 NONE_FOUND, on ANY tier, needs `sampling` {method, n, measure_zero};
                   support no higher than PARTIALLY_SUPPORTED   else FLAGGED,
                   unless tier EXACT and sampling.method == "exhaustive"
                   (a finite set searched in full, in exact arithmetic)
                 tier FLOAT needs field R_float and, if SUPPORTED, a tolerance
                 tier EXACT may not use field R_float
  independence a route from SECOND_BUILD / INDEPENDENT_CODE / CROSS_FAMILY_RERUN
               COUNTS only if it names its `family` from the closed FAMILY set, the
               family is not the writer's (the record's `writer_family` plus every
               SAME_BUILD family in the record, GPT WO-GR13), its
               `return` {path, sha256} is a file FILED under docs/outside/<filing>/
               whose SHA256SUMS lists that hash and name (Grok WO-X2), its
               `work_order` appears in that file's text, and no other route uses
               the same return. Each family counts once. Counted routes are listed:
               the return's attribution is not authenticated (GPT WO-GR12). A route that fails any of these is listed, not counted
               (Indus, 2026-12-06: a Grok witness was nearly recorded for a run Grok
               did not produce). SUPPORTED with no counted route = FLAGGED; an
               UNDECLARED route counts as not independent and is listed
  status       PROPOSED (not yet run) may only carry support UNTESTED or UNDECLARED
  field move   from_field differs from field and no transfer_note = violation
  dropouts     each entry names N (or chain) and is kept (kept: true)
  decisions    RESOLVED needs answer AND by; DEFERRED needs reason

Missing values stay values: UNDECLARED is accepted in any slot and listed as
incompleteness, never treated as zero, absence or completion.

Report: incompleteness first, then FLAGGED, then each claim.
Exit: 0 VALID (may be incomplete) · 1 violations · 3 FLAGGED under --strict.

stdlib only. No network.
"""
import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
import emlib  # noqa: E402

SCHEMA = "explorative-math/claims/1"
U = "UNDECLARED"

STATUS = {"OBSERVED", "DERIVED", "PROPOSED", U}
SUPPORT = {"SUPPORTED", "PARTIALLY_SUPPORTED", "UNSUPPORTED", "CONTRADICTED",
           "UNTESTED", "UNDETERMINED", U}
SUPPORT_RANK = {"SUPPORTED": 3, "PARTIALLY_SUPPORTED": 2}
TIER = {"EXACT", "FLOAT", "SAMPLED", U}
KIND = {"IDENTITY", "VALUE", "PATTERN", "NONE_FOUND", U}
ROUTE = {"SAME_BUILD", "SECOND_BUILD", "INDEPENDENT_CODE", "CROSS_FAMILY_RERUN",
         "SAME_FAMILY_RERUN", U}
INDEPENDENT = {"SECOND_BUILD", "INDEPENDENT_CODE", "CROSS_FAMILY_RERUN"}
# model families, closed set (GPT WO-GR12: "anthropic (claude)" escaped the exact-string
# writer check and "sarvam ai (indus)" counted beside "Sarvam AI (Indus)"). One canonical
# word per developer; an alias is not resolved, it is a vocabulary violation. Add a family
# here, in one place, when a new one joins.
FAMILY = {"ANTHROPIC", "OPENAI", "SARVAM", "MOONSHOT", "XAI", "GOOGLE", "DEEPSEEK",
          "ZHIPU", "MISTRAL", "META", U}
ERROR_TYPES = {"E1_DROPPED_VARIABLE", "E2_STALE_CONDITIONS",
               "E3_DEFAULTED_SLOT", "E4_UNCHECKED_OBSERVER"}
DECISION = {"DETECTED", "UNRESOLVED", "RESOLVED", "DEFERRED", "NOT_APPLICABLE"}
OPEN_DECISION = {"DETECTED", "UNRESOLVED", "DEFERRED"}

# number fields: Q, Q(phi), Q(sqrt2,sqrt3), Q(zeta_24), Q(cos 2pi/9), R_float
FIELD_RE = re.compile(r"^(Q|Q\([^()]+\)|R_float)$")
# slots kept void until the narrative route is built (PROPOSED, see CARD.md)
VOID_SLOTS = ("narrative_source", "lojban_form", "cobol_record")


def _sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def _held_text(ret, root):
    """A route's return: {path, sha256}, a file in this repo with that hash. Its text, or None."""
    if not isinstance(ret, dict) or not ret.get("path") or not ret.get("sha256"):
        return None
    rel = Path(str(ret["path"]).lstrip("./"))
    if rel.is_absolute() or ".." in rel.parts:
        return None
    f = Path(root) / rel
    if not f.is_file() or _sha256(f) != str(ret["sha256"]).strip().lower():
        return None
    # Grok WO-X2: a copy of a held return with the work-order string appended, rehashed and
    # placed anywhere in the repo, counted. A return now counts only if it was FILED: it sits
    # under docs/outside/<filing>/ and that filing's SHA256SUMS lists its hash and name. A
    # forgery then has to edit a filing manifest too (a visible change in history); code
    # cannot see past that, and every counted route still says attribution is unauthenticated.
    parts = rel.parts
    if len(parts) < 3 or parts[0] != "docs" or parts[1] != "outside":
        return None
    manifest = Path(root) / parts[0] / parts[1] / parts[2] / "SHA256SUMS"
    if not manifest.is_file():
        return None
    listed = {tuple(line.split(None, 1)) for line in
              manifest.read_text(encoding="utf-8").splitlines() if line.strip()}
    if (str(ret["sha256"]).strip().lower(), f.name) not in {(h, n.strip().lstrip("*"))
                                                             for h, n in listed}:
        return None
    return f.read_bytes().decode("utf-8", "replace")


def _held(ret, root):
    return _held_text(ret, root) is not None


def _resolve(obj, path):
    for key in path:
        if isinstance(obj, list):
            if not isinstance(key, int) or not -len(obj) <= key < len(obj):
                raise KeyError(key)
        elif not isinstance(obj, dict) or key not in obj:
            raise KeyError(key)
        obj = obj[key]
    return obj


def _equal(got, expect, tol):
    if isinstance(expect, bool) or not isinstance(expect, (int, float)):
        return got == expect
    if not isinstance(got, (int, float)) or isinstance(got, bool):
        return False
    return abs(got - expect) <= (tol or 0.0)


def check(record, root=ROOT):
    """Return (violations, flagged, incomplete): lists of strings."""
    v, flagged, inc = [], [], []
    if record.get("schema") != SCHEMA:
        v.append(f"schema {record.get('schema')!r} is not {SCHEMA!r}")
    seen = set()
    # every route's return, registered before any route is judged (Kimi WO-K10: a route
    # rejected early never registered its return, so a second route could reuse it)
    return_users = {}
    for c in record.get("claims", []):
        for i, r in enumerate(c.get("independence", []) or []):
            ret = r.get("return") if isinstance(r, dict) else None
            if isinstance(ret, dict) and ret.get("sha256"):
                return_users.setdefault(str(ret["sha256"]).strip().lower(), []).append(
                    (c.get("id", "?"), i))
    for key, users in return_users.items():
        if len(users) > 1:
            v.append(f"one return (sha256 {key[:12]}...) backs {len(users)} routes: {users}")
    shared = {k for k, u in return_users.items() if len(u) > 1}
    wf = record.get("writer_family")
    if wf in (None, "", U) or wf not in FAMILY:
        v.append(f"writer_family {wf!r} missing or not in vocabulary: the record must name the "
                 f"family that wrote it")
    record_writers = {wf} if wf in FAMILY and wf != U else set()
    for c in record.get("claims", []):
        for r in c.get("independence", []) or []:
            if isinstance(r, dict) and r.get("route") == "SAME_BUILD":
                if r.get("family") in FAMILY and r.get("family") != U:
                    record_writers.add(r["family"])
                else:
                    inc.append(f"claim {c.get('id', '?')}: a SAME_BUILD route has no family; "
                               f"the record's writer_family still applies")
    for c in record.get("claims", []):
        cid = c.get("id", "?")
        if cid in seen:
            v.append(f"claim {cid}: duplicate id")
        seen.add(cid)
        for key, vocab in (("status", STATUS), ("support", SUPPORT),
                           ("tier", TIER), ("kind", KIND)):
            val = c.get(key, U)
            if val not in vocab:
                v.append(f"claim {cid}: {key} {val!r} not in vocabulary")
            if val == U:
                inc.append(f"claim {cid}: {key} UNDECLARED")
        field = c.get("field", U)
        if field == U:
            inc.append(f"claim {cid}: field UNDECLARED")
        elif not FIELD_RE.match(field):
            v.append(f"claim {cid}: field {field!r} is not Q, Q(...) or R_float")
        tier, kind, sup = c.get("tier", U), c.get("kind", U), c.get("support", U)

        # ceiling: the arithmetic tier caps the claim
        if tier == "EXACT" and field == "R_float":
            v.append(f"claim {cid}: tier EXACT with field R_float")
        if tier == "FLOAT" and field not in ("R_float", U):
            v.append(f"claim {cid}: tier FLOAT but field {field} (an exact field)")
        if tier == "FLOAT" and sup == "SUPPORTED" and c.get("tolerance") in (None, U):
            v.append(f"claim {cid}: FLOAT and SUPPORTED without a tolerance")
        if kind == "IDENTITY" and tier != "EXACT":
            flagged.append(f"claim {cid}: IDENTITY on tier {tier} (ceiling: EXACT)")
        if kind == "NONE_FOUND":
            # the rule follows the claim kind, not the tier word (Indus WO-GR4, hole 1)
            s = c.get("sampling")
            ok = isinstance(s, dict) and all(k in s for k in
                                             ("method", "n", "measure_zero"))
            if not ok:
                v.append(f"claim {cid}: NONE_FOUND on tier {tier} needs sampling "
                         f"{{method, n, measure_zero}}")
            exhaustive = ok and tier == "EXACT" and s.get("method") == "exhaustive"
            if exhaustive:
                # the one place a declared word lifts a ceiling: keep it visible
                # (Indus, 2026-12-05). This tool does not check the search was exhaustive.
                inc.append(f"claim {cid}: exhaustive search declared (n={s.get('n')}), "
                           f"not checked by this tool")
            if (not exhaustive and
                    SUPPORT_RANK.get(sup, 0) > SUPPORT_RANK["PARTIALLY_SUPPORTED"]):
                flagged.append(f"claim {cid}: NONE_FOUND on tier {tier} graded {sup} "
                               f"(ceiling: PARTIALLY_SUPPORTED unless EXACT + exhaustive)")
        if c.get("status") == "PROPOSED" and sup not in ("UNTESTED", U):
            # Indus WO-GR4, hole 3
            v.append(f"claim {cid}: status PROPOSED (not yet run) graded {sup}")

        # field move
        frm = c.get("from_field")
        if frm not in (None, U, field) and not c.get("transfer_note"):
            v.append(f"claim {cid}: moves {frm} -> {field} with no transfer_note")

        # independence
        routes = c.get("independence", [])
        names = []
        for r in routes:
            rt = r.get("route", U)
            if rt not in ROUTE:
                v.append(f"claim {cid}: route {rt!r} not in vocabulary")
            names.append(rt)
        # UNDECLARED is not independent (Indus WO-GR4 hole 2; Kimi WO-GR4 3c)
        if not routes:
            inc.append(f"claim {cid}: independence UNDECLARED")
        for n in names:
            if n == U:
                inc.append(f"claim {cid}: an independence route is UNDECLARED")
        # family, held return, writer's family, each family once (Indus notes, 2026-12-06)
        # GPT WO-GR13: a per-claim writer set built from SAME_BUILD fields emptied when that
        # field went UNDECLARED, and an ANTHROPIC witness then counted. The writer's family is
        # declared once for the record and joined with every SAME_BUILD family in it.
        writer = set(record_writers)
        counted = {}
        for i, r in enumerate(routes):
            fam = r.get("family")
            if fam not in (None, "") and fam not in FAMILY:
                v.append(f"claim {cid}: route {i} family {fam!r} not in vocabulary "
                         f"{sorted(FAMILY - {U})}")
            if r.get("route") not in INDEPENDENT:
                continue
            tag = f"claim {cid}: route {i} ({r['route']}"
            if fam in (None, "", U) or fam not in FAMILY:
                inc.append(f"{tag}): family UNDECLARED or not in vocabulary, not counted")
                continue
            tag += f", {fam}"
            if fam in writer:
                flagged.append(f"{tag}): same family as the writer, not counted")
                continue
            ret = r.get("return")
            if isinstance(ret, dict) and str(ret.get("sha256", "")).strip().lower() in shared:
                inc.append(f"{tag}): its return backs another route too, not counted")
                continue
            text = _held_text(ret, root)
            if text is None:
                inc.append(f"{tag}): return not held in this repo (path + sha256), "
                           f"asserted, not counted")
                continue
            # GPT WO-GR12: a held file can be handed to a route it does not belong to. The
            # route names its work order and the order id must appear in the return's text;
            # one held return backs one route in the whole record.
            wo = r.get("work_order")
            if not wo or wo == U or wo not in text:
                inc.append(f"{tag}): work order {wo!r} not found in the held return, "
                           f"not counted")
                continue
            if r.get("head_sha") in (None, "", U):
                inc.append(f"{tag}): head SHA not stated")
            if fam in counted:
                inc.append(f"{tag}): family already counted by route {counted[fam]}, "
                           f"counted once")
                continue
            counted[fam] = i
            inc.append(f"{tag}): counted; return held and names {wo}, attribution not "
                       f"authenticated (a reader must open it)")
        # an empty list is the same state as only non-independent routes (Grok WO-GR4)
        if sup == "SUPPORTED" and not counted:
            flagged.append(f"claim {cid}: SUPPORTED on {sorted(set(names))} only "
                           f"(no independent route counted: family named, not the "
                           f"writer's, return held)")

        for e in c.get("error_types", []):
            if e not in ERROR_TYPES:
                v.append(f"claim {cid}: error type {e!r} not in vocabulary")

        for d in c.get("dropouts", []):
            if "N" not in d and "chain" not in d:
                v.append(f"claim {cid}: dropout without N or chain")
            if d.get("kept") is not True:
                v.append(f"claim {cid}: dropout not kept (dropouts are data)")

        # bindings to run files
        bindings = c.get("bindings", [])
        if not bindings and c.get("status") != "PROPOSED":
            inc.append(f"claim {cid}: no binding to a run file")
        for i, b in enumerate(bindings):
            tag = f"claim {cid} binding {i}"
            p = root / b.get("run", "")
            if not b.get("run") or not p.is_file():
                v.append(f"{tag}: run file {b.get('run')!r} not found")
                continue
            if b.get("sha256") != _sha256(p):
                v.append(f"{tag}: {b['run']} changed since the claim was bound "
                         f"(sha256 differs)")
            try:
                got = _resolve(emlib.load_run(p), b.get("path", []))
            except (KeyError, TypeError):
                v.append(f"{tag}: path {b.get('path')} does not resolve")
                continue
            if "expect" in b and not _equal(got, b["expect"], b.get("tol")):
                v.append(f"{tag}: {got!r} != expect {b['expect']!r}")

        for slot in VOID_SLOTS:
            if c.get(slot) is not None:
                inc.append(f"claim {cid}: {slot} filled while the route is PROPOSED")
        if sup in ("UNTESTED", "UNDETERMINED"):
            inc.append(f"claim {cid}: {sup}")

    for d in record.get("decisions", []):
        did, st = d.get("id", "?"), d.get("state")
        if st not in DECISION:
            v.append(f"decision {did}: state {st!r} not in vocabulary")
        if st == "RESOLVED" and (not d.get("answer") or not d.get("by")
                                 or U in (d.get("answer"), d.get("by"))):
            v.append(f"decision {did}: RESOLVED needs answer AND by")
        if st == "DEFERRED" and not d.get("reason"):
            v.append(f"decision {did}: DEFERRED without a reason")
        if st in OPEN_DECISION:
            inc.append(f"decision {did}: {st}")
    return v, flagged, inc


def report(record, violations, flagged, incomplete):
    out = ["# claims report", ""]
    out.append(f"verdict: {'INVALID' if violations else 'VALID'}"
               f"{' · FLAGGED' if flagged else ''}"
               f"{' · INCOMPLETE' if incomplete else ''}")
    for title, items in (("incompleteness", incomplete), ("flagged", flagged),
                         ("violations", violations)):
        out += ["", f"## {title}"] + ([f"- {x}" for x in items] or ["- none"])
    out += ["", "## claims"]
    for c in record.get("claims", []):
        out.append(f"- **{c.get('id')}** [{c.get('status', U)} · "
                   f"{c.get('support', U)} · {c.get('kind', U)} · "
                   f"tier {c.get('tier', U)} · field {c.get('field', U)}] "
                   f"{c.get('text', '')}")
    return "\n".join(out) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--file", default=str(ROOT / "claims" / "claims.json"))
    ap.add_argument("--strict", action="store_true",
                    help="exit 3 when FLAGGED (valid, not clean)")
    a = ap.parse_args(argv)
    record = json.loads(Path(a.file).read_text())
    v, f, inc = check(record)
    sys.stdout.write(report(record, v, f, inc))
    if v:
        return 1
    if f and a.strict:
        return 3
    return 0


if __name__ == "__main__":
    sys.exit(main())

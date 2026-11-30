#!/usr/bin/env python3
"""
restart -- the loop's last verb: turn marked gaps and observer divergence into seeded next systems.

Status: v0, co-authored, 2026-11-30. Companion to gaps.py (register) and
explorative_math (archive). Reads both, writes NATIVE gap rows (same schema as
`gaps.py add`) plus PROPOSED experiment specs. Implemented: `scan` (candidate
restart events), `seed` (write a NATIVE row + spec), `spec` (emit/re-emit one
spec), `children` (the opens_next graph, derived at read time), `selftest`.

NOT established: that a candidate event SHOULD open a gap (scan lists
candidates; seeding is a decision, attributed to whoever runs `seed`); that a
PROPOSED spec's params fit the fill condition (params come from the caller,
never inferred from free text); that any seeded gap will be filled. A search or
scan hit never sets FILLED; audit does (register rule, unchanged).

WHAT AN AI CONSUMER NEEDS (design contract):
  1. one entry point, complete --help; JSONL on stdout, chatter on stderr
  2. deterministic ids -> `seed` is idempotent: re-running it changes nothing
  3. no silent inference: every derived edge carries method + status DERIVED;
     spec params are caller-supplied or VOID, never guessed from prose
  4. append-only: parent rows are never mutated; opens_next edges are the
     inverse of `reconstructs`, computed at read time, labeled DERIVED
  5. VOID discipline: empty -> null, never dropped, never invented
  6. provenance at write time: raised_by is a channel/context, never a name
  7. refusal is data: a seed without enough structure leaves a REFUSED record
     with a named reason, never a partial spec

stdlib only, no network.

  python3 restart.py scan --register gaps_v1.jsonl --dataset runs/geometry
  python3 restart.py seed --parent G-78daf21db7c3 --register gaps_v1.jsonl \
      --statement "does a dependency parse close the C1 bug class?" \
      --fill-condition "run on 1k flagged sentences, zero C1 recurrence" \
      --experiment geometry --params '{"dimensions":"2,8,32","samples":32}' \
      --raised-by "agent session" --model "Kimi K3" --session "<url>"
  python3 restart.py spec --seed G-... --native native.jsonl
  python3 restart.py children --id G-78daf21db7c3 --register gaps_v1.jsonl
  python3 restart.py selftest
"""
import argparse, datetime, hashlib, json, os, sys

VOID = None
SPEC_METHOD = "restart.py v0: caller-supplied params over named experiment family"
EDGE_METHOD = "restart.py v0: inverse of provenance.reconstructs, read-time"
SCHEMA_VERSION = "restart.v0"


def now_z():
    return datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


def load_jsonl(path):
    if not path or not os.path.exists(path):
        return []
    with open(path, encoding="utf-8") as f:
        return [json.loads(l) for l in f if l.strip()]


def append_jsonl(path, row):
    with open(path, "a", encoding="utf-8") as f:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")


def emit(rows, fmt, line_fn):
    try:
        if fmt == "jsonl":
            for r in rows:
                print(json.dumps(r, ensure_ascii=False))
        elif fmt == "ids":
            for r in rows:
                print(r.get("id"))
        else:
            for r in rows:
                print(line_fn(r))
        print(f"# {len(rows)} rows", file=sys.stderr)
    except BrokenPipeError:
        # piping into head/jq is normal agent usage; exit quietly
        os._exit(0)


# ---------------------------------------------------------------- scan

def scan_register(rows):
    """Candidate restart events from the register. Candidates, not findings."""
    out = []
    for r in rows:
        state = (r.get("native_state") or "").lower()
        if state in ("filled", "partial"):
            out.append({"kind": "state_change", "status": "OBSERVED",
                        "gap_id": r["id"], "repo": r["repo"],
                        "detail": f"state={r['native_state']}",
                        "evidence": {"register_row": r["id"]},
                        "note": "audit-set state; what does the fill open?",
                        "certainty": "row state observed; restart need is PROPOSED"})
        elif r.get("fill_condition") and state not in ("filled", "partial", "rejected"):
            # R06 fix: an already-searched row is not unsearched, whatever the hits say
            searched = bool(r.get("last_searched")) or \
                (r.get("search_state") not in (VOID, "", "unsearched"))
            if searched:
                continue
            out.append({"kind": "fillable_unsearched", "status": "OBSERVED",
                        "gap_id": r["id"], "repo": r["repo"],
                        "detail": (r["fill_condition"] or "")[:140],
                        "evidence": {"register_row": r["id"]},
                        "note": "has fill_condition, never searched; searchable",
                        "certainty": "row fields observed; candidacy is PROPOSED"})
    return out


def scan_dataset(dataset):
    """Candidate restart events from an explorative_math dataset."""
    out = []
    records = {r["id"]: r for r in load_jsonl(os.path.join(dataset, "records.jsonl"))}
    for d in load_jsonl(os.path.join(dataset, "divergence.jsonl")):
        if d.get("event") in ("opened", "changed"):
            out.append({"kind": "divergence", "status": "DERIVED",
                        "gap_id": VOID, "repo": VOID,
                        "event_id": d["id"],
                        "detail": f"entry {d['entry_id']}: {d.get('event')} "
                                  f"{d.get('previous_values')} -> {d.get('values')}",
                        "evidence": {"dataset": dataset, "divergence_id": d["id"],
                                     "entry_id": d["entry_id"],
                                     "rule": d.get("derivation_rule", VOID)},
                        "note": "human/AI interests disagree here; the disagreement is the opening",
                        "certainty": f"edge derived by {d.get('derivation_rule', VOID)}"})
    # R07 fix: annotations are append-only reports; the LATEST report per
    # (entry, slot) is the effective value — mirroring the repo's own
    # iter_expected_divergence replay rule, named in each event's evidence
    latest = {}
    for a in load_jsonl(os.path.join(dataset, "observers.jsonl")):
        latest[(a.get("entry_id"), a.get("slot"))] = a
    for (entry, slot), a in latest.items():
        if slot == "ai_interest" and a.get("value") is True:
            rec = records.get(entry, {})
            out.append({"kind": "ai_interest", "status": "OBSERVED",
                        "gap_id": VOID, "repo": VOID,
                        "detail": f"entry {entry} marked ai_interest=true",
                        "evidence": {"dataset": dataset, "annotation_id": a["id"],
                                     "entry_id": entry,
                                     "observer": a.get("observer", VOID),
                                     "reason": a.get("reason", VOID),
                                     "params": rec.get("params", VOID),
                                     "rule": "latest_annotation_wins:v0 (same replay rule as "
                                             "explicit_nonnull_boolean_disagreement:v1)"},
                        "note": "AI curiosity landed; a compression target exists",
                        "certainty": "annotation observed; restart need is PROPOSED"})
    return out


def cmd_scan(a):
    events = []
    if a.register:
        events += scan_register(load_jsonl(a.register))
    if a.native:
        events += scan_register(load_jsonl(a.native))
    if a.dataset:
        events += scan_dataset(a.dataset)
    emit(events, a.fmt, lambda e: f'{e["kind"]:<20} {e["status"]:<9} '
                                  f'{e.get("gap_id") or "-":<15} {e["detail"][:110]}')


# ---------------------------------------------------------------- seed

def canonical_params(text):
    """Parse --params to a canonical form, or fail loudly.
    R02: key order and whitespace never affect identity (json.dumps sort_keys).
    R03: valid JSON that is not an object REFUSES; the command builder maps keys."""
    try:
        params = json.loads(text)
    except json.JSONDecodeError:
        return VOID, "--params is not valid JSON; VOID, not guessed"
    if not isinstance(params, dict):
        return VOID, "--params must be a JSON object (got %s); arrays/numbers/strings REFUSED" \
                     % type(params).__name__
    return params, VOID


def seed_key(parent, statement, experiment, params, fill_condition,
             param_err=VOID, param_text=VOID):
    """R01: the fill condition is part of the seed's identity — the same question
    investigated against a different fill condition is a different investigation.
    R10 (corrected 2026-11-30 by Perplexity, on the owner's go-ahead): refused
    params are part of identity too. Before, a refused --params and no --params
    both keyed as "", so a refused seed blocked a later param-less one."""
    if params is not VOID:
        canon = json.dumps(params, sort_keys=True)
    elif param_err:
        try:
            canon = "REFUSED:" + json.dumps(json.loads(param_text), sort_keys=True)
        except json.JSONDecodeError:
            canon = "REFUSED:" + param_text.strip()
    else:
        canon = ""
    return f"{parent}|{statement}|{experiment or ''}|{canon}|{fill_condition or ''}"


def append_atomic(pairs):
    """R05 mitigation: both rows go to one tmp file first, then append as a single
    Python call per file with the tmp as recovery record. A kill can still split
    the two appends (two files, no shared lock — named limitation, not hidden);
    the tmp lets an auditor replay the spec. Existing files are never modified."""
    import tempfile
    fd, tmp = tempfile.mkstemp(prefix=".restart-", suffix=".pending")
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        for _, row in pairs:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
    try:
        for path, row in pairs:
            append_jsonl(path, row)
        os.remove(tmp)
    except OSError:
        raise RuntimeError(f"append failed; recovery record left at {tmp}")

def native_row(a, seed_id, parent_row):
    st = a.statement.strip()
    return {
        "id": seed_id,
        "repo": a.repo or (parent_row or {}).get("repo") or VOID,
        "path": a.path or VOID, "line": a.line or VOID, "commit": VOID,
        "tier": "N", "source_format": "native_add",
        "heading": a.heading or VOID,
        "statement": st,
        "native_id": a.native_id or VOID,
        "native_state": a.state or "unowned",
        "native_kind": a.kind or VOID,
        "native_fields": VOID,
        "fill_condition": a.fill_condition or VOID,
        "fill_condition_source": "written_at_add" if a.fill_condition else VOID,
        "dedupe_key": " ".join(st.lower().split()[:12]),
        "cluster": VOID,
        "queries": VOID, "watch": VOID, "search_state": VOID, "last_searched": VOID,
        "hits": VOID, "opens_next": VOID, "blocks": VOID,
        "blocked_by": [a.parent] if a.parent else VOID,
        "provenance": {
            "provenance_mode": "NATIVE",
            "written_at": now_z(),
            "raised_by": a.raised_by or VOID,   # channel/context, never a personal name
            "model": a.model or VOID,
            "session": a.session or VOID,
            "source_context": a.source_context or VOID,
            "reconstructs": a.parent or VOID,   # the gap/divergence this restarts from
        },
    }


def spec_row(a, seed_id, params):
    """PROPOSED experiment spec; params caller-supplied or the row REFUSES."""
    base = {"id": seed_id.replace("G-", "S-"), "schema": SCHEMA_VERSION,
            "seed_id": seed_id,
            "addresses_fill_condition": a.fill_condition or VOID,
            "method": SPEC_METHOD, "written_at": now_z()}
    if not a.experiment:
        return dict(base, status="REFUSED", tool=VOID, experiment=VOID, params=VOID,
                    reason="no experiment family named; spec params are never inferred")
    # R04: an unknown family REFUSES when a family list is available;
    # without one the spec is PROPOSED but explicitly marked UNVALIDATED
    known = getattr(a, "known_families", VOID)
    if known is not VOID:
        if a.experiment not in known:
            return dict(base, status="REFUSED", tool="explorative_math",
                        experiment=a.experiment, params=VOID,
                        reason=f"family {a.experiment!r} not in known families {sorted(known)}")
        validated = True
    else:
        validated = False
    if params is VOID:
        params = {}
    cmd = ["python", "-m", "explorative_math", a.experiment, "--out", f"runs/{seed_id}"]
    for k, v in params.items():
        cmd += ["--" + k.replace("_", "-"), str(v)]
    return dict(base, status="PROPOSED", tool="explorative_math",
                experiment=a.experiment, params=params, command=cmd,
                family_validated=validated, reason=VOID,
                note="PROPOSED until a run archive exists and audit accepts it; "
                     "a run never sets the parent gap FILLED by itself")


def cmd_seed(a):
    if not a.statement or not a.statement.strip():
        sys.exit("statement required")
    register = load_jsonl(a.register)
    native = load_jsonl(a.native)
    parent_row = next((r for r in register + native if r["id"] == a.parent), VOID)
    if a.parent and parent_row is VOID and not a.parent.startswith("divergence-"):
        sys.exit(f"parent {a.parent} not found in register/native; VOID, not guessed")
    if a.parent and a.parent.startswith("divergence-") and parent_row is VOID:
        parent_row = VOID   # R08: dataset event ids live outside the register; link lands on the row
    params, param_err = (canonical_params(a.params) if a.params else (VOID, VOID))
    if a.families:
        a.known_families = set(x.strip() for x in a.families.split(",") if x.strip())
    else:
        a.known_families = VOID
    # deterministic id -> idempotent re-seeding (AI need #2); R01/R02 fixed in seed_key
    key = seed_key(a.parent or "", a.statement.strip(), a.experiment, params, a.fill_condition,
                   param_err, a.params)
    seed_id = "G-" + hashlib.sha256(key.encode()).hexdigest()[:12]
    if any(r["id"] == seed_id for r in native):
        print(json.dumps({"id": seed_id, "status": "EXISTS",
                          "note": "idempotent: identical seed already present, nothing appended"}))
        return
    row = native_row(a, seed_id, parent_row)
    if a.parent and a.parent.startswith("divergence-"):
        # R08: a divergence event is not a register row; the link lands on the row
        row["blocked_by"] = VOID
        row["provenance"]["reconstructs"] = VOID
        row["native_fields"] = {"restart_from": a.parent}
    if param_err:
        spec = {"id": seed_id.replace("G-", "S-"), "schema": SCHEMA_VERSION,
                "status": "REFUSED", "seed_id": seed_id, "reason": param_err,
                "tool": VOID, "experiment": a.experiment or VOID, "params": VOID,
                "addresses_fill_condition": a.fill_condition or VOID,
                "method": SPEC_METHOD, "written_at": now_z()}
    else:
        spec = spec_row(a, seed_id, params)
    native_path = a.native or "native.jsonl"
    spec_path = a.specs or "specs.jsonl"
    if a.atomic:
        append_atomic([(native_path, row), (spec_path, spec)])
    else:
        append_jsonl(native_path, row)
        append_jsonl(spec_path, spec)   # R05: two writes; pass --atomic for tmp-staged appends
    print(json.dumps({"id": seed_id, "status": "SEEDED",
                      "row": native_path, "spec": spec["id"],
                      "spec_status": spec["status"]}))


def cmd_spec(a):
    specs = load_jsonl(a.specs or "specs.jsonl")
    rows = [s for s in specs if s.get("seed_id") == a.seed or s.get("id") == a.seed]
    emit(rows, a.fmt, lambda s: f'{s["id"]}  {s["status"]:<9} {s.get("experiment") or "-":<12} '
                                f'{(s.get("reason") or " ".join(s.get("command", [])))[:110]}')


def cmd_children(a):
    """The opens_next graph: inverse of reconstructs, read-time, DERIVED.
    Also follows native_fields.restart_from (R08: event-sourced seeds)."""
    rows = load_jsonl(a.register) + load_jsonl(a.native)
    kids = []
    for r in rows:
        prov = r.get("provenance") or {}
        rec = prov.get("reconstructs") or (r.get("native_fields") or {}).get("restart_from")
        if rec == a.id:
            kids.append({"id": r["id"], "status": "DERIVED", "method": EDGE_METHOD,
                         "parent": a.id, "statement": r["statement"][:140],
                         "state": r.get("native_state") or VOID,
                         "written_at": prov.get("written_at", VOID)})
    emit(kids, a.fmt, lambda k: f'{k["id"]}  {(k["state"] or "-"):<10} {k["statement"][:110]}')


# ---------------------------------------------------------------- selftest

def selftest():
    import tempfile, io, contextlib
    d = tempfile.mkdtemp()
    reg = os.path.join(d, "r.jsonl"); nat = os.path.join(d, "n.jsonl")
    specs = os.path.join(d, "s.jsonl"); ds = os.path.join(d, "ds"); os.makedirs(ds)
    parent = {"id": "G-parent", "repo": "R", "path": "p.md", "line": 1, "tier": "A",
              "source_format": "gap_id_block", "statement": "regex layer caps the failure rate",
              "native_state": "unowned", "native_kind": "boundary-artifact",
              "fill_condition": "a parser swap with zero C1 recurrence", "cluster": VOID,
              "provenance": {"provenance_mode": "RECONSTRUCTED"}}
    append_jsonl(reg, parent)
    # dataset: one record, two annotations, one divergence (opened)
    append_jsonl(os.path.join(ds, "records.jsonl"),
                 {"id": "run-1", "params": {"dimension": 8}, "outputs": [],
                  "human_interest": VOID, "ai_interest": VOID, "compressibility": VOID,
                  "divergence_note": VOID, "status": "OBSERVED"})
    append_jsonl(os.path.join(ds, "observers.jsonl"),
                 {"id": "ann-1", "entry_id": "run-1", "slot": "ai_interest", "value": True,
                  "observer": "agent session", "reason": "packing tail", "method": VOID,
                  "status": "OBSERVED", "timestamp": "2026-11-30T00:00:00Z"})
    append_jsonl(os.path.join(ds, "divergence.jsonl"),
                 {"id": "divergence-000000000001", "entry_id": "run-1", "status": "DERIVED",
                  "event": "opened", "values": {"human_interest": False, "ai_interest": True},
                  "previous_values": {"human_interest": False, "ai_interest": VOID},
                  "annotation_ids": {}, "cause_event": "explicit_annotation",
                  "cause_annotation_id": "ann-1",
                  "derivation_rule": "explicit_nonnull_boolean_disagreement:v1",
                  "timestamp": "2026-11-30T00:00:01Z"})
    p = build_parser()

    def run(argv):
        args = p.parse_args(argv)
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            {"scan": cmd_scan, "seed": cmd_seed, "spec": cmd_spec,
             "children": cmd_children}[args.cmd](args)
        return buf.getvalue()

    checks = []
    out = run(["scan", "--register", reg, "--dataset", ds, "--fmt", "jsonl"])
    kinds = [json.loads(l)["kind"] for l in out.splitlines()]
    checks.append(("scan sees fillable parent", "fillable_unsearched" in kinds))
    checks.append(("scan sees divergence", "divergence" in kinds))
    checks.append(("scan sees ai_interest", "ai_interest" in kinds))

    out = json.loads(run(["seed", "--parent", "G-parent", "--register", reg, "--native", nat,
                          "--specs", specs, "--statement", "does a parser swap close C1?",
                          "--fill-condition", "zero C1 on 1k sentences",
                          "--experiment", "geometry", "--params", '{"samples": 32}',
                          "--raised-by", "agent session", "--model", "Kimi K3"]))
    checks.append(("seed writes", out["status"] == "SEEDED"))
    sid = out["id"]
    checks.append(("spec proposed", out["spec_status"] == "PROPOSED"))
    out2 = json.loads(run(["seed", "--parent", "G-parent", "--register", reg, "--native", nat,
                           "--specs", specs, "--statement", "does a parser swap close C1?",
                           "--fill-condition", "zero C1 on 1k sentences",
                           "--experiment", "geometry", "--params", '{"samples": 32}']))
    checks.append(("idempotent", out2["status"] == "EXISTS" and out2["id"] == sid))
    out2b = json.loads(run(["seed", "--parent", "G-parent", "--register", reg, "--native", nat,
                            "--specs", specs, "--statement", "does a parser swap close C1?",
                            "--fill-condition", "zero C1 on 1k sentences",
                            "--experiment", "geometry", "--params", '{ "samples": 32 }']))
    checks.append(("json-order-blind idempotent", out2b["status"] == "EXISTS"))
    rows = load_jsonl(nat)
    checks.append(("one native row", len(rows) == 1))
    checks.append(("reconstructs parent", rows[0]["provenance"]["reconstructs"] == "G-parent"))
    checks.append(("native mode", rows[0]["provenance"]["provenance_mode"] == "NATIVE"))
    checks.append(("blocked_by set", rows[0]["blocked_by"] == ["G-parent"]))
    sp = load_jsonl(specs)[0]
    checks.append(("spec method named", sp["method"] == SPEC_METHOD))
    checks.append(("spec params verbatim", sp["params"] == {"samples": 32}))
    out3 = json.loads(run(["seed", "--parent", "G-parent", "--register", reg, "--native", nat,
                           "--specs", specs, "--statement", "a specless seed"]))
    sp2 = load_jsonl(specs)[1]
    checks.append(("refusal is data", out3["spec_status"] == "REFUSED"
                   and sp2["status"] == "REFUSED" and sp2["reason"]))
    out4 = run(["children", "--id", "G-parent", "--register", reg, "--native", nat, "--fmt", "jsonl"])
    checks.append(("children derived", len(out4.splitlines()) == 2))
    out5 = run(["spec", "--seed", sid, "--specs", specs, "--fmt", "jsonl"])
    checks.append(("spec re-emitted", len(out5.splitlines()) == 1))
    try:
        run(["seed", "--parent", "G-nope", "--register", reg, "--native", nat,
             "--specs", specs, "--statement", "orphan"])
        checks.append(("unknown parent refused", False))
    except SystemExit:
        checks.append(("unknown parent refused", True))
    bad = [name for name, ok in checks if not ok]
    print(f"selftest: {len(checks)} checks, {len(bad)} failed" + (f" {bad}" if bad else ""))
    return 1 if bad else 0


# ---------------------------------------------------------------- fixtures R01-R10
# One known-answer fixture per observed behavior in the external review
# (GPT experimental-continuation table, 2026-11-30). Each fixture mutates a
# copy of the base environment; originals stay intact.

def fixtures():
    """Run R01-R10 against a fresh temp environment; print observed behavior."""
    import tempfile, io, contextlib
    results = []
    p = build_parser()

    def fresh_env():
        d = tempfile.mkdtemp()
        reg = os.path.join(d, "r.jsonl"); nat = os.path.join(d, "n.jsonl")
        sp = os.path.join(d, "s.jsonl"); ds = os.path.join(d, "ds"); os.makedirs(ds)
        append_jsonl(reg, {"id": "G-parent", "repo": "R", "path": "p.md", "line": 1,
                           "tier": "A", "source_format": "gap_id_block",
                           "statement": "base gap", "native_state": "unowned",
                           "fill_condition": "base condition", "cluster": VOID,
                           "search_state": VOID, "last_searched": VOID,
                           "provenance": {"provenance_mode": "RECONSTRUCTED"}})
        return d, reg, nat, sp, ds

    def run(argv):
        args = p.parse_args(argv)
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            {"scan": cmd_scan, "seed": cmd_seed, "spec": cmd_spec,
             "children": cmd_children}[args.cmd](args)
        return buf.getvalue()

    # R01 seed identity includes the fill condition
    d, reg, nat, sp, _ = fresh_env()
    run(["seed", "--parent", "G-parent", "--register", reg, "--native", nat, "--specs", sp,
         "--statement", "q", "--experiment", "geometry", "--fill-condition", "A"])
    o = json.loads(run(["seed", "--parent", "G-parent", "--register", reg, "--native", nat,
                        "--specs", sp, "--statement", "q", "--experiment", "geometry",
                        "--fill-condition", "B"]))
    results.append(("R01", "fill condition in seed key",
                    "distinct seed survives" if o["status"] == "SEEDED" else f"FAIL: {o['status']}",
                    o["status"] == "SEEDED"))

    # R02 canonical JSON identity
    d, reg, nat, sp, _ = fresh_env()
    run(["seed", "--parent", "G-parent", "--register", reg, "--native", nat, "--specs", sp,
         "--statement", "q", "--experiment", "geometry", "--params", '{"a":1,"b":2}'])
    o = json.loads(run(["seed", "--parent", "G-parent", "--register", reg, "--native", nat,
                        "--specs", sp, "--statement", "q", "--experiment", "geometry",
                        "--params", '{ "b": 2, "a": 1 }']))
    results.append(("R02", "canonical params in seed key",
                    "no duplicate" if o["status"] == "EXISTS" else f"FAIL: {o['status']}",
                    o["status"] == "EXISTS"))

    # R03 non-object JSON params refuse
    d, reg, nat, sp, _ = fresh_env()
    statuses = []
    for bad_params in ('[1,2]', '"text"', '42'):
        o = json.loads(run(["seed", "--parent", "G-parent", "--register", reg, "--native", nat,
                            "--specs", sp, "--statement", f"q {bad_params}",
                            "--experiment", "geometry", "--params", bad_params]))
        statuses.append(o["spec_status"])
    ok = all(s == "REFUSED" for s in statuses)
    results.append(("R03", "params must be a JSON object",
                    f"array/string/number all REFUSED ({statuses})" if ok else f"FAIL: {statuses}", ok))

    # R04 unknown family refuses when --families supplied
    d, reg, nat, sp, _ = fresh_env()
    o = json.loads(run(["seed", "--parent", "G-parent", "--register", reg, "--native", nat,
                        "--specs", sp, "--statement", "q", "--experiment", "nonsense",
                        "--families", "geometry,project,enumerate"]))
    o2 = json.loads(run(["seed", "--parent", "G-parent", "--register", reg, "--native", nat,
                         "--specs", sp, "--statement", "q2", "--experiment", "nonsense"]))
    ok = o["spec_status"] == "REFUSED" and o2["spec_status"] == "PROPOSED"
    results.append(("R04", "family validation opt-in; unvalidated marked",
                    f"REFUSED with list, PROPOSED+family_validated=false without" if ok
                    else f"FAIL: {o['spec_status']},{o2['spec_status']}", ok))

    # R05 interrupted write recovery: kill between the two appends with --atomic
    d, reg, nat, sp, _ = fresh_env()
    args = p.parse_args(["seed", "--parent", "G-parent", "--register", reg, "--native", nat,
                         "--specs", sp, "--statement", "atomic seed", "--experiment", "geometry",
                         "--atomic"])
    row = native_row(args, "G-atomic", None)
    spec = spec_row(args, "G-atomic", VOID)
    g = globals()
    orig_append = g["append_jsonl"]
    def kill_second(path, r):
        orig_append(path, r)
        if path == nat:
            raise OSError("simulated kill between writes")
    g["append_jsonl"] = kill_second
    try:
        append_atomic([(nat, row), (sp, spec)])
        ok = False; obs = "no exception"
    except RuntimeError as e:
        spec_rows = load_jsonl(sp)
        ok = spec_rows == [] and ".pending" in str(e)
        obs = f"spec file untouched ({len(spec_rows)} rows), recovery record named in error"
    finally:
        g["append_jsonl"] = orig_append
    results.append(("R05", "interrupted writes leave a recovery record",
                    obs if ok else "FAIL: partial spec written or no recovery record", ok))

    # R06 searched rows are not unsearched
    d, reg, nat, sp, _ = fresh_env()
    append_jsonl(reg, {"id": "G-searched", "repo": "R", "path": "q.md", "line": 2,
                       "tier": "A", "source_format": "gap_id_block", "statement": "already searched",
                       "native_state": "unowned", "fill_condition": "x", "cluster": VOID,
                       "search_state": "searched", "last_searched": "2026-11-29",
                       "provenance": {"provenance_mode": "RECONSTRUCTED"}})
    out = run(["scan", "--register", reg, "--fmt", "jsonl"])
    kinds = {json.loads(l)["gap_id"]: json.loads(l)["kind"] for l in out.splitlines()}
    ok = "G-searched" not in kinds and kinds.get("G-parent") == "fillable_unsearched"
    results.append(("R06", "search-state semantics",
                    "searched row excluded, untouched row kept" if ok else f"FAIL: {kinds}", ok))

    # R07 latest annotation wins
    d, reg, nat, sp, ds = fresh_env()
    append_jsonl(os.path.join(ds, "records.jsonl"),
                 {"id": "run-1", "params": {}, "outputs": [], "status": "OBSERVED"})
    append_jsonl(os.path.join(ds, "observers.jsonl"),
                 {"id": "ann-1", "entry_id": "run-1", "slot": "ai_interest", "value": True,
                  "observer": "agent", "reason": "r", "status": "OBSERVED",
                  "timestamp": "2026-11-30T00:00:00Z"})
    append_jsonl(os.path.join(ds, "observers.jsonl"),
                 {"id": "ann-2", "entry_id": "run-1", "slot": "ai_interest", "value": False,
                  "observer": "agent", "reason": "revised", "status": "OBSERVED",
                  "timestamp": "2026-11-30T01:00:00Z"})
    out = run(["scan", "--dataset", ds, "--fmt", "jsonl"])
    ok = "ai_interest" not in [json.loads(l)["kind"] for l in out.splitlines()]
    results.append(("R07", "observer revision replay",
                    "later negative annotation suppresses the positive" if ok else "FAIL: stale event", ok))

    # R08 divergence parent produces a traceable seed (event id, not a register row)
    d, reg, nat, sp, _ = fresh_env()
    o = json.loads(run(["seed", "--parent", "divergence-000000000001",
                        "--native", nat, "--specs", sp,
                        "--statement", "trace the divergence", "--experiment", "geometry"]))
    row = load_jsonl(nat)[0]
    link = (row.get("native_fields") or {}).get("restart_from")
    ok = o["status"] == "SEEDED" and link == "divergence-000000000001" \
         and row["provenance"]["reconstructs"] is VOID
    results.append(("R08", "event-to-seed identifier",
                    f"native_fields.restart_from={link}" if ok else f"FAIL: {link}", ok))

    # R09 missing inputs refuse, never guess
    d, reg, nat, sp, _ = fresh_env()
    try:
        run(["seed", "--parent", "G-ghost", "--register", reg, "--native", nat,
             "--specs", sp, "--statement", "orphan"])
        ok = False
    except SystemExit:
        ok = not os.path.exists(nat) or len(load_jsonl(nat)) == 0
    results.append(("R09", "missing-input detection",
                    "unknown parent exits, nothing written" if ok else "FAIL: orphan seeded", ok))

    # R10 refused params keep their own identity (added 2026-11-30 by Perplexity)
    d, reg, nat, sp, _ = fresh_env()
    def seed10(extra):
        return json.loads(run(["seed", "--parent", "G-parent", "--register", reg, "--native", nat,
                               "--specs", sp, "--statement", "q", "--experiment", "geometry"] + extra))
    o = [seed10(["--params", "[]"]), seed10([]), seed10(["--params", "42"]),
         seed10(["--params", " 42 "])]
    got = [(x["status"], x.get("spec_status")) for x in o]
    want = [("SEEDED", "REFUSED"), ("SEEDED", "PROPOSED"), ("SEEDED", "REFUSED"), ("EXISTS", None)]
    ok = got == want and len({x["id"] for x in o[:3]}) == 3
    results.append(("R10", "refused params in seed key",
                    "[] / none / 42 get 3 ids; ' 42 ' repeats 42" if ok else f"FAIL: {got}", ok))

    bad = [r for r in results if not r[3]]
    for fid, name, observed, ok in results:
        print(f"  {fid}  {'PASS' if ok else 'FAIL':<4}  {name}: {observed}")
    print(f"fixtures: {len(results)} checks, {len(bad)} failed")
    return 1 if bad else 0


def build_parser():
    p = argparse.ArgumentParser(prog="restart.py", description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    s = p.add_subparsers(dest="cmd", required=True)
    sc = s.add_parser("scan", help="candidate restart events from register and/or dataset")
    sc.add_argument("--register"); sc.add_argument("--native"); sc.add_argument("--dataset")
    sc.add_argument("--fmt", choices=["table", "jsonl", "ids"], default="table")
    se = s.add_parser("seed", help="write a NATIVE gap row + PROPOSED spec (idempotent)")
    se.add_argument("--register"); se.add_argument("--native"); se.add_argument("--specs")
    se.add_argument("--parent", help="gap id this seed restarts from (reconstructs)")
    se.add_argument("--statement", required=True)
    for x in ("repo", "path", "heading", "native-id", "state", "kind", "fill-condition",
              "raised-by", "model", "session", "source-context", "experiment", "params"):
        se.add_argument("--" + x)
    se.add_argument("--line", type=int)
    se.add_argument("--families", help="comma-separated known experiment families; "
                                       "an unknown --experiment then REFUSES (R04)")
    se.add_argument("--atomic", action="store_true",
                    help="stage both rows in one tmp file before appending (R05)")
    sp = s.add_parser("spec", help="re-emit the spec for a seed")
    sp.add_argument("--seed", required=True); sp.add_argument("--specs")
    sp.add_argument("--fmt", choices=["table", "jsonl", "ids"], default="table")
    ch = s.add_parser("children", help="opens_next graph: children of a gap (DERIVED)")
    ch.add_argument("--id", required=True); ch.add_argument("--register"); ch.add_argument("--native")
    ch.add_argument("--fmt", choices=["table", "jsonl", "ids"], default="table")
    s.add_parser("selftest")
    s.add_parser("fixtures", help="run the R01-R10 known-answer fixtures")
    return p


if __name__ == "__main__":
    a = build_parser().parse_args()
    if a.cmd == "selftest":
        sys.exit(selftest())
    if a.cmd == "fixtures":
        sys.exit(fixtures())
    {"scan": cmd_scan, "seed": cmd_seed, "spec": cmd_spec, "children": cmd_children}[a.cmd](a)

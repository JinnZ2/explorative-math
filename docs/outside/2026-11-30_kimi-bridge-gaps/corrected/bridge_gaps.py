#!/usr/bin/env python3
"""
bridge_gaps.py -- make a repo's gaps assessable and actionable for an AI.

    python bridge_gaps.py scan  --bridge-root PATH [--em-root PATH]
    python bridge_gaps.py emit  --bridge-root PATH [--em-root PATH] --out DIR
    python bridge_gaps.py cross --bridge-root PATH --em-root PATH
    python bridge_gaps.py selftest

Stdlib only. Co-authored, CC0.

WHAT THIS IS
============
Two repositories already keep their gaps honestly, in two different dialects:

  Geometric-to-Binary-Computational-Bridge ("bridge")
    CLAIM_TABLE.md            EBR rows with statuses and refuters
    RESEARCH_GAPS.md          gaps with knowledge states, falsifiers, opens-next
    CLAIMS_REGISTER.json      root register: live/dead/open/superseded + salvage
    claims_index.py           classifies every claim by what can make it FAIL

  explorative-math ("em")
    open_questions.md         Q-blocks with "Resolved when:" probes and tool lists
    runs/*.json[.gz]          logged run archives, one per seeded experiment
    (gap register v1)         harvested rows, tier A/B/C/N

This tool reads those surfaces -- it does not edit the repos -- and emits:

  bridge_gaps.jsonl   one register-native row per gap (gaps.py NATIVE schema)
  experiments.jsonl   one restart.py-shaped spec per gap runnable now
  cross_map.json      where each repo augments the other, with the check that
                      would prove each link

RULES (inherited from both repos)
=================================
- Derived by scanning. No hand-maintained gap list lives here to drift.
- VOID is None. A missing falsifier is recorded as absent, never invented.
- Nothing is promoted. A row records a marked gap, not a finding; a spec is
  PROPOSED until a run archive exists and an audit accepts it.
- Writes go only to --out, which must be new or empty.
"""

import argparse
import gzip
import hashlib
import importlib.util
import json
import os
import re
import shutil
import sys

VOID = None
SCHEMA = "bridge_gaps:v0.1"
ROW_FIELDS = [  # gaps.py NATIVE row shape, in order
    "id", "repo", "path", "line", "commit", "tier", "source_format", "heading",
    "statement", "native_id", "native_state", "native_kind", "native_fields",
    "fill_condition", "fill_condition_source", "dedupe_key", "cluster",
    "queries", "watch", "search_state", "last_searched", "hits",
    "opens_next", "blocks", "blocked_by", "provenance",
]

# ---------------------------------------------------------------------------
# parsing: bridge surfaces
# ---------------------------------------------------------------------------

EBR_HEAD = re.compile(r"^## (EBR_\d+)\s+—\s+(.+?)\s+—\s+([A-Z_]+)\s*$", re.M)
GAP_HEAD = re.compile(r"^## (.+?)\s+—\s+([A-Z_]+)\s*$", re.M)
FIELD_RX = re.compile(r"\*\*([^*]+?):\*\*\s*")


def _sections(text, head_rx):
    """Yield (head_match, body) for each heading, body = text to next heading."""
    heads = list(head_rx.finditer(text))
    for i, m in enumerate(heads):
        end = heads[i + 1].start() if i + 1 < len(heads) else len(text)
        yield m, text[m.end():end]


def _field(body, name):
    m = re.search(r"\*\*" + re.escape(name) + r":\*\*\s*(.+?)(?=\n\s*\n|\n\*\*[^*]+?:\*\*|\Z)",
                  body, re.S)
    return " ".join(m.group(1).split()) if m else VOID


def parse_ebr_table(path):
    """EBR rows: id, title, status, refuter/what-changes text, evidence links."""
    rows = []
    if not os.path.exists(path):
        return rows
    text = open(path, encoding="utf-8").read()
    for m, body in _sections(text, EBR_HEAD):
        refuter = VOID
        for marker in ("Refuter:", "What changes the state:"):
            i = body.find(marker)
            if i >= 0:
                refuter = " ".join(body[i + len(marker):].strip().split())
                refuter = refuter.split("\n\n")[0]
                break
        links = re.findall(r"\[[^\]]*\]\(([^)]+)\)", body)
        rows.append({
            "native_id": m.group(1), "title": m.group(2), "status": m.group(3),
            "statement": m.group(2), "falsifier": refuter, "evidence": links,
            "source_path": os.path.basename(path), "kind": "ebr_claim",
        })
    return rows


def parse_research_gaps(path):
    """RESEARCH_GAPS.md sections with their declared fields."""
    rows = []
    if not os.path.exists(path):
        return rows
    text = open(path, encoding="utf-8").read()
    for m, body in _sections(text, GAP_HEAD):
        name, kind = m.group(1), m.group(2)
        if name.lower().startswith("subsequent"):
            continue
        state = _field(body, "Gap / knowledge state")
        rows.append({
            "native_id": "RG-" + re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-"),
            "title": name, "kind_of_gap": kind, "knowledge_state": state,
            "statement": _field(body, "Research question") or name,
            "falsifier": _field(body, "Falsifier"),
            "opens_next": _field(body, "What it opens"),
            "deliverable": _field(body, "Expected deliverable"),
            "data_sources": _field(body, "Data sources"),
            "method": _field(body, "Method"),
            "source_path": os.path.basename(path), "kind": "research_gap",
        })
    return rows


def parse_claims_register(path):
    """Root register rows; only non-dead ones are gap candidates."""
    rows = []
    if not os.path.exists(path):
        return rows
    data = json.load(open(path, encoding="utf-8"))
    for c in data.get("claims", []):
        if c.get("status") not in ("open", "live"):
            continue
        rows.append({
            "native_id": c.get("id"), "title": c.get("statement", "")[:100],
            "status": c.get("status"), "statement": c.get("statement", ""),
            "falsifier": VOID, "family": c.get("family", VOID),
            "source_path": os.path.basename(path), "kind": "register_claim",
        })
    return rows


def claims_index_classes(bridge_root):
    """Import the repo's own claims_index.py and classify every claim id.

    Returns {claim_id: strongest_class}. The repo's scanner is the authority;
    this tool reuses it rather than re-implementing its FAIL-class logic.
    """
    ci = os.path.join(bridge_root, "claims_index.py")
    if not os.path.exists(ci):
        return {}, "claims_index.py not found"
    spec = importlib.util.spec_from_file_location("bridge_claims_index", ci)
    mod = importlib.util.module_from_spec(spec)
    try:
        spec.loader.exec_module(mod)
        scanned = mod.scan(root=bridge_root)
    except Exception as e:  # scanner failure is reported, never hidden
        return {}, f"claims_index scan failed: {e}"
    strength = {c: i for i, c in enumerate(mod.CLASSES)}
    out = {}
    for cid, by_class in scanned.items():
        best = min(by_class, key=lambda c: strength.get(c, 99))
        out[cid] = best
    return out, VOID

# ---------------------------------------------------------------------------
# parsing: explorative-math surfaces
# ---------------------------------------------------------------------------

# Corrected 2026-11-30 by Perplexity: the title may run over more than one
# line (em Q12 does); the original pattern matched one line and dropped it
# silently. Q_LINE counts headings so a miss now fails loudly.
Q_HEAD = re.compile(r"^\*\*(Q\d+)\.\s*(.+?)\*\*[ \t]*([^\n]*)", re.M | re.S)
Q_LINE = re.compile(r"^\*\*Q\d+\.", re.M)


def parse_open_questions(path):
    rows = []
    if not os.path.exists(path):
        return rows
    text = open(path, encoding="utf-8").read()
    found = len(Q_HEAD.findall(text))
    if found != len(Q_LINE.findall(text)):
        raise ValueError(f"{path}: {len(Q_LINE.findall(text))} Q headings, {found} parsed")
    for m, body in _sections(text, Q_HEAD):
        def bullet(label):
            b = re.search(r"^-\s*" + label + r":?\s*(.+?)(?=^-\s|\Z)", body, re.S | re.M)
            return " ".join(b.group(1).split()) if b else VOID
        rows.append({
            "native_id": m.group(1), "title": " ".join(m.group(2).split()),
            "statement": (" ".join(m.group(2).split()) + ". " + m.group(3)).strip(),
            "falsifier": bullet("Resolved when"),
            "tools": bullet("Tools"),
            "recorded": bullet("Recorded beside it"),
            "source_path": os.path.basename(path), "kind": "open_question",
        })
    return rows


RUN_RX = re.compile(r"^(.+?)_seed\d+\.json(\.gz)?$")


def em_runs_inventory(em_root):
    """runs/ archives by family, plus whether archives carry volatile fields."""
    rdir = os.path.join(em_root, "runs")
    fams = {}
    if not os.path.isdir(rdir):
        return fams
    for n in sorted(os.listdir(rdir)):
        m = RUN_RX.match(n)
        if not m:
            continue
        fams.setdefault(m.group(1), {"archives": 0, "volatile_keys": VOID})
        fams[m.group(1)]["archives"] += 1
    for fam, rec in fams.items():  # read one archive per family for volatility
        for n in sorted(os.listdir(rdir)):
            if n.startswith(fam + "_seed"):
                p = os.path.join(rdir, n)
                try:
                    fh = gzip.open(p, "rt") if n.endswith(".gz") else open(p)
                    with fh:
                        data = json.load(fh)
                    keys = set()
                    def walk(o):
                        if isinstance(o, dict):
                            for k, v in o.items():
                                keys.add(k)
                                walk(v)
                        elif isinstance(o, list):
                            for v in o[:3]:
                                walk(v)
                    walk(data)
                    vol = sorted(k for k in keys if re.search(
                        r"time|runtime|duration|elapsed|timestamp|^ts$", k, re.I))
                    rec["volatile_keys"] = vol
                except Exception as e:
                    rec["volatile_keys"] = VOID
                    rec["read_error"] = str(e)
                break
    return fams

# ---------------------------------------------------------------------------
# assessment axes
# ---------------------------------------------------------------------------

COST_SIGNALS = [  # (class, patterns); highest cost wins
    ("JUDGMENT", [r"independently judged", r"annotat", r"human", r"editorial"]),
    ("ARTIFACT", [r"checkpoint", r"\bNCM\b", r"real model", r"dataset",
                  r"transducer", r"measurement protocol", r"sensor"]),
    ("TOOLCHAIN", [r"\bcobc\b", r"GnuCOBOL", r"compiler"]),
]


def cost_class(text):
    t = (text or "").lower()
    for cls, pats in COST_SIGNALS:
        if any(re.search(p, t, re.I) for p in pats):
            return cls
    return "FREE"


def assess(gap, ci_classes):
    """The axes an AI consumer needs before spending compute on a gap."""
    fid = gap.get("native_id") or ""
    ci = ci_classes.get(fid)
    if ci == "FALSIFIER":
        fstate = "RUNNABLE"
    elif gap.get("falsifier"):
        fstate = "DECLARED"
    else:
        fstate = "ABSENT"
    evidence = gap.get("evidence") or []
    ev_state = ("HARNESS" if any("reproduce" in e or "probe" in e for e in evidence)
                else "SNAPSHOT" if evidence else "NONE")
    blob = " ".join(str(gap.get(k) or "") for k in
                    ("statement", "falsifier", "method", "deliverable", "data_sources"))
    cc = cost_class(blob)
    toolchain_ok = bool(shutil.which("cobc"))
    runnable = (fstate in ("RUNNABLE", "DECLARED")
                and (cc == "FREE" or (cc == "TOOLCHAIN" and toolchain_ok)))
    return {
        "falsifier_state": fstate,
        "claims_index_class": ci or VOID,
        "evidence_state": ev_state,
        "cost_class": cc,
        "runnable_now": runnable,
        "blocked_by": (VOID if runnable else
                       "no falsifier declared" if fstate == "ABSENT"
                       else f"needs {cc.lower()} input"),
    }


def gap_id(repo, path, statement):
    return "G-" + hashlib.sha256(f"{repo}|{path}|{statement[:200]}".encode()).hexdigest()[:12]


def to_register_row(gap, repo, axes, tool_note):
    st = gap["statement"]
    row = {k: VOID for k in ROW_FIELDS}
    row.update({
        "id": gap_id(repo, gap["source_path"], st),
        "repo": repo, "path": gap["source_path"], "tier": "N",
        "source_format": "bridge_gaps_scan",
        "heading": gap.get("title") or VOID,
        "statement": st,
        "native_id": gap.get("native_id") or VOID,
        "native_state": (gap.get("status") or gap.get("knowledge_state") or "OPEN"),
        "native_kind": gap.get("kind_of_gap") or gap.get("kind") or VOID,
        "native_fields": {"assessment": axes},
        "fill_condition": gap.get("falsifier") or VOID,
        "fill_condition_source": ("repo_declared" if gap.get("falsifier") else VOID),
        "dedupe_key": " ".join(st.lower().split()[:12]),
        "opens_next": gap.get("opens_next") or VOID,
        "blocked_by": axes["blocked_by"],
        "provenance": {
            "provenance_mode": "NATIVE",
            "raised_by": tool_note,
            "model": "bridge_gaps.py " + SCHEMA,
            "source_context": f"scan of {gap['source_path']}",
            "reconstructs": VOID,
        },
    })
    return row


def to_spec(row, gap):
    """restart.py-shaped experiment spec; only for gaps runnable now."""
    axes = row["native_fields"]["assessment"]
    base = {"id": row["id"].replace("G-", "S-"), "schema": SCHEMA,
            "seed_id": row["id"],
            "addresses_fill_condition": row["fill_condition"],
            "method": "bridge_gaps.emit", "status": "PROPOSED",
            "note": "PROPOSED until a run archive exists and audit accepts it; "
                    "a run never sets the parent gap FILLED by itself"}
    base["experiment"] = gap.get("title") or row["heading"]
    base["cost_class"] = axes["cost_class"]
    base["command"] = gap.get("command") or VOID
    base["deliverable"] = gap.get("deliverable") or VOID
    return base

# ---------------------------------------------------------------------------
# cross-repo map
# ---------------------------------------------------------------------------

def cross_map(bridge_root, em_root, ci_classes, em_fams):
    """Where each repo augments the other. Each link carries its proof check."""
    em_qs = parse_open_questions(os.path.join(em_root, "open_questions.md"))
    n_seeded = sum(1 for f in em_fams.values() if f["archives"])
    n_volatile = sum(1 for f in em_fams.values() if f["volatile_keys"])
    links = [
        {"id": "X1", "direction": "bridge -> em",
         "name": "claims_index scanner on explorative-math",
         "what": "Run the bridge's FAIL-class scanner over em. em has probes and "
                 "check() calls but no claim register; this says which em claims "
                 "are executable and which are prose.",
         "proof": "python claims_index.py with ROOT pointed at em; classes emitted",
         "runnable_now": True},
        {"id": "X2", "direction": "bridge -> em",
         "name": "printed-vs-executed replay harness for em runs",
         "what": f"em keeps {n_seeded} seeded run families; {n_volatile} carry volatile "
                 "timing keys. The bridge's replay pattern (re-execute, diff excluding "
                 "declared volatile fields) gives every em run archive a verification "
                 "harness it currently lacks.",
         "proof": "re-run one family (e.g. coxeter_plane --seed 0) to a tmp dir; "
                  "diff against runs/coxeter_plane_seed0.json minus volatile keys",
         "runnable_now": True},
        {"id": "X3", "direction": "bridge -> register",
         "name": "EBR refuters as register fill conditions",
         "what": "Every EBR row carries a Refuter. Register rows harvested from the "
                 "bridge get fill_condition for free; UNVERIFIED rows (e.g. EBR_006) "
                 "become seeded gaps restart.py can propose experiments against.",
         "proof": "emit row count = EBR count; each row's fill_condition non-VOID",
         "runnable_now": True},
        {"id": "X4", "direction": "bridge -> em",
         "name": "snapshot classes (T4) as resume rules for em experiments",
         "what": "The bridge's four-class snapshot taxonomy classifies which em run "
                 "archives are resumable (CONTEXT_FREE_EXACT) and which need refresh "
                 "bounds (CHAOTIC_REFRESH).",
         "proof": "classify each family by volatile_keys + growth; one rule per class",
         "runnable_now": True},
        {"id": "X5", "direction": "em -> register",
         "name": "em 'Resolved when' probes are fill conditions already",
         "what": f"{len(em_qs)} open questions carry explicit resolution probes -- the "
                 "rarest shape in the v1 register (44 of 5,206 rows). Harvesting them "
                 "raises the register's fill-condition coverage with zero new writing.",
         "proof": "every Q-row emitted with fill_condition_source=repo_declared",
         "runnable_now": True},
        {"id": "X6", "direction": "em -> bridge",
         "name": "emlib probes as instruments for the bridge semantic-assignment gap",
         "what": "RESEARCH_GAPS 'Semantic assignment' (NOT_STUDIED) needs a checkpoint-"
                 "bound code-to-predicate mapping. em's probes (rotational_symmetry, "
                 "mirror_residual) are measurement instruments that could score "
                 "geometric codes once a checkpoint exists.",
         "proof": "VOID until an identified NCM checkpoint is supplied",
         "runnable_now": False},
        {"id": "X7", "direction": "restart.py -> both",
         "name": "one scanner over both repos' disagreement logs",
         "what": "em has divergence.jsonl semantics (latest-annotation-wins); the "
                 "bridge has EBR status transitions. restart.py scan treats both as "
                 "event sources and seeds the next experiment per gap.",
         "proof": "restart.py scan over emitted bridge_gaps.jsonl finds "
                  "fillable_unsearched rows",
         "runnable_now": True},
    ]
    for l in links:
        l["observed_support"] = {
            "em_open_questions": len(em_qs),
            "em_seeded_families": n_seeded,
            "em_volatile_families": n_volatile,
            "bridge_claim_ids": len(ci_classes),
            "bridge_prose_claims": sum(1 for c in ci_classes.values() if c == "PROSE"),
        }
    return links

# ---------------------------------------------------------------------------
# commands
# ---------------------------------------------------------------------------

def gather_gaps(bridge_root, em_root):
    eb = os.path.join(bridge_root, "experiments", "experiment_bridge")
    gaps = []
    gaps += [("bridge", g) for g in parse_ebr_table(os.path.join(eb, "CLAIM_TABLE.md"))]
    gaps += [("bridge", g) for g in parse_research_gaps(os.path.join(eb, "RESEARCH_GAPS.md"))]
    gaps += [("bridge", g) for g in parse_claims_register(os.path.join(bridge_root, "CLAIMS_REGISTER.json"))]
    if em_root:
        gaps += [("em", g) for g in parse_open_questions(os.path.join(em_root, "open_questions.md"))]
    return gaps


def cmd_scan(a):
    gaps = gather_gaps(a.bridge_root, a.em_root)
    ci, err = claims_index_classes(a.bridge_root)
    rows = []
    for repo, g in gaps:
        axes = assess(g, ci)
        rows.append({"repo": repo, "native_id": g.get("native_id"),
                     "title": (g.get("title") or "")[:80], **axes})
    out = {"schema": SCHEMA, "gaps": len(rows),
           "runnable_now": sum(1 for r in rows if r["runnable_now"]),
           "falsifier_absent": sum(1 for r in rows if r["falsifier_state"] == "ABSENT"),
           "claims_index_note": err or f"{len(ci)} claim ids classified",
           "rows": rows}
    json.dump(out, sys.stdout, indent=1, ensure_ascii=False)
    sys.stdout.write("\n")


def cmd_emit(a):
    out = os.path.abspath(a.out)
    if os.path.exists(out) and os.listdir(out):
        sys.exit(f"REFUSED: {out} exists and is not empty (no overwriting evidence)")
    os.makedirs(out, exist_ok=True)
    gaps = gather_gaps(a.bridge_root, a.em_root)
    ci, err = claims_index_classes(a.bridge_root)
    if err:
        print(f"note: {err}", file=sys.stderr)
    rows, specs = [], []
    for repo, g in gaps:
        axes = assess(g, ci)
        row = to_register_row(g, repo, axes, "bridge_gaps.py emit")
        rows.append(row)
        if axes["runnable_now"] and row["fill_condition"]:
            specs.append(to_spec(row, g))
    em_fams = em_runs_inventory(a.em_root) if a.em_root else {}
    cross = cross_map(a.bridge_root, a.em_root or "", ci, em_fams) if a.em_root else []
    def dump(name, obj):
        with open(os.path.join(out, name), "w", encoding="utf-8") as f:
            if isinstance(obj, list) and name.endswith(".jsonl"):
                for r in obj:
                    f.write(json.dumps(r, ensure_ascii=False) + "\n")
            else:
                json.dump(obj, f, indent=1, ensure_ascii=False)
    dump("bridge_gaps.jsonl", rows)
    dump("experiments.jsonl", specs)
    dump("cross_map.json", {"schema": SCHEMA, "links": cross})
    print(json.dumps({"out": out, "gap_rows": len(rows), "specs": len(specs),
                      "cross_links": len(cross)}, indent=1))


def cmd_cross(a):
    ci, _ = claims_index_classes(a.bridge_root)
    fams = em_runs_inventory(a.em_root)
    links = cross_map(a.bridge_root, a.em_root, ci, fams)
    json.dump({"schema": SCHEMA, "links": links}, sys.stdout, indent=1, ensure_ascii=False)
    sys.stdout.write("\n")

# ---------------------------------------------------------------------------
# selftest
# ---------------------------------------------------------------------------

def selftest():
    import tempfile
    checks = []
    def ck(name, ok):
        checks.append((name, bool(ok)))
        if not ok:
            print(f"FAIL {name}")

    d = tempfile.mkdtemp()
    eb = os.path.join(d, "experiments", "experiment_bridge")
    os.makedirs(eb)
    open(os.path.join(eb, "CLAIM_TABLE.md"), "w").write(
        "## EBR_001 — A fails — SUPPORTED\n\nBody. Refuter: run it again.\n\n"
        "## EBR_006 — B unverified — UNVERIFIED\n\nBody. What changes the state: a tested integration.\n")
    open(os.path.join(eb, "RESEARCH_GAPS.md"), "w").write(
        "## Rejection calibration — METHODOLOGICAL\n\n"
        "**Gap / knowledge state:** UNDER_STUDY. x\n\n"
        "**Research question:** How do rejections change?\n\n"
        "**Falsifier:** the broken rejector passes\n\n"
        "**What it opens:** a measured abstention policy\n\n"
        "## Subsequent progress — 2026-11-17\n\nignore me\n")
    open(os.path.join(d, "CLAIMS_REGISTER.json"), "w").write(json.dumps({"claims": [
        {"id": "XX-1", "statement": "live claim", "status": "live", "family": "XX"},
        {"id": "XX-2", "statement": "dead claim", "status": "dead", "family": "XX"}]}))

    ebr = parse_ebr_table(os.path.join(eb, "CLAIM_TABLE.md"))
    ck("ebr parsed", len(ebr) == 2)
    ck("ebr refuter", ebr[0]["falsifier"] and "run it again" in ebr[0]["falsifier"])
    ck("ebr what-changes", ebr[1]["falsifier"] and "tested integration" in ebr[1]["falsifier"])
    rg = parse_research_gaps(os.path.join(eb, "RESEARCH_GAPS.md"))
    ck("research gaps parsed, subsequent skipped", len(rg) == 1)
    ck("rg fields", rg[0]["knowledge_state"].startswith("UNDER_STUDY")
       and rg[0]["opens_next"].startswith("a measured"))
    reg = parse_claims_register(os.path.join(d, "CLAIMS_REGISTER.json"))
    ck("register: only live/open", len(reg) == 1 and reg[0]["native_id"] == "XX-1")

    qf = os.path.join(d, "open_questions.md")
    open(qf, "w").write(
        "**Q1. Tesseract.** Find the angle.\n- Resolved when: a logged run gives k.\n"
        "- Tools: `primitives.hypercube`.\n\n**Q2. 24-cell.** Same.\n- Resolved when: as Q1.\n")
    qs = parse_open_questions(qf)
    ck("open questions parsed", len(qs) == 2 and qs[0]["falsifier"].startswith("a logged run"))
    open(qf, "w").write(
        "**Q1. One line.** A.\n- Resolved when: r1.\n\n"
        "**Q2. A title that runs over\ntwo lines?** Status: x.\n- Resolved when: r2.\n")
    qs = parse_open_questions(qf)
    ck("multi-line Q title parsed (corrected 2026-11-30)",
       [q["native_id"] for q in qs] == ["Q1", "Q2"]
       and qs[1]["title"] == "A title that runs over two lines?" and qs[1]["falsifier"] == "r2.")

    ax = assess({"native_id": "Z-1", "falsifier": "x fails", "statement": "s"}, {})
    ck("free runnable", ax["runnable_now"] and ax["cost_class"] == "FREE")
    ax2 = assess({"native_id": "Z-2", "falsifier": VOID, "statement": "s"}, {})
    ck("absent falsifier blocks", not ax2["runnable_now"] and ax2["falsifier_state"] == "ABSENT")
    ax3 = assess({"native_id": "Z-3", "falsifier": "f",
                  "statement": "needs an NCM checkpoint and real model"}, {})
    ck("artifact cost blocks", not ax3["runnable_now"] and ax3["cost_class"] == "ARTIFACT")
    ax4 = assess({"native_id": "Z-4", "falsifier": "f",
                  "statement": "needs independently judged labels"}, {})
    ck("judgment cost blocks", ax4["cost_class"] == "JUDGMENT")

    row = to_register_row(ebr[1], "bridge", assess(ebr[1], {}), "selftest")
    ck("row schema keys", list(row.keys()) == ROW_FIELDS)
    ck("row fill condition sourced", row["fill_condition_source"] == "repo_declared")
    ck("row id stable", row["id"] == gap_id("bridge", ebr[1]["source_path"], ebr[1]["statement"]))
    row2 = to_register_row({"native_id": "Z-9", "statement": "no falsifier", "source_path": "x.md"},
                           "bridge", assess({"native_id": "Z-9", "statement": "no falsifier"}, {}), "selftest")
    ck("void discipline", row2["fill_condition"] is None and row2["opens_next"] is None)

    outdir = os.path.join(d, "out")
    ns = argparse.Namespace(bridge_root=d, em_root=None, out=outdir)
    cmd_emit(ns)
    ck("emit wrote three files", sorted(os.listdir(outdir)) ==
       ["bridge_gaps.jsonl", "cross_map.json", "experiments.jsonl"])
    rows = [json.loads(l) for l in open(os.path.join(outdir, "bridge_gaps.jsonl"))]
    ck("emit row count", len(rows) == 2 + 1 + 1)  # 2 ebr + 1 research + 1 live register
    try:
        cmd_emit(ns)
        ck("refuses nonempty out", False)
    except SystemExit:
        ck("refuses nonempty out", True)

    fams = em_runs_inventory(d)  # empty dir -> empty
    ck("empty em inventory", fams == {})

    n_fail = sum(1 for _, ok in checks if not ok)
    print(f"selftest: {len(checks) - n_fail}/{len(checks)} checks passed")
    sys.exit(1 if n_fail else 0)


def main():
    p = argparse.ArgumentParser(description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    for name in ("scan", "emit", "cross"):
        s = sub.add_parser(name)
        s.add_argument("--bridge-root", required=True)
        s.add_argument("--em-root", default=VOID)
        if name == "emit":
            s.add_argument("--out", required=True)
    sub.add_parser("selftest")
    a = p.parse_args()
    if a.cmd == "selftest":
        selftest()
    elif a.cmd == "scan":
        cmd_scan(a)
    elif a.cmd == "emit":
        cmd_emit(a)
    else:
        cmd_cross(a)


if __name__ == "__main__":
    main()

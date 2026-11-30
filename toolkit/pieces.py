"""pieces -- split a long run into pieces that are saved one at a time, resumed
on the next call, and assembled into one record when every piece is present.

CC0. Co-authored (JinnZ2, Perplexity). Stdlib only.

For runs too long for one sitting on a phone. A run is a fixed plan: an
ordered list of piece keys. Each call computes the next missing pieces until
a time budget is spent, and writes each piece to its own file as soon as it
is done, so a run stopped at any point loses at most the piece in progress.

  piece file   runs/pieces/<name>/<key>.json:
               {"key", "version", "elapsed_s", "written", "value",
                "imported_from" (only for pieces taken from an earlier run)}
  version      a hash of the source of the functions that compute a piece.
               A computed piece whose version is not the current one is
               stale: it is moved (not deleted) to stale/ and computed again.
               Imported pieces have version "imported" and are kept, and
               the assembled record lists them.
  writes       to a temporary file, then renamed: a write cut off midway
               leaves no half piece.

The budget is checked before each piece starts. One piece always runs to
the end, so the budget can be exceeded by one piece's time.
"""
import hashlib
import inspect
import json
import os
import re
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "runs" / "pieces"


def version(*fns):
    h = hashlib.sha256()
    for f in fns:
        h.update(inspect.getsource(f).encode("utf-8"))
    return h.hexdigest()[:16]


def _fname(key):
    return re.sub(r"[^A-Za-z0-9_.-]+", "_", key).strip("_") + ".json"


class Store:
    def __init__(self, name, root=None):
        self.dir = Path(root or ROOT) / name
        self.dir.mkdir(parents=True, exist_ok=True)

    def path(self, key):
        return self.dir / _fname(key)

    def load(self, key):
        p = self.path(key)
        if not p.exists():
            return None
        return json.loads(p.read_text(encoding="utf-8"))

    def save(self, key, value, ver, elapsed, imported_from=None):
        rec = {"key": key, "version": ver, "elapsed_s": round(elapsed, 3),
               "written": time.strftime("%Y-%m-%dT%H:%M:%S"), "value": value}
        if imported_from:
            rec["imported_from"] = imported_from
        p = self.path(key)
        tmp = p.with_suffix(".tmp")
        tmp.write_text(json.dumps(rec, indent=1) + "\n", encoding="utf-8")
        os.replace(tmp, p)
        return rec

    def retire(self, key):
        """Move a stale piece to stale/, keeping every earlier copy."""
        p = self.path(key)
        d = self.dir / "stale"
        d.mkdir(exist_ok=True)
        n = len(list(d.glob(p.stem + "*")))
        os.replace(p, d / f"{p.stem}.{n}.json")

    def status(self, plan, ver):
        done, stale, imported, missing = [], [], [], []
        for k in plan:
            r = self.load(k)
            if r is None:
                missing.append(k)
            elif r["version"] == "imported":
                imported.append(k)
            elif r["version"] == ver:
                done.append(k)
            else:
                stale.append(k)
        return {"done": done, "imported": imported, "stale": stale, "missing": missing}

    def run(self, plan, fn, ver, budget_s=120.0, log=lambda m: print(m, flush=True)):
        """Compute missing and stale pieces of plan, in plan order, until the
        budget is spent. Returns the status after the call."""
        t0 = time.monotonic()
        st = self.status(plan, ver)
        for k in st["stale"]:
            self.retire(k)
        todo = set(st["missing"]) | set(st["stale"])
        ran = 0
        for k in plan:
            if k not in todo:
                continue
            if time.monotonic() - t0 >= budget_s:
                break
            t = time.monotonic()
            value = fn(k)
            self.save(k, value, ver, time.monotonic() - t)
            ran += 1
            if log:
                log(f"piece {k}: {time.monotonic() - t:.1f} s")
        st = self.status(plan, ver)
        st["ran"] = ran
        return st

    def assemble(self, plan, ver):
        """Every piece's value by key, or None and the status if any is missing
        or stale."""
        st = self.status(plan, ver)
        if st["missing"] or st["stale"]:
            return None, st
        values, meta = {}, {"pieces": len(plan), "imported": len(st["imported"]),
                            "version": ver, "elapsed_s_total": 0.0, "imported_from": []}
        for k in plan:
            r = self.load(k)
            values[k] = r["value"]
            meta["elapsed_s_total"] += r["elapsed_s"]
            src = r.get("imported_from")
            if src and src not in meta["imported_from"]:
                meta["imported_from"].append(src)
        meta["elapsed_s_total"] = round(meta["elapsed_s_total"], 1)
        return values, meta

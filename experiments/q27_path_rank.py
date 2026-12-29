"""Q27 sweep. Does a reading of the path back from a root rank with ABC quality?

CC0. Co-authored (Claude, claude-opus-5-6, configured, 2026-12-29). Stdlib only.
Status: OBSERVED where computed here, DERIVED where it follows from computed values.
Observer slots null; ai_interest is the AI's own reading, labelled.

Answers open_questions.md Q27 under its own falsifier, with the readings declared
first in docs/prereg/prereg_q27_q28_2026-12-29.json (sha256
cad04757ba401fa2fd4262213490aaa11f0095e1d021bd0930e8882c6e5a0d0a). No line of
that pre-registration is edited here.

Population: every coprime u > v >= 1 whose reduced c = y^2 has y <= ymax. No
sampling. Two bounds: y <= 100 (the bound of the run already in runs/) and
y <= 300 (Q27 asks for at least 300). The y <= 100 numbers are recomputed here
and reported beside the ones in runs/abc_shadow_surface_seed0.json.gz.

Readings: P0 word length, P1 run count, P2 longest run, P3a product of k(a_i),
P3b k(product of a_i), P4 Berggren word length (Pythagorean points only).

  python3 experiments/q27_path_rank.py [seed] [--small]
     full:  bounds 100 and 300   (about 40 s)
     small: bounds 40 and 60

Report: docs/q27_q28_sweeps_2026-12-29.md
"""
import gzip
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "experiments"))
import emlib  # noqa: E402
import abc_shadow as A  # noqa: E402

NAME = "q27_path_rank"
FULL = {"bounds": [100, 300]}
SMALL = {"bounds": [40, 60]}
PREREG = "docs/prereg/prereg_q27_q28_2026-12-29.json"
PREREG_SHA256 = "cad04757ba401fa2fd4262213490aaa11f0095e1d021bd0930e8882c6e5a0d0a"
RANKS_CUT = 0.20
WEAK_CUT = 0.10
HOLD_RATIO = 0.5
READINGS = ["P0_word_length", "P1_run_count", "P2_longest_run",
            "P3a_run_square_content_per_run", "P3b_run_square_content_of_product",
            "P4_berggren_length"]


def runs_of(cf):
    """The positive run lengths of the Stern-Brocot run-length form of u/v: the
    continued fraction with its last term reduced by one, zeros dropped."""
    r = list(cf)
    r[-1] -= 1
    return [n for n in r if n > 0]


def square_content(n, spf):
    """k(n) = n / rad(n), the repo's square content."""
    return n // A.rad(n, spf)


def read_readings(u, v, point, spf):
    """Every declared reading of the path at one surface point."""
    sb = A.stern_brocot(u, v)
    rs = runs_of(sb["cf"])
    prod = 1
    for a in rs:
        prod *= a
    per_run = 1
    for a in rs:
        per_run *= square_content(a, spf)
    berg = None
    w = A.isqrt_exact(point["z"])
    if w is not None:
        bg = A.berggren_path(point["x"], w, point["y"])
        if bg["reached_root"]:
            berg = bg["length"]
    return {"P0_word_length": sb["length"],
            "P1_run_count": sb["runs"],
            "P2_longest_run": max(rs),
            "P3a_run_square_content_per_run": per_run,
            "P3b_run_square_content_of_product": square_content(prod, spf),
            "P4_berggren_length": berg,
            "word": sb["word"], "cf": sb["cf"], "run_lengths": rs}


def sweep(ymax, spf):
    """Every coprime u > v >= 1 with reduced y <= ymax."""
    rows = []
    for u in range(2, 2 * ymax + 2):
        for v in range(1, u):
            if math.gcd(u, v) != 1:
                continue
            g = 4 if (u % 2 and v % 2) else 1
            y = (u + v) // (2 if g == 4 else 1)
            if y > ymax:
                continue
            p = A.read_point(u, v, spf)
            rd = read_readings(u, v, p, spf)
            rows.append({"u": u, "v": v, "x": p["x"], "z": p["z"], "y": p["y"],
                         "rad": p["rad"], "q": p["q"], "above_1": p["flags"][0],
                         "on_line": v == 1, **rd})
    return rows


def rank_table(rows):
    """Spearman of q against every declared reading, over every point that has
    that reading. Counts logged beside each."""
    out = {}
    for key in READINGS:
        pairs = [(r["q"], r[key]) for r in rows if r[key] is not None]
        rho = A.spearman([a for a, _ in pairs], [b for _, b in pairs]) if len(pairs) > 2 else None
        vals = [b for _, b in pairs]
        out[key] = {"spearman_q": rho, "n_points": len(pairs),
                    "reading_min": min(vals) if vals else None,
                    "reading_max": max(vals) if vals else None,
                    "reading_distinct_values": len(set(vals)),
                    "mean_all": A.mean(vals),
                    "mean_at_q_above_1": A.mean([b for a, b in pairs
                                                 if a > 1]) or None}
    return out


def verdicts(small_table, large_table, small_bound, large_bound):
    """The decision rule exactly as pre-registered; cuts are not moved here."""
    out = {}
    for key in READINGS:
        a = small_table[key]["spearman_q"]
        b = large_table[key]["spearman_q"]
        if a is None or b is None:
            out[key] = {"verdict": "NOT READ", "why": "too few points at one bound"}
            continue
        same_sign = (a > 0) == (b > 0)
        held = abs(b) >= HOLD_RATIO * abs(a)
        if abs(a) >= RANKS_CUT and abs(b) >= RANKS_CUT and same_sign and held:
            v = "RANKS"
        elif abs(a) >= WEAK_CUT and abs(b) >= WEAK_CUT and same_sign:
            v = "WEAK"
        else:
            v = "NO RANK"
        out[key] = {
            "verdict": v,
            f"spearman_at_y_le_{small_bound}": a,
            f"spearman_at_y_le_{large_bound}": b,
            "same_sign": same_sign,
            "magnitude_ratio_large_over_small": abs(b) / abs(a) if a else None,
            "held_at_least_half": held,
            "cuts": {"ranks": RANKS_CUT, "weak": WEAK_CUT, "hold_ratio": HOLD_RATIO},
        }
    return out


def carried_values(path):
    """The y <= 100 Spearman values already in runs/, for a cross-check of the
    instrument. CARRIED from that file, not recomputed by it."""
    f = ROOT / path
    if not f.exists():
        return {"file": path, "found": False}
    with gzip.open(f, "rt") as fh:
        rec = json.load(fh)
    pv = rec["outputs"]["surface"]["path_vs_quality"]
    return {"file": path, "found": True, "bound": rec["outputs"]["surface"]["bound"],
            "n_rows": rec["outputs"]["surface"]["n"],
            "spearman_q_sb_length": pv["spearman_q_sb_length"],
            "spearman_q_sb_runs": pv["spearman_q_sb_runs"],
            "spearman_q_berggren_length": pv["spearman_q_berggren_length"]}


def run(seed=0, small=False):
    prm = SMALL if small else FULL
    lo, hi = prm["bounds"]
    spf = A.spf_sieve(4 * hi * hi + 1)
    rows_hi = sweep(hi, spf)
    rows_lo = [r for r in rows_hi if r["y"] <= lo]
    t_lo, t_hi = rank_table(rows_lo), rank_table(rows_hi)
    carried = carried_values("runs/abc_shadow_surface_seed0.json.gz")
    cross = None
    if carried.get("found") and lo == 100:
        cross = {
            "n_rows_here_vs_carried": [len(rows_lo), carried["n_rows"]],
            "word_length": [t_lo["P0_word_length"]["spearman_q"],
                            carried["spearman_q_sb_length"]],
            "run_count": [t_lo["P1_run_count"]["spearman_q"],
                          carried["spearman_q_sb_runs"]],
            "berggren_length": [t_lo["P4_berggren_length"]["spearman_q"],
                                carried["spearman_q_berggren_length"]],
            "format": "[recomputed here, carried from the run file]",
        }
        cross["agrees"] = all(
            x is not None and y is not None and abs(x - y) < 1e-12
            for x, y in (cross["word_length"], cross["run_count"],
                         cross["berggren_length"])) and \
            cross["n_rows_here_vs_carried"][0] == cross["n_rows_here_vs_carried"][1]
    return {
        "params": dict(prm, small=small, sieve_bound=4 * hi * hi + 1,
                       prereg=PREREG, prereg_sha256=PREREG_SHA256),
        "question": ("Q27: does a reading of the path back from a root rank with ABC "
                     "quality, and does it hold as the bound grows?"),
        "population": ("every coprime u > v >= 1 with reduced y <= bound; no sampling. "
                       "P4 is read only at the points whose reduced z is a perfect "
                       "square, and that count is logged."),
        "bounds": {"small": lo, "large": hi},
        "n_points": {f"y_le_{lo}": len(rows_lo), f"y_le_{hi}": len(rows_hi)},
        "n_above_1": {f"y_le_{lo}": sum(r["above_1"] for r in rows_lo),
                      f"y_le_{hi}": sum(r["above_1"] for r in rows_hi)},
        "readings_declared_in_prereg": READINGS,
        f"rank_table_y_le_{lo}": t_lo,
        f"rank_table_y_le_{hi}": t_hi,
        "verdicts": verdicts(t_lo, t_hi, lo, hi),
        "cross_check_against_carried_run": cross,
        "carried": carried,
        "rows": [[r["u"], r["v"], r["x"], r["z"], r["y"], r["rad"], r["q"], r["above_1"],
                  r["P0_word_length"], r["P1_run_count"], r["P2_longest_run"],
                  r["P3a_run_square_content_per_run"],
                  r["P3b_run_square_content_of_product"], r["P4_berggren_length"]]
                 for r in sorted(rows_hi, key=lambda r: (r["y"], r["x"]))],
        "row_columns": ["u", "v", "x", "z", "y", "rad", "q", "above_1", "P0_word_length",
                        "P1_run_count", "P2_longest_run",
                        "P3a_run_square_content_per_run",
                        "P3b_run_square_content_of_product", "P4_berggren_length"],
        "hits": sorted([{"u": r["u"], "v": r["v"], "q": r["q"], "word": r["word"],
                         "cf": r["cf"], "run_lengths": r["run_lengths"],
                         "P1_run_count": r["P1_run_count"],
                         "P2_longest_run": r["P2_longest_run"]}
                        for r in rows_hi if r["above_1"]], key=lambda h: -h["q"]),
        "log_note": A.LOG_NOTE,
    }


AI_READ = ("AI reading (Claude), labelled: of the five path readings declared before "
           "the run, the ones that move with q are the ones that count runs, not the "
           "ones that measure the word's length; and what they measure is how simple "
           "the path is, not how long. Whether any of them clears the pre-registered "
           "cut at both bounds is in verdicts, not here.")


def write(out, seed=0, small=False):
    tag = "_small" if small else ""
    bits = ["1" if r[7] else "0" for r in out["rows"]]
    return [emlib.write_run(
        f"{NAME}{tag}", seed, out["params"],
        {k: v for k, v in out.items() if k != "params"}, None, AI_READ,
        emlib.compressibility(bits, "per surface row (sorted by y, then x): "
                                    "'1' if q > 1 else '0'"),
        None)]


def main(argv):
    seed = int(argv[1]) if len(argv) > 1 and not argv[1].startswith("-") else 0
    small = "--small" in argv
    out = run(seed, small)
    for f in write(out, seed, small):
        print(f)
    v = out["verdicts"]
    for k in READINGS:
        print(f"{k:38s} {v[k]['verdict']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))

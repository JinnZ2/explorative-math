"""Q28 sweep. One form instead of a square root, and addition beside multiplication.

CC0. Co-authored (Claude, claude-opus-5-6, configured, 2026-12-29). Stdlib only.
Status: OBSERVED where computed here, DERIVED where it follows from computed values.
Observer slots null; ai_interest is the AI's own reading, labelled.

Answers open_questions.md Q28 under its own falsifier, with the family, the charts
and the decodes declared first in docs/prereg/prereg_q27_q28_2026-12-29.json (sha256
cad04757ba401fa2fd4262213490aaa11f0095e1d021bd0930e8882c6e5a0d0a). No line of that
pre-registration is edited here.

Family: every subset of the eight basis blades of Cl(3,0) that holds 1, commutes
pairwise and is closed under the product up to sign (exact/clifford.py
commuting_blade_sets(); computed, not assumed).

Decodes: for each chart, every Q_s(M) = <M s(M)>_0 with s a sign flip of the
chart's non-scalar blades that is an automorphism of the chart. Q_s is degree 2 in
the components, so it is a quadratic form and holds no square root.

Two questions, both exhaustive inside declared bounds, no sampling:
  1  is some Q_s scalar-valued, multiplicative and able to read every positive
     integer back, with no square root?
  2  does any chart carry addition and multiplication at the same time?

  python3 experiments/q28_charts.py [seed] [--small]
     full:  box 3, pair bound 300, round trip 2000  (about 1 min)
     small: box 2, pair bound 60,  round trip 200

Report: docs/q27_q28_sweeps_2026-12-29.md
"""
import itertools
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "experiments"))
import emlib  # noqa: E402
from exact import clifford as cl  # noqa: E402
import number_shape as NS  # noqa: E402

NAME = "q28_charts"
FULL = {"box": 3, "pair_bound": 300, "nmax": 2000, "rep_max": 300,
        "radius_dim1": 400, "radius_dim2": 400, "radius_dim4": 20}
SMALL = {"box": 2, "pair_bound": 60, "nmax": 200, "rep_max": 100,
         "radius_dim1": 120, "radius_dim2": 120, "radius_dim4": 10}
PREREG = "docs/prereg/prereg_q27_q28_2026-12-29.json"
PREREG_SHA256 = "cad04757ba401fa2fd4262213490aaa11f0095e1d021bd0930e8882c6e5a0d0a"
RUNTIME_ONLY = ("box, pair_bound, nmax, rep_max and the three search radii are set "
                "here at run time; the pre-registration fixes the box as -3..3, "
                "nmax 2000 and the pair bound 300, and leaves the search radius to "
                "be declared, which is what these three radius values are")


# ------------------------------------------------- arithmetic inside one chart
# A chart element is a tuple of exact integers, one per chart blade, in the
# chart's own blade order. The product table is Cl(3,0)'s own SIGN_TABLE cut
# down to the chart, so this is the same arithmetic as exact/clifford.py, only
# without the six components that are always zero here.

def chart_table(idx):
    """[(i, j) -> (position, sign)] for the chart's blades."""
    pos = {b: k for k, b in enumerate(idx)}
    tab = []
    for a in idx:
        row = []
        for b in idx:
            sign, blade = cl.SIGN_TABLE[a][b]
            row.append((pos[blade], sign))
        tab.append(row)
    return tab


def cmul(x, y, tab):
    out = [0] * len(x)
    for i, xi in enumerate(x):
        if xi == 0:
            continue
        row = tab[i]
        for j, yj in enumerate(y):
            if yj == 0:
                continue
            k, s = row[j]
            out[k] += s * xi * yj
    return tuple(out)


def to_mv(x, idx):
    comps = [0] * cl.SIZE
    for k, b in enumerate(idx):
        comps[b] = x[k]
    return cl.Mv(comps)


def sign_maps(idx, tab):
    """Every sign flip of the non-scalar blades that is an automorphism of the
    chart: s(b c) = s(b) s(c) on the chart's blades. The identity is included."""
    d = len(idx)
    out = []
    for signs in itertools.product((1, -1), repeat=d - 1):
        s = (1,) + signs                      # position 0 is the scalar blade
        ok = True
        for i in range(d):
            for j in range(d):
                k, _ = tab[i][j]
                if s[k] != s[i] * s[j]:
                    ok = False
                    break
            if not ok:
                break
        if ok:
            out.append(s)
    return out


def apply_sign(x, s):
    return tuple(a * b for a, b in zip(x, s))


def qform(x, s, tab):
    """Q_s(M) = <M s(M)>_0 and the non-scalar part of M s(M)."""
    p = cmul(x, apply_sign(x, s), tab)
    return p[0], p[1:]


def box_elements(d, box):
    return list(itertools.product(range(-box, box + 1), repeat=d))


def form_coefficients(d, s, tab):
    """Q_s written out as a quadratic polynomial in the components: the
    coefficient of c_i c_j, read off exactly by evaluation."""
    coef = {}
    for i in range(d):
        e = [0] * d
        e[i] = 1
        coef[f"c{i}^2"] = qform(tuple(e), s, tab)[0]
    for i in range(d):
        for j in range(i + 1, d):
            e = [0] * d
            e[i] = e[j] = 1
            cross = qform(tuple(e), s, tab)[0] - coef[f"c{i}^2"] - coef[f"c{j}^2"]
            if cross:
                coef[f"c{i}c{j}"] = cross
    return {k: v for k, v in coef.items() if v}


def study_chart(idx, prm):
    """Every declared decode on one chart, with the two exhaustive checks."""
    d = len(idx)
    names = [cl.BLADE_NAMES[i] for i in idx]
    tab = chart_table(idx)
    elems = box_elements(d, prm["box"])
    radius = {1: prm["radius_dim1"], 2: prm["radius_dim2"], 4: prm["radius_dim4"]}[d]
    forms = []
    for s in sign_maps(idx, tab):
        scalar_only = True
        first_nonscalar = None
        for x in elems:
            _, rest = qform(x, s, tab)
            if any(rest):
                scalar_only = False
                first_nonscalar = {"components": list(x),
                                   "non_scalar_part": list(rest)}
                break
        mult_pairs, mult_bad, first_mult_fail = 0, 0, None
        if scalar_only:
            for x in elems:
                qx = qform(x, s, tab)[0]
                for y in elems:
                    qy = qform(y, s, tab)[0]
                    qxy = qform(cmul(x, y, tab), s, tab)[0]
                    mult_pairs += 1
                    if qxy != qx * qy:
                        mult_bad += 1
                        if first_mult_fail is None:
                            first_mult_fail = {"M": list(x), "N": list(y),
                                               "Q_MN": qxy, "Q_M_times_Q_N": qx * qy}
        # which integers in 1..rep_max the form takes inside the declared radius
        hit = set()
        for x in itertools.product(range(-radius, radius + 1), repeat=d):
            q, rest = qform(x, s, tab)
            if 1 <= q <= prm["rep_max"] and not any(rest):
                hit.add(q)
        missing = [n for n in range(1, prm["rep_max"] + 1) if n not in hit]
        forms.append({
            "sign_map": {names[k]: s[k] for k in range(d)},
            "quadratic_form": form_coefficients(d, s, tab),
            "scalar_valued_on_box": scalar_only,
            "first_non_scalar_value": first_nonscalar,
            "multiplicative_pairs_checked": mult_pairs,
            "multiplicative_failures": mult_bad,
            "first_multiplicative_failure": first_mult_fail,
            "multiplicative_on_box": scalar_only and mult_bad == 0,
            "square_root_free": True,
            "search_radius": radius,
            "represented_count_in_1_to_rep_max": len(hit),
            "first_20_not_represented_inside_the_radius": missing[:20],
            "represents_every_n_in_1_to_rep_max_inside_the_radius": not missing,
            "radius_caveat": ("a value not found inside the radius is logged as not "
                              "found inside the radius, not as unrepresentable"),
        })
    return {"blades": names, "dimension": d, "n_box_elements": len(elems),
            "automorphism_sign_maps": len(forms), "forms": forms}


# ------------------------------------------------------ the two operations

def encodings(prm, spf):
    """The encodings Q28 names, each as a function n -> chart element or None."""
    return {
        "E1_digit_spread": {
            "chart": "all 8 blades (not commuting, not in the family)",
            "encode": lambda n: NS.e1_encode(n, 10)[0] if n < 10 ** cl.SIZE else None,
            "decode": lambda m: NS.e1_decode(m, 10),
        },
        "E2a_centre": {
            "chart": "1, e123",
            "encode": lambda n: NS.encode_multiplicative(n, NS.gaussian_factor, spf)[0],
            "decode": lambda m: m.norm2(),
        },
        "E2b_split": {
            "chart": "1, e1",
            "encode": lambda n: NS.encode_multiplicative(n, NS.split_factor, spf)[0],
            "decode": NS.split_norm,
        },
        "E2c_four": {
            "chart": "1, e1, e23, e123",
            "encode": lambda n: NS.encode_multiplicative(n, NS.four_factor, spf)[0],
            "decode": NS.four_decode,
        },
    }


def operation_tests(prm, spf):
    """Addition and multiplication, on the encode side and the decode side, over
    every ordered pair inside the bound. No sampling; every failure kept."""
    bound = prm["pair_bound"]
    out = {}
    for name, enc in encodings(prm, spf).items():
        cache = {}
        for n in range(1, bound + 1):
            cache[n] = enc["encode"](n)
        add = {"pairs": 0, "ok": 0, "fail": 0, "undefined": 0, "first_failures": []}
        mul = {"pairs": 0, "ok": 0, "fail": 0, "undefined": 0, "first_failures": []}
        dec_add = {"pairs": 0, "ok": 0, "fail": 0, "undefined": 0, "first_failures": []}
        dec_mul = {"pairs": 0, "ok": 0, "fail": 0, "undefined": 0, "first_failures": []}
        for a in range(1, bound + 1):
            ma = cache[a]
            for b in range(1, bound + 1):
                mb = cache[b]
                if a + b <= bound:
                    mab = cache[a + b]
                    add["pairs"] += 1
                    dec_add["pairs"] += 1
                    if ma is None or mb is None or mab is None:
                        add["undefined"] += 1
                        dec_add["undefined"] += 1
                    else:
                        if ma + mb == mab:
                            add["ok"] += 1
                        else:
                            add["fail"] += 1
                            if len(add["first_failures"]) < 5:
                                add["first_failures"].append(
                                    {"a": a, "b": b, "reason": "E(a) + E(b) != E(a + b)"})
                        got = enc["decode"](ma + mb)
                        if got == a + b:
                            dec_add["ok"] += 1
                        else:
                            dec_add["fail"] += 1
                            if len(dec_add["first_failures"]) < 5:
                                dec_add["first_failures"].append(
                                    {"a": a, "b": b, "decoded": got,
                                     "reason": "decode(E(a) + E(b)) != a + b"})
                if a * b <= bound:
                    mab = cache[a * b]
                    mul["pairs"] += 1
                    dec_mul["pairs"] += 1
                    if ma is None or mb is None or mab is None:
                        mul["undefined"] += 1
                        dec_mul["undefined"] += 1
                    else:
                        if ma * mb == mab:
                            mul["ok"] += 1
                        else:
                            mul["fail"] += 1
                            if len(mul["first_failures"]) < 5:
                                mul["first_failures"].append(
                                    {"a": a, "b": b, "reason": "E(a) E(b) != E(a b)"})
                        got = enc["decode"](ma * mb)
                        if got == a * b:
                            dec_mul["ok"] += 1
                        else:
                            dec_mul["fail"] += 1
                            if len(dec_mul["first_failures"]) < 5:
                                dec_mul["first_failures"].append(
                                    {"a": a, "b": b, "decoded": got,
                                     "reason": "decode(E(a) E(b)) != a b"})
        round_trip = {"exact": 0, "failed": 0, "undefined": 0}
        for n in range(1, prm["nmax"] + 1):
            m = enc["encode"](n)
            if m is None:
                round_trip["undefined"] += 1
            elif enc["decode"](m) == n:
                round_trip["exact"] += 1
            else:
                round_trip["failed"] += 1
        out[name] = {
            "chart": enc["chart"],
            "pair_bound": bound,
            "carries_addition": add["fail"] == 0 and add["ok"] > 0 and add["undefined"] == 0,
            "carries_multiplication": (mul["fail"] == 0 and mul["ok"] > 0
                                       and mul["undefined"] == 0),
            "carries_both": (add["fail"] == 0 and add["ok"] > 0 and add["undefined"] == 0
                             and mul["fail"] == 0 and mul["ok"] > 0
                             and mul["undefined"] == 0),
            "carries_addition_decode_side": (dec_add["fail"] == 0 and dec_add["ok"] > 0
                                             and dec_add["undefined"] == 0),
            "carries_multiplication_decode_side": (dec_mul["fail"] == 0 and dec_mul["ok"] > 0
                                                   and dec_mul["undefined"] == 0),
            "carries_both_decode_side": (dec_add["fail"] == 0 and dec_add["ok"] > 0
                                         and dec_add["undefined"] == 0
                                         and dec_mul["fail"] == 0 and dec_mul["ok"] > 0
                                         and dec_mul["undefined"] == 0),
            "addition_encode_side": add, "multiplication_encode_side": mul,
            "addition_decode_side": dec_add, "multiplication_decode_side": dec_mul,
            "round_trip_1_to_nmax": dict(round_trip, nmax=prm["nmax"]),
        }
    return out


def digit_spread_bound_dependence(limit=2000):
    """Where the digit spread stops decoding a product. Logged because the
    answer to Q28's second half is bound-dependent for this encoding and for no
    other one here: below the first failure it carries addition AND
    multiplication on the decode side, above it only addition."""
    first = None
    for a in range(1, limit + 1):
        for b in range(a, limit + 1):
            if a * b > limit:
                break
            ma = NS.e1_encode(a, 10)[0]
            mb = NS.e1_encode(b, 10)[0]
            if NS.e1_decode(ma * mb, 10) != a * b:
                if first is None or a * b < first["product"]:
                    first = {"a": a, "b": b, "product": a * b,
                             "decoded": NS.e1_decode(ma * mb, 10)}
    return {
        "smallest_product_that_stops_decoding": first,
        "why": ("e1 e1 = 1 in Cl(3,0), so two blade-1 digits fold back into the "
                "scalar slot; the first pair that reaches it is 10 x 10 (OBSERVED)"),
        "consequence": ("a pair bound below that product makes the digit spread look "
                        "like it carries both operations on the decode side; it is the "
                        "bound, not the encoding. Any claim here has to name its bound."),
        "search_limit_on_the_product": limit,
    }


def additive_forcing(prm, spf):
    """The structural reason, checked rather than assumed: if E carries addition
    and E(1) = the chart's 1, then E(n) = n times the chart's 1 for every n in
    the bound, and then a degree-2 decode reads n^2, not n."""
    rows = []
    for name, enc in encodings(prm, spf).items():
        e1 = enc["encode"](1)
        if e1 is None:
            rows.append({"encoding": name, "E_of_1": None})
            continue
        same_as_n_times_one = []
        for n in range(1, min(prm["pair_bound"], 50) + 1):
            m = enc["encode"](n)
            same_as_n_times_one.append(m is not None and m == e1 * n)
        rows.append({
            "encoding": name,
            "E_of_1_is_the_chart_one": e1 == cl.ONE,
            "E_of_n_equals_n_times_E_of_1_for_n_up_to_50": all(same_as_n_times_one),
            "how_many_of_the_first_50_match": sum(same_as_n_times_one),
        })
    probe = []
    for n in (1, 2, 3, 5, 10):
        m = cl.ONE * n
        probe.append({"n": n, "M": "n times 1",
                      "norm2": (m * m.reverse()).scalar(),
                      "four_norm": NS.four_norm(m)[0],
                      "split_norm": NS.split_norm(m)})
    return {
        "statement": ("additivity with E(1) = 1 forces E(n) = n * 1, and every "
                      "quadratic decode of n * 1 is n^2 times the decode of 1 "
                      "(DERIVED; the probe beside it is computed)"),
        "per_encoding": rows,
        "probe_on_n_times_one": probe,
    }


def run(seed=0, small=False):
    prm = SMALL if small else FULL
    spf = NS.spf_sieve(prm["nmax"] + 1)
    charts = cl.commuting_blade_sets()
    studied = [study_chart(idx, prm) for idx, _ in charts]
    ops = operation_tests(prm, spf)
    good = [{"chart": c["blades"], "sign_map": f["sign_map"],
             "quadratic_form": f["quadratic_form"],
             "represents_every_n_in_1_to_rep_max_inside_the_radius":
                 f["represents_every_n_in_1_to_rep_max_inside_the_radius"],
             "first_20_not_represented_inside_the_radius":
                 f["first_20_not_represented_inside_the_radius"]}
            for c in studied for f in c["forms"] if f["multiplicative_on_box"]]
    answer_1 = [g for g in good
                if g["represents_every_n_in_1_to_rep_max_inside_the_radius"]]
    both = [k for k, v in ops.items() if v["carries_both"]]
    both_dec = [k for k, v in ops.items() if v["carries_both_decode_side"]]
    return {
        "params": dict(prm, small=small, seed=seed, prereg=PREREG,
                       prereg_sha256=PREREG_SHA256, runtime_only_parameters=RUNTIME_ONLY),
        "question": ("Q28: one quadratic form instead of a square root, and addition "
                     "beside multiplication, in the blade-spanned commuting closed "
                     "charts of Cl(3,0)"),
        "family": {"n_charts": len(charts),
                   "dimensions": sorted({d for _, d in charts}, reverse=True),
                   "largest_dimension": max(d for _, d in charts),
                   "computed_by": "exact/clifford.py commuting_blade_sets()"},
        "charts": studied,
        "quadratic_forms_that_are_scalar_valued_and_multiplicative": good,
        "answer_question_1_forms_reading_every_n_back_with_no_square_root": answer_1,
        "operations": ops,
        "answer_question_2_encodings_carrying_both_operations": both,
        "answer_question_2_by_side": {
            "decode_side_as_Q28_words_it": {
                "carrying_both": both_dec,
                "carrying_addition_only": [k for k, v in ops.items()
                                           if v["carries_addition_decode_side"]
                                           and not v["carries_multiplication_decode_side"]],
                "carrying_multiplication_only": [k for k, v in ops.items()
                                                 if v["carries_multiplication_decode_side"]
                                                 and not v["carries_addition_decode_side"]],
                "reading": ("Q28 asks whether the sum of two shapes decodes to the sum "
                            "of the two numbers and the product to the product: this is "
                            "that reading, over every ordered pair inside the bound"),
            },
            "encode_side_stricter": {
                "carrying_both": both,
                "reading": ("E(a) + E(b) == E(a + b) and E(a) E(b) == E(a b) as "
                            "elements, which is stricter than the decode-side reading "
                            "because a shape can decode right without being the same "
                            "shape (the digit spread's carries)"),
            },
        },
        "additive_forcing": additive_forcing(prm, spf),
        "digit_spread_bound_dependence": digit_spread_bound_dependence(),
        "no_sampling": ("every chart, every automorphism sign map, every element of "
                        "the declared box, every ordered pair of them, and every "
                        "ordered pair of integers inside the pair bound"),
    }


AI_READ = ("AI reading (Claude), labelled: the four-dimensional chart's two directions "
           "do the same work twice, which is why its decode reads n^2 and why halving "
           "the degree to a quadratic form costs the coverage back. A chart carrying "
           "both operations would be a ring map from the integers into eight commuting "
           "components, and the run says where that breaks inside the bound.")


def write(out, seed=0, small=False):
    tag = "_small" if small else ""
    bits = ["1" if f["multiplicative_on_box"] else "0"
            for c in out["charts"] for f in c["forms"]]
    return [emlib.write_run(
        f"{NAME}{tag}", seed, out["params"],
        {k: v for k, v in out.items() if k != "params"}, None, AI_READ,
        emlib.compressibility(bits, "per (chart, sign map) in the order studied: '1' if "
                                    "the quadratic form is scalar-valued and "
                                    "multiplicative on the box"),
        None)]


def main(argv):
    seed = int(argv[1]) if len(argv) > 1 and not argv[1].startswith("-") else 0
    small = "--small" in argv
    out = run(seed, small)
    for f in write(out, seed, small):
        print(f)
    print("multiplicative quadratic forms:",
          len(out["quadratic_forms_that_are_scalar_valued_and_multiplicative"]))
    print("forms reading every n back, no square root:",
          len(out["answer_question_1_forms_reading_every_n_back_with_no_square_root"]))
    print("both operations, decode side:",
          out["answer_question_2_by_side"]["decode_side_as_Q28_words_it"]["carrying_both"]
          or "none")
    print("addition only, decode side:",
          out["answer_question_2_by_side"]["decode_side_as_Q28_words_it"]
          ["carrying_addition_only"] or "none")
    print("multiplication only, decode side:",
          out["answer_question_2_by_side"]["decode_side_as_Q28_words_it"]
          ["carrying_multiplication_only"] or "none")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))

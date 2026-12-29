"""Tests for experiments/q27_path_rank.py and experiments/q28_charts.py. CC0.
Co-authored."""
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "experiments"))
import q27_path_rank as Q27  # noqa: E402
import q28_charts as Q28  # noqa: E402
from exact import clifford as cl  # noqa: E402

OUT27 = Q27.run(0, small=True)
OUT28 = Q28.run(0, small=True)
PREREG = ROOT / "docs" / "prereg" / "prereg_q27_q28_2026-12-29.json"


class TestPrereg(unittest.TestCase):
    def test_prereg_is_on_disk_and_declares_both_questions(self):
        self.assertTrue(PREREG.exists())
        p = json.loads(PREREG.read_text())
        self.assertIn("Q27", p)
        self.assertIn("Q28", p)
        self.assertEqual(sorted(p["Q27"]["readings_declared"]), sorted(Q27.READINGS))

    def test_both_runs_name_the_prereg_and_its_hash(self):
        for out in (OUT27, OUT28):
            self.assertEqual(out["params"]["prereg"], Q27.PREREG)
            self.assertEqual(out["params"]["prereg_sha256"], Q27.PREREG_SHA256)


class TestQ27Readings(unittest.TestCase):
    def test_runs_of_matches_the_word(self):
        sb = Q27.A.stern_brocot(7, 3)
        self.assertEqual(sum(Q27.runs_of(sb["cf"])), sb["length"])
        self.assertEqual(len(Q27.runs_of(sb["cf"])), sb["runs"])

    def test_square_content(self):
        spf = Q27.A.spf_sieve(100)
        self.assertEqual(Q27.square_content(12, spf), 2)      # 12 / rad 6
        self.assertEqual(Q27.square_content(7, spf), 1)
        self.assertEqual(Q27.square_content(8, spf), 4)

    def test_longest_run_is_at_most_the_word_length(self):
        for r in OUT27["rows"][:200]:
            self.assertLessEqual(r[10], r[8])
            self.assertGreaterEqual(r[10], 1)

    def test_every_point_inside_the_bound_and_no_sampling(self):
        lo, hi = OUT27["bounds"]["small"], OUT27["bounds"]["large"]
        ys = [r[4] for r in OUT27["rows"]]
        self.assertLessEqual(max(ys), hi)
        self.assertEqual(OUT27["n_points"][f"y_le_{hi}"], len(OUT27["rows"]))
        self.assertLess(OUT27["n_points"][f"y_le_{lo}"], OUT27["n_points"][f"y_le_{hi}"])

    def test_verdicts_use_the_declared_cuts_only(self):
        for key, v in OUT27["verdicts"].items():
            self.assertIn(v["verdict"], {"RANKS", "WEAK", "NO RANK", "NOT READ"})
            if v["verdict"] != "NOT READ":
                self.assertEqual(v["cuts"]["ranks"], 0.20)
                self.assertEqual(v["cuts"]["weak"], 0.10)
                self.assertEqual(v["cuts"]["hold_ratio"], 0.5)

    def test_run_count_is_the_reading_that_moves_with_q(self):
        """The sign of the run count's rank: negative at both bounds, as the
        entry reports at y <= 100. The verdict itself is the rule's, not here."""
        for b in (OUT27["bounds"]["small"], OUT27["bounds"]["large"]):
            rho = OUT27[f"rank_table_y_le_{b}"]["P1_run_count"]["spearman_q"]
            self.assertLess(rho, 0)


class TestQ28Family(unittest.TestCase):
    def test_family_is_computed_not_assumed(self):
        self.assertEqual(OUT28["family"]["n_charts"], len(cl.commuting_blade_sets()))
        self.assertEqual(OUT28["family"]["largest_dimension"], 4)

    def test_sign_maps_are_automorphisms(self):
        for idx, _ in cl.commuting_blade_sets():
            tab = Q28.chart_table(idx)
            for s in Q28.sign_maps(idx, tab):
                self.assertEqual(s[0], 1)
                for i in range(len(idx)):
                    for j in range(len(idx)):
                        k, _ = tab[i][j]
                        self.assertEqual(s[k], s[i] * s[j])

    def test_chart_product_matches_the_full_algebra(self):
        for idx, _ in cl.commuting_blade_sets():
            tab = Q28.chart_table(idx)
            for x in Q28.box_elements(len(idx), 1)[:40]:
                for y in Q28.box_elements(len(idx), 1)[:40]:
                    got = Q28.to_mv(Q28.cmul(x, y, tab), idx)
                    want = Q28.to_mv(x, idx) * Q28.to_mv(y, idx)
                    self.assertEqual(got, want)

    def test_no_four_dimensional_quadratic_form_is_scalar_valued(self):
        for c in OUT28["charts"]:
            if c["dimension"] == 4:
                self.assertFalse(any(f["scalar_valued_on_box"] for f in c["forms"]))

    def test_each_two_dimensional_chart_has_exactly_one_multiplicative_form(self):
        for c in OUT28["charts"]:
            if c["dimension"] == 2:
                mult = [f for f in c["forms"] if f["multiplicative_on_box"]]
                self.assertEqual(len(mult), 1)
                self.assertEqual(mult[0]["multiplicative_failures"], 0)
                self.assertGreater(mult[0]["multiplicative_pairs_checked"], 0)

    def test_no_form_reads_every_n_back_without_a_square_root(self):
        self.assertEqual(
            OUT28["answer_question_1_forms_reading_every_n_back_with_no_square_root"], [])

    def test_no_chart_of_the_family_carries_both_operations(self):
        """E1 is not a chart of the family: it uses all eight blades, which do not
        commute. The three charts of the family never carry both, at either
        bound and on either side."""
        ops = OUT28["operations"]
        for name in ("E2a_centre", "E2b_split", "E2c_four"):
            self.assertFalse(ops[name]["carries_both"])
            self.assertFalse(ops[name]["carries_both_decode_side"])
        self.assertEqual(OUT28["answer_question_2_by_side"]["encode_side_stricter"]
                         ["carrying_both"], [])
        self.assertIn("E2c_four", OUT28["answer_question_2_by_side"]
                      ["decode_side_as_Q28_words_it"]["carrying_multiplication_only"])

    def test_the_digit_spread_is_bound_dependent_and_the_bound_is_logged(self):
        d = OUT28["digit_spread_bound_dependence"]
        self.assertEqual(d["smallest_product_that_stops_decoding"]["product"], 100)
        self.assertEqual(d["smallest_product_that_stops_decoding"]["a"], 10)
        side = OUT28["answer_question_2_by_side"]["decode_side_as_Q28_words_it"]
        if OUT28["params"]["pair_bound"] < 100:
            self.assertIn("E1_digit_spread", side["carrying_both"])
        else:
            self.assertIn("E1_digit_spread", side["carrying_addition_only"])

    def test_the_four_chart_still_carries_multiplication_exactly(self):
        m = OUT28["operations"]["E2c_four"]["multiplication_encode_side"]
        self.assertEqual(m["fail"], 0)
        self.assertEqual(m["undefined"], 0)
        self.assertGreater(m["ok"], 0)

    def test_every_failure_is_kept_with_a_reason(self):
        for name, v in OUT28["operations"].items():
            for side in ("addition_encode_side", "multiplication_encode_side",
                         "addition_decode_side", "multiplication_decode_side"):
                d = v[side]
                self.assertEqual(d["pairs"], d["ok"] + d["fail"] + d["undefined"])
                if d["fail"]:
                    self.assertTrue(d["first_failures"])
                    for f in d["first_failures"]:
                        self.assertIn("reason", f)


if __name__ == "__main__":
    unittest.main()

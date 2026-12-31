"""Tests for the graded (1 to 5) interest scale beside the original booleans.
CC0. Co-authored."""
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from explorative_math.annotations import (  # noqa: E402
    DIVERGENCE_RULE, GRADED_DIVERGENCE_RULE, GRADED_GAP, INTEREST_SCALE,
    divergence_state, interest_pair_kind, is_divergent, is_graded_divergent,
    observe, parse_observer_value, same_pair, same_report)
from explorative_math.core import ValidationError  # noqa: E402
from explorative_math.geometry import (  # noqa: E402
    count_geometry, iter_geometry_runs, validate_geometry_config)
from explorative_math.storage import create_dataset, read_jsonl  # noqa: E402
from explorative_math.validation import validate_dataset  # noqa: E402


def pair(human, ai):
    return {"human_interest": human, "ai_interest": ai}


class TestValues(unittest.TestCase):
    def test_the_scale_is_one_to_five(self):
        self.assertEqual(INTEREST_SCALE, (1, 2, 3, 4, 5))

    def test_cli_parsing_gives_an_integer(self):
        self.assertEqual(parse_observer_value("human_interest", "4"), 4)
        self.assertIs(parse_observer_value("human_interest", "false"), False)
        self.assertIsNone(parse_observer_value("human_interest", "null"))


class TestSameReport(unittest.TestCase):
    """True == 1 in Python, so the scale change has to be compared by type too.
    GPT's WO-GRADEINT1 review found this as a REVIEW_FAIL, 2026-12-29."""

    def test_a_boolean_and_an_integer_are_not_the_same_report(self):
        self.assertFalse(same_report(True, 1))
        self.assertFalse(same_report(1, True))
        self.assertFalse(same_report(False, 0))
        self.assertFalse(same_report(None, False))

    def test_the_same_value_on_the_same_scale_is(self):
        self.assertTrue(same_report(True, True))
        self.assertTrue(same_report(3, 3))
        self.assertTrue(same_report(None, None))
        self.assertFalse(same_report(3, 4))

    def test_same_pair_reads_both_slots(self):
        self.assertTrue(same_pair(pair(True, False), pair(True, False)))
        self.assertFalse(same_pair(pair(True, False), pair(1, False)))
        self.assertFalse(same_pair(pair(1, 5), pair(1, True)))


class TestRules(unittest.TestCase):
    def test_boolean_pairs_keep_the_old_rule_and_the_old_id(self):
        self.assertTrue(is_divergent(pair(True, False)))
        self.assertFalse(is_divergent(pair(True, True)))
        self.assertEqual(divergence_state(pair(True, False)),
                         (True, DIVERGENCE_RULE))
        self.assertEqual(DIVERGENCE_RULE, "explicit_nonnull_boolean_disagreement:v1")

    def test_graded_rule_is_a_gap_of_two_or_more(self):
        self.assertEqual(GRADED_GAP, 2)
        self.assertTrue(is_graded_divergent(pair(5, 3)))
        self.assertTrue(is_graded_divergent(pair(1, 5)))
        self.assertFalse(is_graded_divergent(pair(4, 5)))
        self.assertFalse(is_graded_divergent(pair(3, 3)))
        self.assertEqual(divergence_state(pair(5, 2)), (True, GRADED_DIVERGENCE_RULE))

    def test_a_graded_pair_never_fires_the_boolean_rule(self):
        self.assertFalse(is_divergent(pair(5, 1)))
        self.assertFalse(is_graded_divergent(pair(True, False)))

    def test_a_mixed_pair_is_not_comparable_and_opens_nothing(self):
        self.assertEqual(interest_pair_kind(pair(True, 1)), "not_comparable")
        self.assertEqual(interest_pair_kind(pair(5, False)), "not_comparable")
        self.assertEqual(divergence_state(pair(5, False)), (False, None))
        self.assertEqual(divergence_state(pair(None, 5)), (False, None))

    def test_kinds(self):
        self.assertEqual(interest_pair_kind(pair(True, False)), "boolean")
        self.assertEqual(interest_pair_kind(pair(1, 5)), "graded")
        self.assertEqual(interest_pair_kind(pair(None, None)), "not_comparable")


class TestArchive(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = Path(self.tmp.name) / "dataset"
        config = validate_geometry_config({"experiment": "trajectories",
                                           "dimensions": [2], "steps": 2})
        counts = count_geometry(config)
        create_dataset(self.path, config, iter_geometry_runs(config),
                       counts["runs"], counts["outputs"], source="geometry")
        self.entry = next(read_jsonl(self.path / "records.jsonl"))["id"]

    def tearDown(self):
        self.tmp.cleanup()

    def test_a_graded_report_is_accepted_and_the_record_stays_null(self):
        r = observe(self.path, self.entry, "human_interest", 4, "the owner",
                    "graded report, 5 = most curious")
        self.assertEqual(r["value"], 4)
        base = json.loads((self.path / "records.jsonl").read_text().splitlines()[0])
        self.assertIsNone(base["human_interest"])
        self.assertTrue(validate_dataset(self.path)["valid"])

    def test_off_scale_values_are_refused(self):
        for value in (0, 6, -1, 2.5, "4"):
            with self.assertRaises(ValidationError):
                observe(self.path, self.entry, "human_interest", value, "o", "r")

    def test_a_graded_gap_opens_an_event_under_the_graded_rule(self):
        observe(self.path, self.entry, "human_interest", 5, "the owner", "curious")
        observe(self.path, self.entry, "ai_interest", 2, "Claude", "its own reading")
        rows = [json.loads(line) for line
                in (self.path / "divergence.jsonl").read_text().splitlines()]
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["event"], "opened")
        self.assertEqual(rows[0]["derivation_rule"], GRADED_DIVERGENCE_RULE)
        self.assertEqual(rows[0]["values"], {"human_interest": 5, "ai_interest": 2})
        self.assertTrue(validate_dataset(self.path)["valid"])

    def test_a_gap_of_one_opens_nothing(self):
        observe(self.path, self.entry, "human_interest", 4, "the owner", "curious")
        observe(self.path, self.entry, "ai_interest", 5, "Claude", "its own reading")
        self.assertEqual((self.path / "divergence.jsonl").read_text(), "")
        self.assertTrue(validate_dataset(self.path)["valid"])

    def test_a_boolean_pair_still_opens_under_the_old_rule_id(self):
        observe(self.path, self.entry, "human_interest", True, "the owner", "curious")
        observe(self.path, self.entry, "ai_interest", False, "Claude", "its own reading")
        rows = [json.loads(line) for line
                in (self.path / "divergence.jsonl").read_text().splitlines()]
        self.assertEqual(rows[0]["derivation_rule"], DIVERGENCE_RULE)
        self.assertTrue(validate_dataset(self.path)["valid"])

    def test_moving_to_the_graded_scale_resolves_an_open_boolean_event(self):
        observe(self.path, self.entry, "human_interest", True, "the owner", "curious")
        observe(self.path, self.entry, "ai_interest", False, "Claude", "its own reading")
        observe(self.path, self.entry, "human_interest", 5, "the owner",
                "same run, now on the 1 to 5 scale")
        rows = [json.loads(line) for line
                in (self.path / "divergence.jsonl").read_text().splitlines()]
        self.assertEqual([r["event"] for r in rows], ["opened", "resolved"])
        self.assertEqual(rows[1]["derivation_rule"], DIVERGENCE_RULE)
        self.assertEqual(rows[1]["values"], {"human_interest": 5, "ai_interest": False})
        self.assertTrue(validate_dataset(self.path)["valid"])

    def _events(self):
        text = (self.path / "divergence.jsonl").read_text()
        return [json.loads(line) for line in text.splitlines()]

    def _observe_in_order(self, order):
        for slot, value in order:
            observe(self.path, self.entry, slot, value, "o", "r")
        self.assertTrue(validate_dataset(self.path)["valid"])
        return self._events()

    def test_true_to_one_closes_an_open_boolean_event(self):
        rows = self._observe_in_order([("human_interest", True), ("ai_interest", False),
                                       ("human_interest", 1)])
        self.assertEqual([r["event"] for r in rows], ["opened", "resolved"])
        self.assertEqual(rows[1]["derivation_rule"], DIVERGENCE_RULE)

    def test_one_to_true_closes_an_open_graded_event(self):
        rows = self._observe_in_order([("human_interest", 1), ("ai_interest", 5),
                                       ("human_interest", True)])
        self.assertEqual([r["event"] for r in rows], ["opened", "resolved"])
        self.assertEqual(rows[1]["derivation_rule"], GRADED_DIVERGENCE_RULE)

    def test_true_then_one_against_a_graded_value_opens_an_event(self):
        rows = self._observe_in_order([("human_interest", True), ("ai_interest", 5),
                                       ("human_interest", 1)])
        self.assertEqual([r["event"] for r in rows], ["opened"])
        self.assertEqual(rows[0]["derivation_rule"], GRADED_DIVERGENCE_RULE)
        self.assertEqual(rows[0]["values"], {"human_interest": 1, "ai_interest": 5})

    def test_one_then_true_against_a_boolean_opens_an_event(self):
        rows = self._observe_in_order([("human_interest", 1), ("ai_interest", False),
                                       ("human_interest", True)])
        self.assertEqual([r["event"] for r in rows], ["opened"])
        self.assertEqual(rows[0]["derivation_rule"], DIVERGENCE_RULE)

    def test_a_repeat_of_the_same_report_still_opens_nothing(self):
        self.assertEqual(self._observe_in_order([("human_interest", True),
                                                 ("human_interest", True)]), [])

    def test_a_repeat_of_the_same_graded_report_opens_nothing(self):
        self.assertEqual(self._observe_in_order([("human_interest", 3),
                                                 ("human_interest", 3)]), [])

    def test_history_keeps_every_report(self):
        observe(self.path, self.entry, "human_interest", False, "the owner", "first")
        observe(self.path, self.entry, "human_interest", 2, "the owner", "second")
        rows = [json.loads(line) for line
                in (self.path / "observers.jsonl").read_text().splitlines()]
        self.assertEqual([r["value"] for r in rows], [False, 2])


if __name__ == "__main__":
    unittest.main()

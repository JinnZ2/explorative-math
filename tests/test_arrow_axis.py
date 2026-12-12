"""Tests for experiments/arrow_axis.py. CC0. Co-authored."""
import unittest

import _path  # noqa: F401
import emlib
import arrow_axis as A


class Arrow(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.out = A.run(0)

    def test_counts(self):
        s = self.out["summary"]
        self.assertEqual(s["runs"], 36)
        self.assertEqual(s["arrow_runs_with_D_true"], 0)
        self.assertEqual(s["arrow_mutations"],
                         ["M5 quadratic", "M6 log", "M7 damping", "M8 periodic asym"])

    def test_control_has_no_arrow_and_keeps_D(self):
        for r in self.out["results"]:
            if r["mutation"] == "M0 none":
                self.assertFalse(r["ARROW"])
                self.assertTrue(r["D"])
                self.assertTrue(r["mirror_free"])

    def test_isometric_step_means_no_arrow(self):
        for r in self.out["results"]:
            if r["step_isometry"] is True:
                self.assertFalse(r["ARROW"])

    def test_reversal_orientation(self):
        for r in self.out["results"]:
            if r["mutation"] in ("M0 none", "M1 4th plane m=3") and r["span"] == r["ambient_declared"]:
                dets = {round(x["det_on_span"]) for x in r["symmetries_found"] if x["order_reversing"]}
                self.assertEqual(dets, {-1} if r["mutation"] == "M0 none" else {1})

    def test_logged_file(self):
        rec = emlib.load_run(emlib.RUNS / "arrow_axis_seed0.json")
        self.assertIsNone(rec["human_interest"])


if __name__ == "__main__":
    unittest.main()

"""Tests for experiments/spherical_anchor.py. CC0. Co-authored."""
import unittest

import _path  # noqa: F401
import emlib
import spherical_anchor as A


class Anchor(unittest.TestCase):
    def test_controls_and_verdicts(self):
        out = A.run(0)
        self.assertTrue(out["controls_ok"])
        self.assertEqual(out["control_positive"]["verdict"], "MATCH")
        v = {x["chain"]: x["verdict"] for x in out["survivors"]}
        self.assertEqual(len(v), 4)
        self.assertEqual(v["6D 5-cells N=24 (1, 7, 12)"], "MATCH")
        self.assertEqual(sum(1 for x in v.values() if x == "UNDECIDED"), 3)
        for x in out["survivors"]:
            self.assertTrue(x["D_every_window_regular"] and x["D_step_is_one_isometry"])

    def test_logged_file(self):
        rec = emlib.load_run(emlib.RUNS / "spherical_anchor_seed0.json")
        self.assertIsNone(rec["human_interest"])


if __name__ == "__main__":
    unittest.main()

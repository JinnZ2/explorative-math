"""Tests for toolkit/pieces.py and rounding_bound's piece mode.
CC0. Co-authored (JinnZ2, Perplexity)."""
import json
import tempfile
import unittest

import _path  # noqa: F401
import rounding_bound as RB
from toolkit import pieces


def square(k):
    return {"v": int(k) ** 2}


class Store(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.s = pieces.Store("t", self.tmp.name)
        self.plan = [str(i) for i in range(5)]

    def tearDown(self):
        self.tmp.cleanup()

    def test_budget_zero_runs_nothing(self):
        st = self.s.run(self.plan, square, "v1", budget_s=0, log=None)
        self.assertEqual((st["ran"], len(st["missing"])), (0, 5))

    def test_resume_and_assemble(self):
        calls = []

        def fn(k):
            calls.append(k)
            return square(k)
        self.s.save("0", square("0"), "v1", 0.1)
        self.s.save("1", square("1"), "v1", 0.1)
        self.assertIsNone(self.s.assemble(self.plan, "v1")[0])
        st = self.s.run(self.plan, fn, "v1", log=None)
        self.assertEqual(calls, ["2", "3", "4"])      # done pieces are not recomputed
        self.assertEqual(st["missing"], [])
        values, meta = self.s.assemble(self.plan, "v1")
        self.assertEqual(values["4"], {"v": 16})
        self.assertEqual(meta["pieces"], 5)

    def test_stale_is_kept_and_recomputed(self):
        self.s.save("0", {"v": -1}, "old", 0.0)
        st = self.s.run(["0"], square, "v1", log=None)
        self.assertEqual(st["ran"], 1)
        self.assertEqual(self.s.load("0")["value"], {"v": 0})
        kept = list((self.s.dir / "stale").glob("*.json"))
        self.assertEqual(len(kept), 1)
        self.assertEqual(json.loads(kept[0].read_text())["value"], {"v": -1})

    def test_imported_counts_as_done(self):
        self.s.save("0", {"v": 0}, "imported", 0.0, imported_from="x.json")
        st = self.s.status(["0"], "v1")
        self.assertEqual(st["imported"], ["0"])
        _, meta = self.s.assemble(["0"], "v1")
        self.assertEqual(meta["imported_from"], ["x.json"])

    def test_half_write_is_not_a_piece(self):
        (self.s.dir / "0.tmp").write_text("{")         # a write cut off midway
        self.assertEqual(self.s.status(["0"], "v1")["missing"], ["0"])


class RoundingPieces(unittest.TestCase):
    def test_plan_order_low_digits_first(self):
        keys = RB.plan(("A4",), 2)
        self.assertTrue(all(k.endswith("|drift") for k in keys[:15]))
        self.assertTrue(keys[15].endswith("|d00") and keys[-1].endswith("|d02"))

    def test_pieces_equal_one_sitting(self):
        values = {k: RB.compute(k) for k in RB.plan(("A4",), 3)}
        out = RB.from_pieces(values, ("A4",), 3)
        ref = RB.analyse([RB.row(RB.code_of("A4", r), RB.drift_piece(RB.code_of("A4", r)),
                                 {d: RB.count_piece(RB.code_of("A4", r), d)["count"]
                                  for d in range(4)}) for r in RB.RING_SETS], ("A4",), 3)
        self.assertEqual(out["rows"], ref["rows"])
        self.assertEqual(out["rows"][0]["sweep"][3]["count"], 5)


class CommittedPieces(unittest.TestCase):
    """The pieces in runs/pieces/rounding_bound assemble into the one-sitting
    full run, value for value."""
    def test_assemble_equals_full_run(self):
        import wythoff_residual as W
        store = pieces.Store("rounding_bound")
        keys = RB.plan(tuple(W.GROUPS), RB.DMAX)
        values, meta = store.assemble(keys, RB.piece_version())
        self.assertIsNotNone(values, "pieces missing or stale")
        self.assertEqual(meta["imported"], 0)
        full = json.loads((pieces.ROOT.parent / "rounding_bound_seed0.json").read_text())
        out = RB.from_pieces(values, tuple(W.GROUPS), RB.DMAX)
        self.assertEqual(out["rows"], full["outputs"]["rows"])


if __name__ == "__main__":
    unittest.main()

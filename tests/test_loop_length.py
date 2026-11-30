"""Tests for experiments/loop_length.py (ba). CC0. Co-authored (JinnZ2, Perplexity)."""
import json
import random
import unittest
from pathlib import Path

import _path  # noqa: F401
import loop_length as L

ROOT = Path(__file__).resolve().parents[1]


class Diagrams(unittest.TestCase):
    def test_components_rank3(self):
        names = sorted(" x ".join(c[0] for c in comp) for comp in L.components(3))
        self.assertIn("A3", names)
        self.assertIn("A1 x I2(5)", names)
        self.assertIn("A1 x A1 x A1", names)
        self.assertEqual(len(names), 3 + 10 + 1)

    def test_factors(self):
        comp = (("I2(5)", {(0, 1): 5}, 2), ("A1", {}, 1))
        self.assertEqual(L.factors(comp, (0, 1, 2), False), [10])
        self.assertEqual(L.factors(comp, (0, 1, 2), True), [5])

    def test_subsets(self):
        self.assertEqual(len(L.subsets(L.KINDS_A)), 8)
        self.assertTrue(all(s[0] == "R1" for s in L.subsets(L.KINDS_A)))


class RankThree(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.stores, _, _ = L.build((1, 2, 3), random.Random(0))

    def test_rank2_closes_with_R1(self):
        rd = L.reading(self.stores[2], 2)
        self.assertEqual(rd["A"]["R1"]["residual"], 0)
        self.assertEqual(rd["step_count"]["A"], 1)

    def test_rank3_preregistered(self):
        rd = L.reading(self.stores[3], 3)
        for s, want in L.PREDICTED_A[3].items():
            self.assertEqual(rd["A"]["".join(s)]["residual"], want, s)
        self.assertEqual(rd["step_count"], {"A": 3, "B": 2})

    def test_snubs_need_alternation(self):
        st = self.stores[3]
        snubs = [sig for sig, o in st.objs.items() if o["vertices"] in (24, 60)
                 and any(c["label"] in ("s B3[0, 1, 2]", "s H3[0, 1, 2]")
                         for c in o["constructions"])]
        self.assertEqual(len(snubs), 2)
        for sig in snubs:
            self.assertEqual(st.kinds(sig, "A"), [frozenset({"R1", "R3"})])


class Record(unittest.TestCase):
    def test_prereg_matches_code(self):
        pre = json.loads((ROOT / L.PREREG).read_text())
        pr = pre["predictions"]
        self.assertEqual(pr["L3_r4"]["residual_by_subset"],
                         {"".join(k): v for k, v in L.PREDICTED_A[4].items()})
        self.assertEqual(pr["L4_r5"]["residual_by_subset"],
                         {"".join(k): v for k, v in L.PREDICTED_A[5].items()})
        self.assertEqual({k: pre["targets"][f"r{k}"]["count"] for k in (2, 3, 4, 5)}, L.TARGET)


if __name__ == "__main__":
    unittest.main()

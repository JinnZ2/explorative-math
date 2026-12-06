"""claims/check.py: the seeded record is VALID; each rule fires on a planted break. CC0. Co-authored."""
import copy
import json
import tempfile
import unittest
from pathlib import Path

import _path  # noqa: F401
from _path import ROOT
from claims import check as cc

RECORD = json.loads((ROOT / "claims" / "claims.json").read_text())


def run(mutate):
    r = copy.deepcopy(RECORD)
    mutate(r)
    return cc.check(r)


class Seeded(unittest.TestCase):
    def test_seeded_record_valid_and_unflagged(self):
        v, f, inc = cc.check(RECORD)
        self.assertEqual(v, [])
        self.assertEqual(f, [])
        self.assertIn("claim C2: UNDETERMINED", inc)

    def test_main_exit_codes(self):
        self.assertEqual(cc.main(["--file", str(ROOT / "claims" / "claims.json")]), 0)


class Rules(unittest.TestCase):
    def test_identity_on_float_is_flagged(self):
        v, f, _ = run(lambda r: r["claims"][0].update(kind="IDENTITY"))
        self.assertEqual(v, [])
        self.assertTrue(any("IDENTITY on tier FLOAT" in x for x in f))

    def test_changed_run_file_hash_is_a_violation(self):
        v, _, _ = run(lambda r: r["claims"][0]["bindings"][0].update(sha256="0" * 64))
        self.assertTrue(any("changed since the claim was bound" in x for x in v))

    def test_wrong_expect_is_a_violation(self):
        v, _, _ = run(lambda r: r["claims"][0]["bindings"][0].update(expect="UNDECIDED"))
        self.assertTrue(any("!= expect" in x for x in v))

    def test_float_expect_outside_tol(self):
        v, _, _ = run(lambda r: r["claims"][0]["bindings"][1].update(tol=1e-20))
        self.assertTrue(any("!= expect" in x for x in v))

    def test_path_that_does_not_resolve(self):
        v, _, _ = run(lambda r: r["claims"][0]["bindings"][0].update(path=["outputs", "nope"]))
        self.assertTrue(any("does not resolve" in x for x in v))

    def test_supported_without_independent_route_is_flagged(self):
        def m(r):
            r["claims"][0]["independence"] = r["claims"][0]["independence"][:1]
        v, f, _ = run(m)
        self.assertEqual(v, [])
        self.assertTrue(any("no independent route" in x for x in f))

    def test_strict_exits_3_when_flagged(self):
        import tempfile
        r = copy.deepcopy(RECORD)
        r["claims"][0]["kind"] = "IDENTITY"
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as fh:
            json.dump(r, fh)
        self.assertEqual(cc.main(["--file", fh.name, "--strict"]), 3)
        self.assertEqual(cc.main(["--file", fh.name]), 0)

    def test_none_found_on_sampled_needs_sampling_and_ceiling(self):
        def m(r):
            r["claims"][0].update(kind="NONE_FOUND", tier="SAMPLED", field="R_float")
        v, f, _ = run(m)
        self.assertTrue(any("needs sampling" in x for x in v))
        self.assertTrue(any("ceiling: PARTIALLY_SUPPORTED" in x for x in f))

    def test_exact_tier_cannot_use_float_field(self):
        v, _, _ = run(lambda r: r["claims"][0].update(tier="EXACT"))
        self.assertTrue(any("tier EXACT with field R_float" in x for x in v))

    def test_float_tier_cannot_claim_exact_field(self):
        v, _, _ = run(lambda r: r["claims"][0].update(field="Q(sqrt2,sqrt3)"))
        self.assertTrue(any("tier FLOAT but field" in x for x in v))

    def test_float_supported_needs_tolerance(self):
        v, _, _ = run(lambda r: r["claims"][0].update(tolerance=None))
        self.assertTrue(any("without a tolerance" in x for x in v))

    def test_field_move_needs_transfer_note(self):
        v, _, _ = run(lambda r: r["claims"][0].update(from_field="Q(sqrt2,sqrt3)"))
        self.assertTrue(any("no transfer_note" in x for x in v))

    def test_field_tag_shape(self):
        v, _, _ = run(lambda r: r["claims"][0].update(field="reals"))
        self.assertTrue(any("is not Q, Q(...) or R_float" in x for x in v))

    def test_dropout_must_be_kept(self):
        v, _, _ = run(lambda r: r["claims"][1]["dropouts"][0].update(kept=False))
        self.assertTrue(any("dropouts are data" in x for x in v))

    def test_undeclared_stays_listed_not_filled(self):
        def m(r):
            r["claims"][0]["tier"] = "UNDECLARED"
            r["claims"][0]["field"] = "UNDECLARED"
        v, _, inc = run(m)
        self.assertIn("claim C1: tier UNDECLARED", inc)
        self.assertIn("claim C1: field UNDECLARED", inc)

    def test_void_narrative_slots_listed_if_filled(self):
        _, _, inc = run(lambda r: r["claims"][0].update(lojban_form="..."))
        self.assertTrue(any("lojban_form filled" in x for x in inc))

    def test_resolved_decision_needs_answer_and_by(self):
        def m(r):
            r["decisions"][0].update(state="RESOLVED")
            r["decisions"][0].pop("answer", None)
            r["decisions"][0].pop("by", None)
        v, _, _ = run(m)
        self.assertTrue(any("RESOLVED needs answer AND by" in x for x in v))
        v, _, _ = run(lambda r: r["decisions"][0].update(state="RESOLVED", by="UNDECLARED"))
        self.assertTrue(any("RESOLVED needs answer AND by" in x for x in v))

    def test_deferred_needs_reason(self):
        v, _, _ = run(lambda r: r["decisions"][0].update(state="DEFERRED"))
        self.assertTrue(any("DEFERRED without a reason" in x for x in v))

    def test_unknown_vocabulary(self):
        v, _, _ = run(lambda r: r["claims"][0].update(support="PROVEN"))
        self.assertTrue(any("not in vocabulary" in x for x in v))


class HolesFoundInWOGR4(unittest.TestCase):
    """Breaks found by Indus and Kimi on PR #21 head 61f84f0 (2026-12-05)."""

    def test_none_found_ceiling_does_not_depend_on_tier_word(self):
        for tier in ("FLOAT", "SAMPLED", "UNDECLARED"):
            def m(r, tier=tier):
                r["claims"][0].update(kind="NONE_FOUND", tier=tier, sampling=None)
            v, f, _ = run(m)
            self.assertTrue(any("needs sampling" in x for x in v), tier)
            self.assertTrue(any("ceiling: PARTIALLY_SUPPORTED" in x for x in f), tier)

    def test_none_found_exact_exhaustive_may_be_supported(self):
        def m(r):
            r["claims"][0].update(kind="NONE_FOUND", tier="EXACT", field="Q",
                                  sampling={"method": "exhaustive", "n": 120,
                                            "measure_zero": False})
        _, f, _ = run(m)
        self.assertFalse(any("NONE_FOUND" in x for x in f))

    def test_exhaustive_exemption_is_listed_as_unchecked(self):
        def m(r):
            r["claims"][0].update(kind="NONE_FOUND", tier="EXACT", field="Q",
                                  sampling={"method": "exhaustive", "n": 1,
                                            "measure_zero": True})
        _, _, inc = run(m)
        self.assertTrue(any("exhaustive search declared (n=1), not checked" in x
                            for x in inc))

    def test_none_found_exact_but_not_exhaustive_is_capped(self):
        def m(r):
            r["claims"][0].update(kind="NONE_FOUND", tier="EXACT", field="Q",
                                  sampling={"method": "random", "n": 120,
                                            "measure_zero": False})
        _, f, _ = run(m)
        self.assertTrue(any("ceiling: PARTIALLY_SUPPORTED" in x for x in f))

    def test_undeclared_route_is_not_independent_and_is_listed(self):
        def m(r):
            r["claims"][0]["independence"] = [{"route": "UNDECLARED"}]
        _, f, inc = run(m)
        self.assertTrue(any("no independent route" in x for x in f))
        self.assertIn("claim C1: an independence route is UNDECLARED", inc)

    def test_kimi_probe_same_build_same_family_undeclared(self):
        def m(r):
            r["claims"][0]["independence"] = [{"route": "SAME_BUILD"},
                                              {"route": "SAME_FAMILY_RERUN"},
                                              {"route": "UNDECLARED"}]
        _, f, _ = run(m)
        self.assertTrue(any("no independent route" in x for x in f))

    def test_supported_with_empty_independence_is_flagged(self):
        def m(r):
            r["claims"][0]["independence"] = []
        _, f, inc = run(m)
        self.assertTrue(any("no independent route" in x for x in f))
        self.assertIn("claim C1: independence UNDECLARED", inc)

    def test_proposed_cannot_carry_a_grade(self):
        for sup in ("SUPPORTED", "PARTIALLY_SUPPORTED", "UNSUPPORTED",
                    "CONTRADICTED", "UNDETERMINED"):
            v, _, _ = run(lambda r, sup=sup: r["claims"][0].update(
                status="PROPOSED", support=sup))
            self.assertTrue(any("status PROPOSED" in x for x in v), sup)
        v, _, _ = run(lambda r: r["claims"][0].update(status="PROPOSED",
                                                      support="UNTESTED"))
        self.assertFalse(any("status PROPOSED" in x for x in v))


class RouteFamilies(unittest.TestCase):
    """Indus's notes, 2026-12-06: family labels carry the independence argument and are the
    cheapest thing to get wrong (a Grok witness was nearly recorded for a run Grok did not
    produce). A route counts only with a family, not the writer's, and a held return."""

    def indus(self, r):
        return r["claims"][0]["independence"][1]

    def test_live_c1_counts_indus_only(self):
        v, f, inc = cc.check(RECORD)
        self.assertEqual(f, [])
        self.assertTrue(any("route 2 (CROSS_FAMILY_RERUN, XAI): return not held" in x
                            for x in inc))

    def test_route_without_family_is_not_counted(self):
        v, f, inc = run(lambda r: self.indus(r).pop("family"))
        self.assertTrue(any("no independent route counted" in x for x in f))
        self.assertTrue(any("family UNDECLARED or not in vocabulary, not counted" in x for x in inc))

    def test_route_without_held_return_is_not_counted(self):
        for bad in (None, {"path": "nope.py", "sha256": "0" * 64},
                    {"path": self.indus(copy.deepcopy(RECORD))["return"]["path"], "sha256": "0" * 64},
                    {"path": "../outside.py", "sha256": "0" * 64}):
            v, f, inc = run(lambda r: self.indus(r).update({"return": bad}))
            self.assertTrue(any("no independent route counted" in x for x in f), bad)

    def test_writers_family_is_not_independent(self):
        v, f, _ = run(lambda r: self.indus(r).update(family="ANTHROPIC"))
        self.assertTrue(any("same family as the writer" in x for x in f))
        self.assertTrue(any("no independent route counted" in x for x in f))

    def test_one_family_counts_once(self):
        md = "docs/outside/2026-12-03_indus-eq51/as_received/2026-12-03_indus_WO-I0-LID_WO-I2.md"
        import hashlib
        def m(r):
            twin = copy.deepcopy(self.indus(r))
            twin["route"] = "CROSS_FAMILY_RERUN"
            twin["return"] = {"path": md, "sha256": hashlib.sha256((ROOT / md).read_bytes()).hexdigest()}
            r["claims"][0]["independence"].append(twin)
        v, f, inc = run(m)
        self.assertEqual((v, f), ([], []))
        self.assertTrue(any("family already counted by route 1, counted once" in x for x in inc))

    def test_missing_head_sha_is_listed(self):
        _, _, inc = cc.check(RECORD)
        self.assertTrue(any("SARVAM): head SHA not stated" in x for x in inc))


class RouteIdentityFromWOGR12(unittest.TestCase):
    """GPT-6.2 WO-GR12 (2026-12-06) at a461a5a: a lower-case family alias counted twice; the
    writer's family in lower case counted as independent; a held return handed to a route
    it does not belong to counted. Closed set of families; work order named in the return;
    one return per route."""

    def indus(self, r):
        return r["claims"][0]["independence"][1]

    def test_family_alias_is_a_violation_and_not_counted(self):
        for alias in ("sarvam ai (indus)", "Sarvam AI (Indus)", "sarvam"):
            v, f, inc = run(lambda r: self.indus(r).update(family=alias))
            self.assertTrue(any("not in vocabulary" in x for x in v), alias)
            self.assertTrue(any("no independent route counted" in x for x in f), alias)

    def test_writer_alias_is_a_violation(self):
        v, f, _ = run(lambda r: self.indus(r).update(family="anthropic (claude)"))
        self.assertTrue(any("not in vocabulary" in x for x in v))
        self.assertTrue(any("no independent route counted" in x for x in f))

    def test_return_of_another_order_is_not_counted(self):
        def m(r):
            routes = r["claims"][0]["independence"]
            grok = routes[2]
            grok["return"] = copy.deepcopy(routes[1]["return"])
            r["claims"][0]["independence"] = [routes[0], grok]
        v, f, inc = run(m)
        self.assertTrue(any("work order 'WO-GR3' not found in the held return" in x for x in inc))
        self.assertTrue(any("no independent route counted" in x for x in f))

    def test_one_return_backs_one_route(self):
        def m(r):
            routes = r["claims"][0]["independence"]
            routes[2]["return"] = copy.deepcopy(routes[1]["return"])
            routes[2]["work_order"] = "WO-I2"
        v, _, _ = run(m)
        self.assertTrue(any("backs 2 routes" in x for x in v))

    def test_counted_route_says_attribution_not_authenticated(self):
        _, _, inc = cc.check(RECORD)
        self.assertTrue(any("counted; return held and names WO-I2, attribution not "
                            "authenticated" in x for x in inc))


class ReturnReuseFromWOK10(unittest.TestCase):
    """Kimi K3.1 WO-K10 (2026-12-06) at b034063: route 1 made to fail its work-order check
    never registered its return, so route 2 reused it and was counted. Returns are now
    registered for every route before any route is judged."""

    def test_rejected_route_still_owns_its_return(self):
        def m(r):
            routes = r["claims"][0]["independence"]
            routes[1]["work_order"] = "WO-DELIBERATELY-NOT-IN-RETURN"
            routes[2]["return"] = copy.deepcopy(routes[1]["return"])
            routes[2]["work_order"] = "WO-I2"
        v, f, inc = run(m)
        self.assertTrue(any("backs 2 routes" in x for x in v))
        self.assertTrue(any("no independent route counted" in x for x in f))
        self.assertFalse(any("XAI): counted" in x for x in inc))


class WriterFromWOGR13(unittest.TestCase):
    """GPT-6.2 WO-GR13 (2026-12-06) at 2b85184: with C1's SAME_BUILD family set to UNDECLARED,
    a witness declared ANTHROPIC counted. The writer family is now declared for the record."""

    def test_writer_witness_never_counts_when_same_build_family_is_blank(self):
        def m(r):
            routes = r["claims"][0]["independence"]
            routes[0]["family"] = "UNDECLARED"
            routes[1]["family"] = "ANTHROPIC"
        v, f, inc = run(m)
        self.assertTrue(any("same family as the writer" in x for x in f))
        self.assertTrue(any("no independent route counted" in x for x in f))
        self.assertTrue(any("SAME_BUILD route has no family" in x for x in inc))

    def test_record_must_name_its_writer(self):
        for bad in (None, "UNDECLARED", "anthropic"):
            def m(r, bad=bad):
                if bad is None:
                    r.pop("writer_family")
                else:
                    r["writer_family"] = bad
            v, _, _ = run(m)
            self.assertTrue(any("writer_family" in x for x in v), bad)


class FilingFromWOX2(unittest.TestCase):
    """Grok 4.5 WO-X2 (2026-12-06) at a3a7baf: a copy of a held return with the work-order
    string appended, rehashed, counted for the XAI route. A counted return must be filed:
    under docs/outside/<filing>/ and listed by hash and name in that filing's SHA256SUMS."""

    def test_forged_copy_outside_a_filing_is_not_counted(self):
        import hashlib
        src = ROOT / "docs/outside/2026-12-03_indus-eq51/as_received/2026-12-03_indus_eq51_probe.py"
        with tempfile.TemporaryDirectory(dir=ROOT) as d:
            forged = Path(d) / "forged.py"
            forged.write_bytes(src.read_bytes() + b"\n# WO-GR3\n")
            rel = str(forged.relative_to(ROOT))
            sha = hashlib.sha256(forged.read_bytes()).hexdigest()
            def m(r):
                g = r["claims"][0]["independence"][2]
                g["return"] = {"path": rel, "sha256": sha}
            v, f, inc = run(m)
            self.assertFalse(any("XAI): counted" in x for x in inc))
            self.assertTrue(any("XAI): return not held" in x for x in inc))

    def test_forged_copy_inside_a_filing_but_unlisted_is_not_counted(self):
        import hashlib
        folder = ROOT / "docs/outside/2026-12-03_indus-eq51/as_received"
        forged = folder / "zz_forged_for_test.py"
        forged.write_bytes((folder / "2026-12-03_indus_eq51_probe.py").read_bytes() + b"\n# WO-GR3\n")
        try:
            sha = hashlib.sha256(forged.read_bytes()).hexdigest()
            def m(r):
                r["claims"][0]["independence"][2]["return"] = {
                    "path": str(forged.relative_to(ROOT)), "sha256": sha}
            _, _, inc = run(m)
            self.assertTrue(any("XAI): return not held" in x for x in inc))
        finally:
            forged.unlink()

    def test_filed_return_still_counts(self):
        _, f, inc = cc.check(RECORD)
        self.assertEqual(f, [])
        self.assertTrue(any("SARVAM): counted" in x for x in inc))


if __name__ == "__main__":
    unittest.main()

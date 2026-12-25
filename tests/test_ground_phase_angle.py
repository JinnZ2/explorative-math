"""Tests for toolkit/spectrum.py, toolkit/uscrn.py and experiments bf-bj.
No network and no NOAA file: station files are made up here. CC0. Co-authored."""
import cmath
import math
import random
import tempfile
import unittest
from datetime import date
from pathlib import Path

import _path  # noqa: F401
import diffusion_phase as DP
import emlib
import growth_in_place as GP
import necedah_suspects as NS
import station_phase_angle as SP
import station_wet_dry as WD
from toolkit import spectrum as S
from toolkit import uscrn as U


def write_station(folder, name, p, seed, yearly=.2):
    """Ten years of daily01 lines for a CONSTRUCTED station with true angle 90 p."""
    d0, d1 = date(2014, 1, 1).toordinal(), date(2024, 1, 1).toordinal()
    x = DP.made_up_surface(d1 - d0, seed)
    y = U.made_up_ground(x, yearly, p)
    rng, wet, lines = random.Random(seed), .2, {}
    for i, d in enumerate(range(d0, d1)):
        wet = min(.4, max(.05, wet + rng.gauss(0, .01)))
        t = date.fromordinal(d)
        f = ["99999", t.strftime("%Y%m%d"), "3", "-90.0", "44.0"] + ["0.0"] * 13
        f += ["%.3f" % wet] * 5 + ["%.1f" % x[i]] * 3 + ["%.1f" % ((x[i] + y[i]) / 2), "%.1f" % y[i]]
        if i % 97 == 5:
            f[25] = "-9999.0"
        lines.setdefault(t.year, []).append(" ".join(f))
    for yr, ls in lines.items():
        (Path(folder) / f"CRND0103-{yr}-{name}.txt").write_text("\n".join(ls) + "\n")


class Spectrum(unittest.TestCase):
    def test_fft_against_the_sum(self):
        rng = random.Random(0)
        for n in (1, 2, 7, 8, 30, 83):
            a = [complex(rng.gauss(0, 1), rng.gauss(0, 1)) for _ in range(n)]
            b = [sum(v * cmath.exp(-2j * math.pi * j * k / n) for j, v in enumerate(a)) for k in range(n)]
            self.assertLess(max(abs(p - q) for p, q in zip(S.fft(a), b)), 1e-10)

    def test_pair_there_and_back(self):
        rng = random.Random(1)
        for n in (16, 91, 100):
            x, y = ([rng.gauss(0, 1) for _ in range(n)] for _ in range(2))
            a, b = S.irfft_pair(*S.rfft_pair(x, y), n)
            self.assertLess(max(abs(p - q) for p, q in zip(a + b, x + y)), 1e-11)

    def test_lstsq_percentile_unwrap_interp(self):
        t = [0, 1, 2, 3, 4]
        c = S.lstsq([[1.0] * 5, t], [2 + 3 * v for v in t])
        self.assertAlmostEqual(c[0], 2)
        self.assertAlmostEqual(c[1], 3)
        self.assertEqual(S.percentile([4, 1, 3, 2], 50), 2.5)
        w = S.unwrap([0, 3, -3, 0])
        self.assertAlmostEqual(w[2], 2 * math.pi - 3)
        self.assertEqual(S.interp(1.5, [0, 1, 2], [0, 10, 20]), 15)
        self.assertEqual(S.interp(9, [0, 1, 2], [0, 10, 20]), 20)


class Constructed(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.out = DP.run(0, small=True)

    def test_half_period_late_leaves_e_to_minus_pi(self):
        g = self.out["A_ground"]
        self.assertAlmostEqual(g["half_period_late"]["amplitude_left"], math.exp(-math.pi), delta=3e-4)
        self.assertAlmostEqual(g["ratio"], 1, delta=5e-3)
        self.assertAlmostEqual(self.out["C_ekman"]["speed_left"], math.exp(-math.pi), delta=1e-4)

    def test_carried_heat_moves_the_ratio_both_ways(self):
        r = {round(b["carried_m_per_year"], 2): b["ratio"] for b in self.out["B_carried"]}
        self.assertLess(r[3.15], r[.95])
        self.assertLess(r[.95], 1)
        self.assertGreater(r[-.95], 1)

    def test_angle_by_makeup(self):
        a = [d["angle_at_1_10_100_a_year"] for d in self.out["D_angle_by_makeup"]]
        self.assertEqual([round(v) for v in a[0]], [0, 0, 0])
        self.assertTrue(all(abs(v - 45) < 1e-9 for v in a[1]))
        self.assertEqual([round(v) for v in a[-1]], [90, 90, 90])
        self.assertLess(a[2][0], a[2][1])            # loss: below 45, back toward it when faster
        self.assertGreater(a[4][0], a[4][2])         # carried: above 45, back toward it

    def test_relation_at_45(self):
        r = self.out["E_relation"]
        self.assertAlmostEqual(r["at_45"]["i_to_the_i"], math.exp(-math.pi / 2), places=12)
        self.assertAlmostEqual(r["at_45"]["path_into_centre_from_1_summed"], math.sqrt(2), places=6)
        self.assertAlmostEqual(r["left_after_half_turn_by_angle"]["45"], math.exp(-math.pi), places=12)

    def test_reader_gives_back_a_known_angle(self):
        for c in self.out["F_reader_control"]:
            for v in c["read_at_four_bands"] + [c["read_from_power"]]:
                self.assertAlmostEqual(v, c["true_angle"], delta=.5)


class Growth(unittest.TestCase):
    def test_places(self):
        self.assertAlmostEqual(max(GP.grow("closed")[0]), 1.001, places=6)
        self.assertLess(max(GP.grow("fed")[0]), 10)
        self.assertGreater(max(GP.grow("opening")[0]), 50)

    def test_slope_se_on_a_line(self):
        t = [0, 1, 2, 3, 4, 5]
        k, se = GP.slope_se(t, [2 * v + (.1 if i % 2 else -.1) for i, v in enumerate(t)], 1)
        self.assertAlmostEqual(k, 2, delta=.1)
        self.assertGreater(se, 0)

    def test_surroundings_name_the_change_sooner(self):
        rows = {d["looks"]: d["rows"] for d in emlib.load_run(emlib.RUNS / "growth_in_place_seed0.json")["outputs"]["detection"]}
        three_percent = [i for i, r in enumerate(rows["size x24"]) if r["rate_changed"] == .03]
        for i in three_percent:
            self.assertGreater(rows["size x12 + surroundings x12"][i]["right"],
                               2 * rows["size x48"][i]["right"])
            self.assertLess(rows["size x12 + some other place's surroundings x12"][i]["right"], .15)


class Stations(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.dir = cls.tmp.name
        cls.true = {"XX_Aton_1_N": 41 / 90, "XX_Aton_2_S": 41 / 90, "XX_Bton_1_N": .5,
                    "XX_Cton_1_N": 48 / 90}
        for i, (k, p) in enumerate(cls.true.items()):
            write_station(cls.dir, k, p, 10 + i)
        cls.out = SP.run(cls.dir)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_known_angles_come_back(self):
        self.assertEqual(self.out["stations_looked_at"], 4)
        self.assertEqual(self.out["left_out"], {})
        for k, p in self.true.items():
            r = self.out["stations"][k]
            for v in r["angle"] + [r["power_angle"]]:
                self.assertAlmostEqual(v, 90 * p, delta=1.0)
            self.assertTrue(SP.is_steady(r["angle"]))
        self.assertEqual(self.out["summary"]["steady"], 4)
        self.assertEqual(len(self.out["summary"]["towns"]["pairs"]), 1)

    def test_missing_code_is_not_a_temperature(self):
        rows = U.read_station(self.dir, "XX_Bton_1_N")
        self.assertIsNone(rows[5][1][2])
        self.assertGreater(min(r[1][2] for r in rows if r[1][2] is not None), -60)

    def test_long_run_refuses_short_and_broken_records(self):
        rows = U.read_station(self.dir, "XX_Bton_1_N")
        self.assertEqual(U.long_run([])[2], "no file")
        self.assertIn("under 4 years", U.long_run(rows[:1000])[2])
        broken = [r for i, r in enumerate(rows) if (i // 700) % 2 == 0]
        self.assertIn("unbroken", U.long_run(broken)[2])

    def test_wet_dry(self):
        rows = U.read_station(self.dir, "XX_Bton_1_N")
        r = WD.one(rows, .2, random.Random(0), draws=100)
        self.assertGreater(r["moisture_wet"], r["moisture_dry"])
        # this ground does not know about water: wet and dry read the same, near 45
        self.assertLess(abs(r["wet_minus_dry"]), 1.5)
        self.assertAlmostEqual(r["wet"], 45, delta=2)

    def test_no_data_is_refused_with_a_reason(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(U.NoData):
                SP.run(d)
            with self.assertRaises(U.NoData):
                WD.run(d)
            with self.assertRaises(U.NoData):
                NS.run(d)


class Necedah(unittest.TestCase):
    def test_floor_without_a_change_of_ground_is_uniform(self):
        w = 2 * math.pi / U.YEAR / 86400
        self.assertAlmostEqual(abs(NS.transfer("floor", [0, .7, 0], w, .8) - NS.transfer("uniform", [0], w, .8)), 0, places=12)
        self.assertAlmostEqual(abs(NS.transfer("carried", [0, 0], w, .8) - NS.transfer("uniform", [0], w, .8)), 0, places=12)

    def test_stepping_matches_the_exact_uniform_ground(self):
        n = 3 * 365
        top = [10 * math.cos(2 * math.pi * i / 365) for i in range(n)]
        _, low, s = NS.step_one(top, {}, layers=120, h=3000.0)
        self.assertLess(s, .5)
        a, b = NS.harmonic(range(730, n), [top[730:], low[730:]], 1)
        exact = NS.transfer("uniform", [math.log(2.0 / 1.5)], 2 * math.pi / U.YEAR / 86400, .8)
        self.assertAlmostEqual(-math.log(abs(b / a)), -math.log(abs(exact)), delta=.01)

    def test_too_long_a_step_is_refused(self):
        with self.assertRaises(ValueError):
            NS.step_one([0.0] * 3, {}, h=4000.0)

    def test_fit_finds_a_known_answer(self):
        t = [i / 10 for i in range(40)]
        y = [3 * math.exp(-.7 * v) for v in t]
        p, c = NS.fit(lambda q: [q[0] * math.exp(-q[1] * v) - u for v, u in zip(t, y)], [1., 0.], [-9, -9], [9, 9])
        self.assertAlmostEqual(p[0], 3, places=4)
        self.assertAlmostEqual(p[1], .7, places=4)

    def test_floor_angles(self):
        rows = {(r["floor_m"], r["thermal_inertia_ratio"]): r for r in NS.floor_angles()["rows"]}
        r = rows[(4.2, 2.8)]
        self.assertAlmostEqual(r["angle"][0], 38.5, delta=.05)   # held at the year
        self.assertAlmostEqual(r["angle"][3], 45.2, delta=.05)   # let go at 50 days


class LoggedRuns(unittest.TestCase):
    """The numbers the report states, read from the committed run files."""

    def test_schema_and_void_slots(self):
        for n in (GP.NAME, DP.NAME, SP.NAME, WD.NAME, NS.NAME):
            for tail in ("", "_small"):
                r = emlib.load_run(emlib.RUNS / f"{n}{tail}_seed0.json")
                emlib.check_run(r)
                self.assertIsNone(r["human_interest"])
                self.assertEqual(emlib.nonfinite_paths(r), [])

    def test_all_stations(self):
        o = emlib.load_run(emlib.RUNS / "station_phase_angle_seed0.json")["outputs"]
        s = o["summary"]
        self.assertEqual((o["stations_looked_at"], s["kept"], sum(o["left_out"].values())), (157, 78, 79))
        self.assertEqual((s["steady"], s["near_45"]), (28, 9))
        self.assertEqual(s["steady"], sum(SP.is_steady(r["angle"]) for r in o["stations"].values()))
        self.assertEqual([round(v, 1) for v in s["middle_angle_by_band"]], [44.0, 44.2, 42.7, 43.3])
        self.assertEqual((s["below_45_at_all_four"], s["above_45_at_all_four"]), (31, 12))
        self.assertEqual(s["narrower_bands"]["first_6"]["within_4_deg"], 19)
        self.assertEqual(s["narrower_bands"]["first_8"]["within_4_deg"], 16)
        self.assertNotIn(NS.STATION, s["narrower_bands"]["first_6"]["names"])

    def test_wet_dry(self):
        s = emlib.load_run(emlib.RUNS / "station_wet_dry_seed0.json")["outputs"]["summary"]
        self.assertEqual((s["places"], s["wetter_toward_0"], s["wetter_toward_90"]), (69, 31, 38))
        self.assertEqual((s["moves"], s["moves_whole_years"]), (9, 7))

    def test_necedah(self):
        o = emlib.load_run(emlib.RUNS / "necedah_suspects_seed0.json")["outputs"]
        r = {x["suspect"]: round(x["attenuation_over_lag"], 2) for x in o["B_suspects"]["rows"]}
        self.assertEqual(r["MEASURED, the same years"], 1.26)
        self.assertEqual(r["uniform sand"], 1.0)
        self.assertEqual(r["wetter ground from 3 m down"], 1.27)
        self.assertLess(o["B_suspects"]["stability"], .5)
        self.assertTrue(all(v > 1.1 for v in o["A_by_depth_and_year"]["by_year_20_to_100_cm"].values()))


if __name__ == "__main__":
    unittest.main()

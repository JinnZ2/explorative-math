"""monotile_bridge -- hat and spectre floors through two sister repos' own code. CC0. Co-authored.

    python3 experiments/monotile_bridge.py --bridge PATH --rosetta PATH [--small]

Nothing of either repo is copied here: the clones are read where they stand, and each clone's
commit goes in the run file. The symmetry detector of the bridge needs numpy (its own import);
without numpy that one reading is NOT_RUN. Everything else is stdlib only.

Reads peaks and stiffness from runs/monotile_battery_seed0.json, so run monotile_battery first.
"""
import argparse
import json
import math
import random
import subprocess
import sys
import time
import zlib
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from exact import monotile as M          # noqa: E402
import emlib  # noqa: E402
from toolkit import tilings as T         # noqa: E402

SOUND_SPEED = 343.0        # m/s, declared, not measured
TILE_AREA = 1.0            # m^2, declared
STRAIN = 1e-3              # declared
MODULUS = 1e9              # Pa for a reading of 1, declared
CONDUCTANCE = 1.0          # S for a reading of 1, declared


def head(path):
    r = subprocess.run(["git", "-C", str(path), "rev-parse", "HEAD"], capture_output=True, text=True)
    return r.stdout.strip() or "unknown"


# ---------------------------------------------------------------- B1: cube corners seen along [111]

def corner_directions(gies):
    """Angle, in the plane square to [111], of each cube corner; None for the two on the axis."""
    e1 = (1 / math.sqrt(2), -1 / math.sqrt(2), 0.0)
    e2 = (1 / math.sqrt(6), 1 / math.sqrt(6), -2 / math.sqrt(6))
    out = {}
    for i, c in gies.CORNERS.items():
        x = sum(a * b for a, b in zip(c, e1))
        y = sum(a * b for a, b in zip(c, e2))
        out[i] = None if math.hypot(x, y) < 1e-9 else math.degrees(math.atan2(y, x)) % 360
    return out


def b1(gies, floors):
    ang = corner_directions(gies)
    ring = sorted((a, i) for i, a in ang.items() if a is not None)
    steps = [round((b[0] - a[0]) % 360, 9) for a, b in zip(ring, ring[1:] + ring[:1])]
    out = {"corner_ring": [i for _, i in ring], "steps_deg": steps, "on_the_axis": sorted(i for i, a in ang.items() if a is None),
           "neighbours_on_the_ring_differ_in_one_bit": all(bin(a[1] ^ b[1]).count("1") == 1 for a, b in zip(ring, ring[1:] + ring[:1]))}
    for nm, tiles in floors.items():
        rots = sorted({t["rot"] for t in tiles})
        out[nm] = {"directions_deg": [30 * r for r in rots], "count": len(rots),
                   "fit": all((r - rots[0]) % 2 == 0 for r in rots) and len(rots) <= len(ring)}
    return out


# ---------------------------------------------------------------- B2, B3: tokens

KIND = {"H": "O", "T": "I", "P": "X", "F": "D"}


def hat_tokens(tiles, ring):
    """vertex = the cube corner that points the tile's way, operator = handedness, symbol = metatile."""
    r0 = min(t["rot"] for t in tiles) % 2
    return [format(ring[(t["rot"] - r0) // 2 % 6], "03b") + ("||" if t["flip"] else "|") + KIND[t["meta"]]
            for t in tiles]


def b2(codec, tiles, ring, spectres):
    toks = hat_tokens(tiles, ring)
    s = codec.encode_stream(toks)
    back = codec.decode_stream(s)
    inv = {format(c, "03b"): i for i, c in enumerate(ring)}
    kind = {v: k for k, v in KIND.items()}
    r0 = min(t["rot"] for t in tiles) % 2
    read = []
    for tok in back:
        op = "||" if "||" in tok else "|"
        read.append((inv[tok[:3]] * 2 + r0, op == "||", kind[tok[3 + len(op):]]))
    same = read == [(t["rot"], t["flip"], t["meta"]) for t in tiles]
    labels = sorted({t["label"] for t in spectres})
    return {"tiles": len(tiles), "bits": len(s), "bits_per_tile": len(s) / len(tiles),
            "rotation_handedness_kind_recovered": same,
            "distinct_tokens_used": len(set(toks)), "tokens_available": 128,
            "lost": "position: the tokens carry which way, which hand and which metatile, not where",
            "spectre": {"directions": len({t["rot"] for t in spectres}), "labels": len(labels), "label_names": labels,
                        "fits": False, "why": "12 directions into 8 vertex values and more than 4 labels into 4 symbols"}}


def packed(vals):
    return len(zlib.compress(bytes(vals), 9))


def b3(codec, tiles, ring, floor_hex, seed=0):
    """zlib bytes per tile, one byte a token, the tiles read row by row across a disc.
    Rows: height bands of one tile side, left to right, the same rule for every floor."""
    f = T.from_addresses("hat", tiles, 1.0, T.S3)
    R = f.reach * 0.98

    def rows(fl):
        idx = fl.disc(min(R, fl.reach))
        return sorted(idx, key=lambda i: (round(fl.centres[i].imag), fl.centres[i].real))
    toks = [int(codec.encode(t), 2) for t in hat_tokens(tiles, ring)]
    scan = [toks[i] for i in rows(f)]
    n = len(scan)
    hexs = [int(codec.encode("001|O"), 2)] * n
    rnd = random.Random(seed)
    shuf = []
    for _ in range(20):
        v = scan[:]
        rnd.shuffle(v)
        shuf.append(packed(v) / n)
    build = toks[:n]
    # a row order and a build order see different neighbours, so both are given
    H = -sum(c / n * math.log2(c / n) for c in Counter(scan).values())
    return {"tiles": n, "bytes_per_tile_rows": packed(scan) / n, "bytes_per_tile_build_order": packed(build) / n,
            "bytes_per_tile_hexagon": packed(hexs) / n,
            "bytes_per_tile_shuffled": {"mean": sum(shuf) / 20, "min": min(shuf), "max": max(shuf)},
            "entropy_bits_per_tile_one_at_a_time": H}


# ---------------------------------------------------------------- B4: the bridge's symmetry detector

def b4(detector, floors, R):
    out = {}
    for nm, f in floors.items():
        idx = f.disc(R)
        src = [{"position": [f.centres[i].real, f.centres[i].imag, 0.0], "strength": 1.0, "type": "tile"} for i in idx]
        found = detector.findSymmetries(src, {"min": [-R] * 3, "max": [R] * 3})
        names = [s["type"] + " " + str(s.get("plane", s.get("axis"))) + (f" {s['n_fold']}" if "n_fold" in s else "") for s in found]
        # a flat floor is always its own mirror through its own plane: that one says nothing
        out[nm] = {"tiles": len(idx), "found": names,
                   "in_plane": [x for x in names if x != "reflective z"]}
    return out


# ---------------------------------------------------------------- B5: the encoders fed with readings

def bits_of(cls, data):
    e = cls()
    e.from_geometry(data)
    return e.to_binary()


def b5(enc, battery, floors):
    out = {"declared": {"tile_area_m2": TILE_AREA, "sound_speed_m_s": SOUND_SPEED, "strain": STRAIN,
                        "Pa_per_unit_stiffness": MODULUS, "S_per_unit_conductivity": CONDUCTANCE}}
    for nm, f in floors.items():
        r = battery[nm]
        pk = r["peaks"]["strongest"][:6]
        ph, fr, am, res = [], [], [], []
        for p in pk:
            a = T.amp([f.centres[i] for i in f.disc(min(f.reach, 15.0))], complex(*p["k"]))
            ph.append(abs(math.atan2(a.imag, a.real)))
            fr.append(SOUND_SPEED * p["abs_k"] / (2 * math.pi * math.sqrt(TILE_AREA)))
            am.append(math.sqrt(p["I_over_N2"]))
            res.append(p["I_over_N2"])
        s = r["springs"]
        g = r["seam_flow"]
        o = {"fed": {"frequency_hz": fr, "amplitude": am, "phase_radians": ph, "stiffness": [s["C11"], s["C22"], s["C12"], s["C66"]],
                     "seam_conductivity": [g["xx"], g["yy"]]}}
        o["sound"] = bits_of(enc["sound"], {"phase_radians": ph, "frequency_hz": fr, "amplitude": am, "resonance_index": res})
        o["wave"] = bits_of(enc["wave"], {"amplitudes": am, "phases_rad": ph})
        o["pressure"] = bits_of(enc["pressure"], {"stresses_Pa": [STRAIN * MODULUS * c for c in o["fed"]["stiffness"]], "strains": [STRAIN] * 4})
        o["electric"] = bits_of(enc["electric"], {"conductivity_S": [CONDUCTANCE * c for c in o["fed"]["seam_conductivity"]]})
        out[nm] = o
    # the physics run: color sent to one angle, and the heights one tile stands at
    q = ROOT / "runs" / "monotile_physics_seed0.json"
    if q.exists() and "light" in enc:
        ph_ = json.loads(q.read_text())["outputs"]
        for nm in floors:
            col = ph_["optics"][nm]["color_nm_at_30_deg"][:6]
            out[nm]["light"] = bits_of(enc["light"], {"polarization": ["V"] * len(col), "spectrum_nm": col,
                                       "interference_intensity": [0.5] * len(col), "photon_spin": ["R"] * len(col)})
            out[nm]["fed"]["color_nm"] = col
            hs = ph_["stands_on"].get("spectre" if nm.startswith("spectre") else nm)
            if hs:
                e = [9.81 * h for h in hs["centre_heights"]]         # J for one kilogram, one metre tile
                out[nm]["gravity"] = bits_of(enc["gravity"], {"potential_energy": e})
                out[nm]["fed"]["standing_energy_J"] = e
    ref = out["hexagon"]
    out["differs_from_hexagon"] = {nm: {k: None if len(out[nm][k]) != len(ref[k]) else sum(a != b for a, b in zip(out[nm][k], ref[k]))
                                       for k in ("sound", "wave", "pressure", "electric", "light", "gravity") if k in out[nm] and k in ref} for nm in floors if nm != "hexagon"}
    return out


# ---------------------------------------------------------------- Rosetta's own code

def hat_record():
    return {
        "id": "SHAPE_READ.ONE_TILE_NEVER_REPEATING", "geometry": "floor of one tile shape that has no repeat",
        "solving_for": "cover a plane without gap or overlap, one tile shape, and leave no shift that lands the floor on itself",
        "constraints": [
            {"name": "whole seams meet: every edge is shared by two tiles", "sits": "internal_uniform", "ratio": "edge / edge",
             "note": "exact, checked by cancelling edges"},
            {"name": "one handedness only (spectre)", "sits": "internal_uniform", "ratio": "mirrored / drawn",
             "note": "the rule that forbids the mirrored tile beside the drawn one"}],
        "why_not_the_other_geometry": {"other_geometry": "hexagon", "recovered_term": "a repeat",
                                       "note": "the hexagon covers with less seam per area and repeats; nothing in minimal seam asks for no repeat"},
        "removal_test": {"constraint": "one handedness only",
                         "absent_in": "the same Tile(1,1) with the mirrored tile allowed (control A)",
                         "observed_form": "a floor that repeats by two shifts, one neighbourhood type", "result": "differs"},
        "scale_index": {"characteristic_scale": "one tile", "across_levels": "tile counts grow by 6.854 (hat) and 7.873 (spectre) a step"},
        "independent_recurrence": [], "status": "tested",
        "note": "record made for a test of the validator, not proposed for the shapes folder",
        "provenance": {"concept": "PUBLIC", "record": "MODEL", "note": "arXiv:2303.10798 and arXiv:2305.17743"}}


def rosetta_part(path, floors):
    sys.path.insert(0, str(Path(path) / "src"))
    from rosetta_shape_core import scope, shape_read
    rec = hat_record()
    bare = {k: v for k, v in rec.items() if k != "removal_test"}
    out = {"shape_read": {"record": rec, "errors": shape_read.validate_read(rec), "class": shape_read.classify(rec),
                          "class_without_removal_test": shape_read.classify(bare),
                          "class_of_shapes_folder": dict(Counter(x["read_class"] for x in shape_read.classify_shapes_dir()))}}
    env = dict(PYTHONPATH=str(Path(path) / "src"), PATH="/usr/bin:/bin:/usr/local/bin")
    r = subprocess.run([sys.executable, "-m", "rosetta_shape_core.rosetta", "--forcing", "STRAIN", "--dominant", "STRAIN", "--json"],
                       capture_output=True, text=True, cwd=path, env=env)
    ms = json.loads(r.stdout)["matches"]
    out["operator"] = {"forcing": ["STRAIN"], "matches": [{"entry": m["entry_key"], "licensing": m["licensing"], "shape_token": m["shape_token"]} for m in ms]}
    seam = {}
    for nm, f in floors.items():
        i = f.disc(3.0)[0]
        p = [f.pos[k] for k in f.polys[i]]
        seam[nm] = sum(abs(a - b) for a, b in zip(p, p[1:] + p[:1])) / 2
    out["seam_length_per_area"] = seam
    O = scope.Observation
    out["scope"] = {}
    for nm in ("hat", "spectre"):
        obs = [O(shape_token=nm.upper(), prop="tiles_plane", holds=True, condition="finite patch, exact"),
               O(shape_token=nm.upper(), prop="minimal_boundary_per_area", holds=False, condition="against the hexagon"),
               O(shape_token=nm.upper(), prop="no_repeat", holds=True, condition="shifts inside a finite patch"),
               O(shape_token=nm.upper(), prop="no_repeat", holds=None, condition="whole plane: proof in the paper, not run here")]
        if nm == "spectre":
            obs.append(O(shape_token="SPECTRE", prop="no_repeat", holds=False, condition="mirrored tile allowed"))
        v = scope.classify(obs)
        out["scope"][nm] = {"status": getattr(v, "status", str(v)), "reading": getattr(v, "reading", "")}
    return out


# ---------------------------------------------------------------- main

def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--bridge", required=True)
    ap.add_argument("--rosetta", required=True)
    ap.add_argument("--small", action="store_true")
    a = ap.parse_args(argv)
    t0 = time.time()
    sys.path.insert(0, str(Path(a.bridge)))
    sys.path.insert(0, str(Path(a.bridge) / "GEIS"))
    import gies_codec
    import gies_core
    from bridges.electric_encoder import ElectricBridgeEncoder
    from bridges.gravity_encoder import GravityBridgeEncoder
    from bridges.light_encoder import LightBridgeEncoder
    from bridges.pressure_encoder import PressureBridgeEncoder
    from bridges.sound_encoder import SoundBridgeEncoder
    from bridges.wave_encoder import WaveBridgeEncoder
    hats = M.address_hats(M.hat_patch(3 if a.small else 4))
    specs = M.spectre_patch(4)
    battery = json.loads((ROOT / "runs" / "monotile_battery_seed0.json").read_text())["outputs"]
    out = {"commits": {"bridge": head(a.bridge), "rosetta": head(a.rosetta)}}
    out["B1"] = b1(gies_core, {"hat": hats, "spectre": specs})
    ring = out["B1"]["corner_ring"]
    out["B2"] = b2(gies_codec, hats, ring, specs)
    floors = {"hat": T.from_addresses("hat", hats, 1.0, T.S3), "spectre": T.from_addresses("spectre", specs, 1.0, 1.0),
              "spectre_shape_periodic": T.periodic_spectre_floor(T.periodic_spectre_cell(), 16), "hexagon": T.hexagon_floor(16)}
    out["B3"] = b3(gies_codec, hats, ring, floors["hexagon"])
    try:
        from Engine.symmetry_detector import SymmetryDetector
        out["B4"] = b4(SymmetryDetector(), floors, 4.0 if a.small else 6.0)
    except ImportError as e:
        out["B4"] = {"not_run": f"numpy is needed by the detector: {e}"}
    out["B5"] = b5({"sound": SoundBridgeEncoder, "wave": WaveBridgeEncoder, "pressure": PressureBridgeEncoder,
                    "electric": ElectricBridgeEncoder, "light": LightBridgeEncoder, "gravity": GravityBridgeEncoder}, battery, floors)
    out["rosetta"] = rosetta_part(a.rosetta, floors)
    out["not_applicable"] = {
        "chemical, biomachine, community, coop, cyclic, consciousness, emotion": "a floor of tiles supplies no quantity they take",
        "thermal": "takes temperatures; none is set", "light, left or right bit": "set to one constant: a scalar run cannot know it",
        "magnetic": "geometric mode takes field lines in tesla, which no run here makes; magnonic mode takes a material name and no shape, so it cannot tell one floor from another"}
    v = {}
    x = out["B1"]
    v["B1"] = {"hat": "HOLDS" if x["hat"]["fit"] else "BREAKS", "spectre": "HOLDS" if x["spectre"]["fit"] else "BREAKS"}
    v["B2"] = {"hat": "HOLDS" if out["B2"]["rotation_handedness_kind_recovered"] else "BREAKS", "spectre": "BREAKS"}
    y = out["B3"]
    v["B3"] = {"hat": "HOLDS" if y["bytes_per_tile_hexagon"] < y["bytes_per_tile_rows"] < y["bytes_per_tile_shuffled"]["min"] else "BREAKS",
               "spectre": "NOT_APPLICABLE"}
    if "not_run" in out["B4"]:
        v["B4"] = {"hat": "NOT_RUN", "spectre": "NOT_RUN"}
    else:
        v["B4"] = {nm: "HOLDS" if out["B4"]["hexagon"]["in_plane"] and not out["B4"][nm]["in_plane"] else "BREAKS" for nm in ("hat", "spectre")}
    d = out["B5"]["differs_from_hexagon"]
    v["B5"] = {nm: "HOLDS" if d[nm]["sound"] != 0 and d[nm]["pressure"] == 0 and d[nm]["electric"] == 0 else "BREAKS" for nm in ("hat", "spectre")}
    r = out["rosetta"]
    v["shape_read"] = "HOLDS" if not r["shape_read"]["errors"] and r["shape_read"]["class"] == "shape_entry" else "BREAKS"
    v["operator"] = "HOLDS" if any(m["licensing"].startswith("SHARED_") for m in r["operator"]["matches"]) else "BREAKS"
    out["verdicts"] = v
    p = emlib.write_run("monotile_bridge" + ("_small" if a.small else ""), 0,
                        {"prereg": "docs/prereg/prereg_monotile_2026-12-29.json"}, out, None, None, None, None, strict_json=True)
    print(p, round(time.time() - t0, 1), "s")
    return out


if __name__ == "__main__":
    main()

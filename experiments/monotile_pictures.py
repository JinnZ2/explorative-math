"""monotile_pictures -- the two floors, and the same tiles seen in the hidden plane. CC0. Co-authored.

    python3 experiments/monotile_pictures.py [--out DIR]      (SVG text, stdlib only, about 5 s)

Left picture of a pair: a finite floor, drawn from exact addresses, one colour per direction, the
reflected (hat) or odd-turned (spectre) tiles dark. Right picture: one dot per dark tile of a larger
floor, placed by the other half of its 4D address. A floor that spreads without end lands in one
small bounded shape there; each colour is one direction of tile.
"""
import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "experiments"))
import monotile_lift as L                 # noqa: E402
from exact import monotile as M           # noqa: E402
from toolkit import tilings as T          # noqa: E402

PALE = ["#f3c6a5", "#f7e1a0", "#c9e4b4", "#b5dfe0", "#bccdf0", "#e0c3ea"]
DEEP = ["#c8501e", "#b58a00", "#3f8f2f", "#13868b", "#2f57b8", "#8a3fa6"]


def frame(points, scale, pad=10):
    x0, x1 = min(p.real for p in points), max(p.real for p in points)
    y0, y1 = min(p.imag for p in points), max(p.imag for p in points)

    def put(p):
        return f"{(p.real - x0) * scale + pad:.1f},{(y1 - p.imag) * scale + pad:.1f}"
    w, h = (x1 - x0) * scale + 2 * pad, (y1 - y0) * scale + 2 * pad
    top = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w:.0f}" height="{h:.0f}" viewBox="0 0 {w:.0f} {h:.0f}">'
           f'<rect width="100%" height="100%" fill="#ffffff"/>')
    return top, put


def floor_svg(tiles, b, dark, scale):
    shapes = [[T.at(p, 1.0, b) for p in M.ccw(t)] for t in tiles]
    top, put = frame([p for s in shapes for p in s], scale)
    o = [top]
    for t, s in zip(tiles, shapes):
        fill = "#2b2b33" if dark(t) else PALE[t["rot"] // 2 % 6]
        o.append(f'<polygon points="{" ".join(put(p) for p in s)}" fill="{fill}" stroke="#444" stroke-width="0.6"/>')
    return "\n".join(o) + "\n</svg>\n"


def hidden_svg(tiles, c, dark, scale):
    dots = [(L.star(t["addr"][0], c), t["rot"] // 2 % 6) for t in tiles if dark(t)]
    top, put = frame([p for p, _ in dots], scale)
    o = [top]
    for p, r in dots:
        x, y = put(p).split(",")
        o.append(f'<circle cx="{x}" cy="{y}" r="1.6" fill="{DEEP[r]}"/>')
    return "\n".join(o) + "\n</svg>\n", len(dots)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(ROOT / "docs" / "monotile_images"))
    a = ap.parse_args(argv)
    d = Path(a.out)
    d.mkdir(parents=True, exist_ok=True)

    def hat_dark(t):
        return t["flip"]

    def spec_dark(t):
        return t["label"] == "Gamma2"
    (d / "hat_floor.svg").write_text(floor_svg(M.address_hats(M.hat_patch(2)), T.S3, hat_dark, 11))
    (d / "spectre_floor.svg").write_text(floor_svg(M.spectre_patch(3), 1.0, spec_dark, 8))
    n = {}
    s, n["hat"] = hidden_svg(M.address_hats(M.hat_patch(4)), L.cw_hat(1), hat_dark, 80)
    (d / "hat_hidden.svg").write_text(s)
    # an odd number of steps leaves the spectre floor mirrored, so its ratio is mirrored too
    s, n["spectre"] = hidden_svg(M.spectre_patch(5), -L.cw_spectre(1).conjugate(), spec_dark, 80)
    (d / "spectre_hidden.svg").write_text(s)
    print(d, n)
    return n


if __name__ == "__main__":
    main()

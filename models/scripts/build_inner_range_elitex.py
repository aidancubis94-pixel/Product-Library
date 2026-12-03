"""Inner Range EliteX LCD keypad (IR-995400), surface mount.

Source: spec-sheets/security/inner-range-EliteX-995400_datasheet.pdf
  * Housing 152 H x 90 W x 18 D mm; backlit LCD over a 4 x 5 key matrix, LED strip at top
Wall at Y = 0, faces -Y.

Usage: python build_inner_range_elitex.py [--render]
"""
DEFAULT_FINISH = "silver"
import argparse
import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from common import *  # noqa

ap = argparse.ArgumentParser()
ap.add_argument("--finish", default=DEFAULT_FINISH)
ap.add_argument("--render", action="store_true", help="also render studio images (default: model only)")
ap.add_argument("--samples", type=int, default=128)
args = ap.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:])
reset_scene()
vis = collection("Inner Range EliteX")
hid = collection("Inner Range EliteX - concealed")
H, W, D = 152 * MM, 90 * MM, 18 * MM
case = material("EliteX case (silver)", srgb("#C9CACC"), roughness=0.32, metallic=0.6)
face = material("EliteX fascia (grey)", srgb("#D9DADC"), roughness=0.4)
key_m = material("EliteX keys (white)", srgb("#EDEDEB"), roughness=0.45)
fkey = material("EliteX function keys (blue)", srgb("#4E8FBF"), roughness=0.45)
lcd = material("EliteX LCD (lit blue)", srgb("#163A5E"), emission=(0.2, 0.45, 0.8), emission_strength=1.5, roughness=0.1)
body = rounded_box("Housing", W, H, D, r=8 * MM, center=(0, -D / 2, 0), edge_bevel=4 * MM, bevel_segments=6)
link(assign(body, case), vis)
fas = rounded_box("Fascia", W - 10 * MM, H - 12 * MM, 0.6 * MM, r=5 * MM, center=(0, -D - 0.1 * MM, 0))
link(assign(fas, face), vis)
scr = rounded_box("LCD", 62 * MM, 20 * MM, 0.4 * MM, r=1.5 * MM, center=(0, -D - 0.5 * MM, H / 2 - 30 * MM))
link(assign(scr, lcd), vis)
objs = [body, fas, scr]
for i in range(6):
    led = cylinder(f"LED {i}", 1.2 * MM, 0.4 * MM, center=((i - 2.5) * 9 * MM, -D - 0.5 * MM, H / 2 - 12 * MM),
                   axis='Y', verts=16)
    link(assign(led, material("LED (red)" if i < 2 else "LED (green)", srgb("#E03030" if i < 2 else "#30C050"),
                              emission=(1, .2, .2) if i < 2 else (.2, 1, .3), emission_strength=5)), vis)
    objs.append(led)
for r in range(5):
    for c in range(4):
        x = (c - 1.5) * 16 * MM
        z = H / 2 - 56 * MM - r * 14 * MM
        k = rounded_box(f"Key r{r}c{c}", 12.5 * MM, 9.5 * MM, 1.4 * MM, r=2 * MM, center=(x, -D - 0.9 * MM, z),
                        edge_bevel=0.5 * MM)
        link(assign(k, fkey if c == 0 else key_m), vis); objs.append(k)
finish("inner-range-elitex-keypad", "security", vis, hid, objs, [], "IR-995400", no_render=not args.render,
       samples=args.samples, size_hint=0.2)

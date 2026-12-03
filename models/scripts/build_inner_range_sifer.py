"""Inner Range SIFER keypad / smart card reader (IR-994725), black.

Source: spec-sheets/security/inner-range-SIFER-keypad-994725_datasheet.pdf
  * 106 H x 64 W x 18 D mm; 12-key backlit silicone keypad, keys 12.3 x 9 mm; reader zone above
Wall at Y = 0, faces -Y.

Usage: python build_inner_range_sifer.py [--render]
"""
DEFAULT_FINISH = "black"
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
vis = collection("Inner Range SIFER keypad")
hid = collection("Inner Range SIFER keypad - concealed")
H, W, D = 106 * MM, 64 * MM, 18 * MM
case = material("SIFER case (black gloss)", srgb("#121214"), roughness=0.12, coat=0.7)
key_m = material("SIFER keys (black silicone)", srgb("#1C1C1E"), roughness=0.55)
glyph = material("Key backlight (white)", srgb("#DDE6FF"), emission=(0.85, 0.9, 1.0), emission_strength=6)
blue = material("Status bar (blue)", srgb("#3C7BFF"), emission=(0.25, 0.5, 1.0), emission_strength=12)
body = rounded_box("Body", W, H, D, r=9 * MM, center=(0, -D / 2, 0), edge_bevel=5 * MM, bevel_segments=6)
link(assign(body, case), vis)
objs = [body]
bar = rounded_box("Status light bar", 22 * MM, 1.6 * MM, 0.3 * MM, r=0.8 * MM, center=(0, -D - 0.05 * MM, H / 2 - 14 * MM))
link(assign(bar, blue), vis); objs.append(bar)
for r in range(4):
    for c in range(3):
        x = (c - 1) * 15 * MM
        z = -6 * MM - r * 11.5 * MM
        k = rounded_box(f"Key r{r}c{c}", 12.3 * MM, 9 * MM, 1.2 * MM, r=2 * MM, center=(x, -D - 0.3 * MM, z),
                        edge_bevel=0.5 * MM)
        link(assign(k, key_m), vis); objs.append(k)
        dot = rounded_box(f"Key glyph r{r}c{c}", 2.2 * MM, 3.0 * MM, 0.1 * MM, r=0.6 * MM, center=(x, -D - 0.95 * MM, z))
        link(assign(dot, glyph), vis); objs.append(dot)
plate = rounded_box("Mounting plate", 60.2 * MM, 102.7 * MM, 2 * MM, r=8 * MM, center=(0, -1 * MM, 0))
link(assign(plate, material("Plate (black)", srgb("#151515"), 0.6)), hid)
finish("inner-range-sifer-keypad", "security", vis, hid, objs, [plate], "IR-994725", no_render=not args.render,
       samples=args.samples, size_hint=0.15)

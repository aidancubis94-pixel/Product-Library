"""Bosch Blue Line Gen2 PIR motion detector (ISC-BPR2-W12 / -WP12 pet immune), white.

Source: spec-sheets/security/bosch-blue-line-gen2-ISC-BPR2-WP12_datasheet.pdf
  * 105 H x 61 W x 44 D mm; mounting height 2.2 to 2.75 m; corner or flat-wall mount
  * Curved front with a Fresnel window in the lower half and the blue Blue Line arc LED
Wall at Y = 0, faces -Y.

Usage: python build_bosch_blue_line_gen2.py [--render]
"""
DEFAULT_FINISH = "white"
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
vis = collection("Bosch Blue Line Gen2")
hid = collection("Bosch Blue Line Gen2 - concealed")
H, W, D = 105 * MM, 61 * MM, 44 * MM
white = material("Bosch housing (white)", srgb("#F1F1EE"), roughness=0.4)
win = material("Fresnel window (milky)", srgb("#E4E5E3"), roughness=0.35)
blue = material("Blue Line LED arc", srgb("#2F6FE0"), emission=(0.15, 0.4, 1.0), emission_strength=4, roughness=0.2)
base = rounded_box("Base", W, H, 14 * MM, r=6 * MM, center=(0, -7 * MM, 0), edge_bevel=2 * MM)
link(assign(base, white), vis)
# cover: rounded box with a domed front, deepest at the window
cover = rounded_box("Cover", W - 1 * MM, H - 1 * MM, D - 14 * MM, r=7 * MM, center=(0, -14 * MM - (D - 14 * MM) / 2, 0),
                    edge_bevel=9 * MM, bevel_segments=8)
link(assign(cover, white), vis)
wnd = rounded_box("Fresnel window", 40 * MM, 40 * MM, 0.6 * MM, r=6 * MM, center=(0, -D - 0.05 * MM, -12 * MM))
link(assign(wnd, win), vis)
arc = cylinder("LED arc", 32 * MM, 1.0 * MM, center=(0, -D - 0.1 * MM, 2 * MM), axis='Y', verts=96)
arc_cut = cylinder("cut", 30.6 * MM, 3 * MM, center=(0, -D - 0.1 * MM, 2 * MM), axis='Y', verts=96)
boolean(arc, arc_cut)
boolean(arc, rounded_box("cut lower", 80 * MM, 60 * MM, 5 * MM, center=(0, -D, 2 * MM - 30 * MM + 25 * MM)))
boolean(arc, rounded_box("cut sides", 80 * MM, 80 * MM, 5 * MM, center=(0, -D, -40 * MM)))
arc.location.z -= 0 * MM
link(assign(arc, blue), vis)
finish("bosch-blue-line-gen2", "security", vis, hid, [base, cover, wnd, arc], [], "Bosch Blue Line Gen2",
       no_render=not args.render, samples=args.samples, size_hint=0.18)

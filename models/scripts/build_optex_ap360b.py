"""Optex AP-360B ceiling-mount 360 degree PIR (recessed), white.

Source: spec-sheets/lighting/optex-AP-360B_manual.pdf
  * ø52 x 42.5 mm overall without the switch-box mount (manual p10, "Dimensions")
  * ø45 mm ceiling cut-out; held by retaining springs (manual p5)
  * Visible: white flange ring with a faceted (multi-segment) Fresnel dome; the body sits above the ceiling.
Ceiling at Z = 0, faces -Z.

Usage: python build_optex_ap360b.py [--render]
"""
import argparse
import math
import os
import sys


sys.path.insert(0, os.path.dirname(__file__))
from common import *  # noqa

ap = argparse.ArgumentParser()
ap.add_argument("--render", action="store_true", help="also render studio images (default: model only)")
ap.add_argument("--samples", type=int, default=128)
args = ap.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:])

reset_scene()
vis = collection("Optex AP-360B")
hid = collection("Optex AP-360B - concealed")

white = material("Optex housing (white)", srgb("#F2F2EF"), roughness=0.45)
lens_mat = material("Fresnel lens (milky white)", srgb("#ECECEA"), roughness=0.3, coat=0.4)
dark = material("Lens seat", srgb("#D4D4D1"), roughness=0.6)
led = material("Walk-test LED", srgb("#FF3B2F"), roughness=0.3, emission=(1.0, 0.2, 0.15), emission_strength=0.0)

TOTAL = 42.5 * MM
FL_R, FL_T = 52 / 2 * MM, 3.0 * MM          # flange ring, proud of the ceiling
DOME_R, DOME_H = 17.5 * MM, 8.5 * MM        # faceted lens dome below the flange

# flange: ring with a soft outer edge, lens seat recess in the middle
flange = cylinder("Trim flange", FL_R, FL_T, center=(0, 0, -FL_T / 2), verts=128, edge_bevel=1.2 * MM,
                  bevel_segments=4)
boolean(flange, cylinder("cut seat", DOME_R + 0.6 * MM, FL_T * 3, center=(0, 0, -FL_T / 2), verts=96))
link(assign(flange, white), vis)
seat = cylinder("Lens seat", DOME_R + 0.7 * MM, 0.6 * MM, center=(0, 0, -FL_T + 0.9 * MM), verts=96)
link(assign(seat, dark), vis)

# faceted dome: 12 segments around x 4 rings, flat shaded so the Fresnel facets read
dome_obj = dome("Fresnel lens dome", DOME_R, DOME_H, center=(0, 0, -FL_T + 0.6 * MM), direction=-1,
                segments=12, rings=4)
for p in dome_obj.data.polygons:
    p.use_smooth = False
for m in list(dome_obj.modifiers):
    dome_obj.modifiers.remove(m)
link(assign(dome_obj, lens_mat), vis)

led_o = cylinder("Walk-test LED window", 1.2 * MM, 0.3 * MM, center=(FL_R - 6 * MM, 0, -FL_T - 0.05 * MM), verts=24)
link(assign(led_o, led), vis)

# concealed body above the ceiling: ø44 to make up the 42.5 mm overall height, plus retaining springs
BODY_H = TOTAL - FL_T - DOME_H
body = cylinder("Detector body", 44 / 2 * MM, BODY_H, center=(0, 0, BODY_H / 2), verts=96)
link(assign(body, white), hid)
springs = []
for s in (1, -1):
    sp = rounded_box(f"Retaining spring {'A' if s > 0 else 'B'}", 2 * MM, 8 * MM, 20 * MM,
                     center=(s * 23 * MM, 0, 12 * MM), axis='Y')
    link(assign(sp, material("Spring steel", srgb("#B8BABD"), 0.35, metallic=1.0)), hid)
    springs.append(sp)

finish("optex-ap-360b", "lighting", vis, hid, [flange, seat, dome_obj, led_o], [body] + springs, "AP-360B",
       mount='ceiling', no_render=not args.render, samples=args.samples, size_hint=0.09)

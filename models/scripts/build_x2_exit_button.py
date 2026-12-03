"""X2 dome exit button (X2-EXIT-011), stainless steel plate.

Source: schedule data (no manufacturer sheet in spec-sheets/): plate 115 H x 40 W mm, dome button,
"PRESS TO EXIT" engraving. Wall at Y = 0, faces -Y.

Usage: python build_x2_exit_button.py [--render]
"""
DEFAULT_FINISH = "stainless"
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
vis = collection("X2 exit button")
hid = collection("X2 exit button - concealed")
FONT = os.path.join(os.path.dirname(__file__), "fonts", "Inter-SemiBold.otf")
ss = brushed_metal("Stainless steel (brushed)", "#C4C5C7", roughness=0.28, direction='Z')
H, W, T = 115 * MM, 40 * MM, 2 * MM
plate = rounded_box("Plate", W, H, T, r=2 * MM, center=(0, -T / 2, 0), edge_bevel=0.6 * MM)
link(assign(plate, ss), vis)
ring = cylinder("Button bezel", 9 * MM, 2.5 * MM, center=(0, -T - 1.25 * MM, 0), axis='Y', edge_bevel=0.8 * MM)
link(assign(ring, material("Bezel (chrome)", srgb("#D8D8D8"), roughness=0.1, metallic=1.0)), vis)
btn = dome("Dome button", 7 * MM, 5 * MM, center=(0, -T - 2.5 * MM, 0), direction=1)
btn.rotation_euler = (math.radians(90), 0, 0)
link(assign(btn, material("Dome (green)", srgb("#2E9E4E"), roughness=0.25, coat=0.6)), vis)
engr = material("Engraving (black fill)", srgb("#151515"), roughness=0.5)
objs = [plate, ring, btn]
for txt, z in (("PRESS", 28 * MM), ("TO EXIT", -28 * MM)):
    t = text_mesh(f"Engraving {txt}", txt, 5.2 * MM, (0, -T - 0.02 * MM, z), font_path=FONT)
    link(assign(t, engr), vis); objs.append(t)
for s in (1, -1):
    sc = cylinder("Screw", 2 * MM, 0.6 * MM, center=(0, -T - 0.3 * MM, s * 48 * MM), axis='Y', verts=24)
    link(assign(sc, ss), vis); objs.append(sc)
box = rounded_box("Mechanism (in-wall)", 30 * MM, 75 * MM, 25 * MM, center=(0, 12.5 * MM, 0))
link(assign(box, material("Mechanism", srgb("#303030"), 0.6)), hid)
finish("x2-exit-button", "security", vis, hid, objs, [box], "X2-EXIT-011", no_render=not args.render,
       samples=args.samples, size_hint=0.15)

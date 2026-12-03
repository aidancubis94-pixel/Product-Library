"""Triad OD26 outdoor speaker on its bracket (30260-1), white or black.

Source: spec-sheets/audio-visual/triad-OD25-OD26_datasheet.pdf
  * OD26: 317 H x 224 W x 237 D mm on the bracket (12 1/2 x 8 13/16 x 9 15/16 in); IP66
  * Cabinet with a barrel-curved perforated front grille, U-bracket to the wall
Wall at Y = 0, faces -Y.

Usage: python build_triad_od26.py [--finish white|black] [--render]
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
hexc = {"white": "#EEEEEB", "black": "#1C1C1D"}[args.finish]
vis = collection("Triad OD26")
hid = collection("Triad OD26 - concealed")
cab_m = material(f"OD26 cabinet ({args.finish})", srgb(hexc), roughness=0.45)
gr_m = perforated(f"OD26 grille ({args.finish})", hexc, scale=1500.0, roughness=0.55)
H, W, D = 317 * MM, 224 * MM, 237 * MM
CD = 185 * MM  # cabinet depth; bracket takes the rest
cab = rounded_box("Cabinet", W - 6 * MM, H, CD - 12 * MM, r=18 * MM, center=(0, -(D - CD) - (CD - 12 * MM) / 2 - 12 * MM + 0.0, 0),
                  edge_bevel=6 * MM, bevel_segments=4)
cab.location.y = -D + 12 * MM + (CD - 12 * MM) / 2
link(assign(cab, cab_m), vis)
# barrel-curved grille: a vertical cylinder slice across the front
gr = cylinder("Front grille", 240 * MM, H - 4 * MM, center=(0, -D + 240 * MM, 0), verts=180)
cut = rounded_box("cut", 2, 2, 2, center=(0, -D + 12 * MM + 1, 0))
boolean(gr, cut)
cut2 = rounded_box("cut sides", W + 2 * MM, 1, 1, center=(0, 0, 0))
for s in (1, -1):
    c = rounded_box("cut side", 1, 1, 1, center=(s * (W / 2 + 0.5), -D, 0))
    boolean(gr, c)
bpy.data.objects.remove(cut2, do_unlink=True)
link(assign(gr, gr_m), vis)
badge = rounded_box("Triad badge", 22 * MM, 5 * MM, 1 * MM, r=1 * MM, center=(0, -D - 0.4 * MM, -H / 2 + 22 * MM))
link(assign(badge, material("Badge (chrome)", srgb("#C8C8C8"), roughness=0.15, metallic=1.0)), vis)
# bracket: wall plate + U arms to the cabinet sides
br_m = material(f"OD26 bracket ({args.finish})", srgb(hexc), roughness=0.5)
plate = rounded_box("Bracket wall plate", 70 * MM, 150 * MM, 6 * MM, r=6 * MM, center=(0, -3 * MM, 0), edge_bevel=1.5 * MM)
arm = rounded_box("Bracket arm", 40 * MM, 110 * MM, D - CD + 30 * MM, r=6 * MM, center=(0, -(D - CD + 30 * MM) / 2 - 3 * MM, 0),
                  edge_bevel=2 * MM)
for o in (plate, arm):
    link(assign(o, br_m), vis)
knob = cylinder("Pivot knobs", 9 * MM, W - 8 * MM, center=(0, -D + CD / 2 + 10 * MM, 0), axis='X', edge_bevel=1.5 * MM)
link(assign(knob, br_m), vis)
finish("triad-od26", "audio-visual", vis, hid, [cab, gr, badge, plate, arm, knob], [], "Triad OD26",
       variant=args.finish, no_render=not args.render, samples=args.samples, size_hint=0.5)

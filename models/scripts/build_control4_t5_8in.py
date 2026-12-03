"""Control4 T5 Series 8" in-wall touchscreen (C4-T5IW8-WH / -MB).

Source: spec-sheets/touchscreens-intercom/control4-T5-8in-in-wall_dimensions.pdf and _specsheet.pdf
  * Face 211.2 W x 146.6 H mm; 14.7 mm proud of the wall; 24 mm overall depth (body behind the wall)
  * 8" 16:10 display (1280 x 800 class, ~172 x 108 mm active area)
  * Finishes: WH (white gloss trim), MB (Midnight Black matte trim); magnetic trim rings
Screen image: models/scripts/screens/touchscreen-home.png (generic, not the Control4 UI).
Wall at Y = 0, faces -Y.

Usage: python build_control4_t5_8in.py [--finish WH|MB] [--render]
"""
DEFAULT_FINISH = "WH"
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
vis = collection("Control4 T5 8in")
hid = collection("Control4 T5 8in - concealed")
trim_hex, trim_rough, coat = {"WH": ("#F2F2F0", 0.12, 0.8), "MB": ("#151515", 0.55, 0.0)}[args.finish]
trim = material(f"T5 trim ({args.finish})", srgb(trim_hex), roughness=trim_rough, coat=coat)
glass = material("T5 cover glass", srgb("#050507"), roughness=0.03, coat=1.0)
screen = image_material("T5 screen (lit)", os.path.join(os.path.dirname(__file__), "screens", "touchscreen-home.png"),
                        emission_strength=1.4, roughness=0.05, coat=1.0)
body_mat = material("T5 body (black)", srgb("#1A1A1A"), roughness=0.6)

W, H, P = 211.2 * MM, 146.6 * MM, 14.7 * MM
ring = rounded_box("Trim ring", W, H, P - 1.2 * MM, r=3.5 * MM, center=(0, -(P - 1.2 * MM) / 2, 0),
                   edge_bevel=1.6 * MM, bevel_segments=5)
link(assign(ring, trim), vis)
gl = rounded_box("Cover glass", W - 13 * MM, H - 13 * MM, 1.2 * MM, r=1.5 * MM, center=(0, -P + 0.6 * MM, 0),
                 edge_bevel=0.3 * MM)
link(assign(gl, glass), vis)
scr = rounded_box("Display", 172.3 * MM, 107.7 * MM, 0.1 * MM, center=(0, -P - 0.02 * MM, 0))
planar_uv(scr)
link(assign(scr, screen), vis)
cam = cylinder("Proximity sensor", 1.2 * MM, 0.1 * MM, center=(0, -P - 0.03 * MM, H / 2 - 9.5 * MM), axis='Y', verts=24)
link(assign(cam, material("Sensor window", srgb("#202024"), roughness=0.1)), vis)
body = rounded_box("Body (in-wall)", 190 * MM, 125 * MM, 9.3 * MM, r=3 * MM, center=(0, 4.65 * MM, 0))
link(assign(body, body_mat), hid)
finish("control4-t5-8in-in-wall", "touchscreens-intercom", vis, hid, [ring, gl, scr, cam], [body],
       "C4-T5IW8", variant=args.finish, no_render=not args.render, samples=args.samples, size_hint=0.3)

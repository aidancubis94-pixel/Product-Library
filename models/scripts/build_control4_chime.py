"""Control4 Chime Video Doorbell, PoE (C4-VDB-E-BL / -SN) on its junction box (C4-VDB-JBOX).

Source: spec-sheets/touchscreens-intercom/control4-chime-video-doorbell_datasheet.pdf
  * 130 H x 40 W x 28 D mm; camera behind a black glass upper panel, round call button below
Wall at Y = 0, faces -Y.

Usage: python build_control4_chime.py [--finish BL|SN] [--render]
"""
DEFAULT_FINISH = "BL"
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
vis = collection("Control4 Chime")
hid = collection("Control4 Chime - concealed")
body_m = material("Chime body (black)", srgb("#2A2A2C"), roughness=0.45) if args.finish == "BL" else     brushed_metal("Chime body (satin nickel)", "#BDB8AE", roughness=0.3, direction='Z')
glass = material("Chime glass (black)", srgb("#050506"), roughness=0.03, coat=1.0)
H, W, D = 130 * MM, 40 * MM, 28 * MM
body = rounded_box("Body", W, H, D, r=3 * MM, center=(0, -D / 2, 0), edge_bevel=1.2 * MM, bevel_segments=4)
link(assign(body, body_m), vis)
gl = rounded_box("Upper glass", W - 1.2 * MM, 58 * MM, 0.8 * MM, r=2.5 * MM, center=(0, -D - 0.2 * MM, H / 2 - 30 * MM),
                 edge_bevel=0.3 * MM)
link(assign(gl, glass), vis)
lens_ring = cylinder("Lens ring", 8 * MM, 0.4 * MM, center=(0, -D - 0.6 * MM, H / 2 - 24 * MM), axis='Y', verts=64)
link(assign(lens_ring, material("Lens ring (dark grey)", srgb("#2C2C30"), roughness=0.2, metallic=0.6)), vis)
lens = cylinder("Lens", 3.5 * MM, 0.5 * MM, center=(0, -D - 0.8 * MM, H / 2 - 24 * MM), axis='Y', verts=48)
link(assign(lens, material("Lens glass", srgb("#0E1216"), roughness=0.02, coat=1.0)), vis)
btn_ring = cylinder("Button ring", 12 * MM, 1.0 * MM, center=(0, -D - 0.3 * MM, -H / 2 + 28 * MM), axis='Y', verts=64,
                    edge_bevel=0.4 * MM)
link(assign(btn_ring, material("Button ring (graphite)", srgb("#3A3A3D"), roughness=0.3, metallic=0.7)), vis)
btn = cylinder("Call button", 10 * MM, 1.4 * MM, center=(0, -D - 0.5 * MM, -H / 2 + 28 * MM), axis='Y', verts=64,
               edge_bevel=0.6 * MM)
link(assign(btn, material("Call button", srgb("#1E1E20"), roughness=0.35)), vis)
logo = cylinder("Status LED", 0.8 * MM, 0.2 * MM, center=(0, -D - 0.25 * MM, -H / 2 + 50 * MM), axis='Y', verts=24)
link(assign(logo, material("LED (white)", srgb("#FFFFFF"), emission=(1, 1, 1), emission_strength=8)), vis)
jbox = rounded_box("Junction box (in-wall)", 46 * MM, 128 * MM, 30 * MM, r=3 * MM, center=(0, 15 * MM, 0))
link(assign(jbox, material("JBOX (black)", srgb("#202020"), roughness=0.7)), hid)
finish("control4-chime-video-doorbell", "touchscreens-intercom", vis, hid, [body, gl, lens_ring, lens, btn_ring, btn, logo],
       [jbox], "C4-VDB-E", variant=args.finish, no_render=not args.render, samples=args.samples, size_hint=0.18)

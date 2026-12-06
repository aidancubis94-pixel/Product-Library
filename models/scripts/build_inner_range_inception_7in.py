"""Inner Range Inception 7" touchscreen keypad (IR-ITS-7W), white, surface mount.

Source: csd.com.au IR-ITS-7x datasheet
  * 192 W x 116 H x 16 D mm; 7" glass touchscreen edge to edge on a white housing
Wall at Y = 0, faces -Y.

Usage: python build_inner_range_inception_7in.py [--finish white|black] [--render]
"""
DEFAULT_FINISH = "white"
import argparse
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
vis = collection("Inner Range Inception 7in")
hid = collection("Inner Range Inception 7in - concealed")
W, H, D = 192 * MM, 116 * MM, 16 * MM
col = "#F2F2F0" if args.finish == "white" else "#1E1E20"
case = material(f"Inception housing ({args.finish})", srgb(col), roughness=0.35)
bezel = material(f"Inception glass border ({args.finish})", srgb(col), roughness=0.04, coat=1.0)
lcd_path = os.path.join(os.path.dirname(__file__), "screens", "inception_home.png")
body = rounded_box("Housing", W, H, D - 1.2 * MM, r=6 * MM, center=(0, -(D - 1.2 * MM) / 2, 0), edge_bevel=3 * MM,
                   bevel_segments=6)
link(assign(body, case), vis)
glass = rounded_box("Cover glass", W - 2 * MM, H - 2 * MM, 1.0 * MM, r=5 * MM, center=(0, -D + 0.6 * MM, 0),
                    edge_bevel=0.4 * MM)
link(assign(glass, bezel), vis)
if os.path.exists(lcd_path):
    scr_m = image_material("Inception screen", lcd_path, emission_strength=0.6, coat=1.0)
else:
    scr_m = material("Inception screen (off)", srgb("#0B0D10"), roughness=0.03, coat=1.0)
scr = rounded_box("Screen", 154 * MM, 87 * MM, 0.3 * MM, r=0.5 * MM, center=(0, -D - 0.05 * MM, 0))
planar_uv(scr, 'Y')
link(assign(scr, scr_m), vis)
plate = rounded_box("Mounting plate", 150 * MM, 90 * MM, 3 * MM, r=3 * MM, center=(0, 1.5 * MM, 0))
link(assign(plate, material("Plate (steel)", srgb("#9A9A9A"), 0.5, metallic=0.8)), hid)
finish("inner-range-inception-7in", "security", vis, hid, [body, glass, scr], [plate], "IR-ITS-7",
       variant=args.finish, no_render=not args.render, samples=args.samples, size_hint=0.25)

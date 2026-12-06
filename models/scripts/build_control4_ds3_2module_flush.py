"""Control4 DS3 door station, 2-module with keypad, flush mount (C4-DS3VK-2KPFM-BL), black.

Source: Control4 DS2 data sheet (2-module flush frame); SnapAV C4-DS3VK-2KPFM-BL listing.
  * Frame approx. 130 W x 257 H x 5 D mm (DS2 2-module flush figure; DS3 to confirm)
  * Upper module: camera, speaker grille, call button. Lower module: 12-key keypad.
Wall at Y = 0, faces -Y.

Usage: python build_control4_ds3_2module_flush.py [--render]
"""
DEFAULT_FINISH = "BL"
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
vis = collection("Control4 DS3 2-module flush")
hid = collection("Control4 DS3 2-module flush - concealed")
W, H, D = 130 * MM, 257 * MM, 5 * MM
frame_m = material("DS3 frame (black)", srgb("#1F1F21"), roughness=0.38, metallic=0.3)
mod_m = material("DS3 module face (black)", srgb("#141416"), roughness=0.3, metallic=0.2)
glass = material("DS3 glass (black)", srgb("#050506"), roughness=0.03, coat=1.0)
key_m = material("DS3 keys (black)", srgb("#2A2A2D"), roughness=0.35, metallic=0.4)
led_m = material("DS3 backlight (white)", srgb("#FFFFFF"), emission=(1, 1, 1), emission_strength=3)
objs = []
frame = rounded_box("Frame", W, H, D, r=4 * MM, center=(0, -D / 2, 0), edge_bevel=1.5 * MM, bevel_segments=4)
link(assign(frame, frame_m), vis); objs.append(frame)
mh = (H - 3 * 6 * MM) / 2
up_z, lo_z = 3 * MM + mh / 2, -3 * MM - mh / 2
for nm, z in (("Upper module", up_z), ("Lower module", lo_z)):
    m = rounded_box(nm, W - 12 * MM, mh, 0.8 * MM, r=2 * MM, center=(0, -D - 0.3 * MM, z), edge_bevel=0.3 * MM)
    link(assign(m, mod_m), vis); objs.append(m)
g = rounded_box("Camera glass", 60 * MM, 42 * MM, 0.5 * MM, r=3 * MM, center=(0, -D - 0.8 * MM, up_z + 30 * MM))
link(assign(g, glass), vis); objs.append(g)
lens = cylinder("Lens", 6 * MM, 0.5 * MM, center=(0, -D - 1.1 * MM, up_z + 32 * MM), axis='Y', verts=48)
link(assign(lens, material("Lens", srgb("#0E1216"), roughness=0.02, coat=1.0)), vis); objs.append(lens)
for i in range(7):
    s = rounded_box(f"Speaker slot {i}", 40 * MM, 1.6 * MM, 0.4 * MM, r=0.8 * MM,
                    center=(0, -D - 0.75 * MM, up_z - 4 * MM - i * 4 * MM))
    link(assign(s, material("Slot (black)", srgb("#050505"), 0.8)), vis); objs.append(s)
btn = cylinder("Call button", 11 * MM, 1.2 * MM, center=(0, -D - 1.2 * MM, up_z - 44 * MM), axis='Y', verts=64,
               edge_bevel=0.4 * MM)
link(assign(btn, key_m), vis); objs.append(btn)
ring = cylinder("Call ring", 12.5 * MM, 0.3 * MM, center=(0, -D - 0.75 * MM, up_z - 44 * MM), axis='Y', verts=64)
link(assign(ring, led_m), vis); objs.append(ring)
for r in range(4):
    for c in range(3):
        k = rounded_box(f"Key r{r}c{c}", 22 * MM, 18 * MM, 1.2 * MM, r=2.5 * MM,
                        center=((c - 1) * 30 * MM, -D - 1.1 * MM, lo_z + 36 * MM - r * 24 * MM), edge_bevel=0.5 * MM)
        link(assign(k, key_m), vis); objs.append(k)
box = rounded_box("Flush back box", W - 10 * MM, H - 10 * MM, 45 * MM, r=3 * MM, center=(0, 22.5 * MM, 0))
link(assign(box, material("Back box (galv)", srgb("#9A9A9A"), 0.5, metallic=0.8)), hid)
finish("control4-ds3-2module-flush", "touchscreens-intercom", vis, hid, objs, [box], "C4-DS3VK-2KPFM",
       variant=args.finish, no_render=not args.render, samples=args.samples, size_hint=0.35)

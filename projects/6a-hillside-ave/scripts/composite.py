"""Composite a rendered product layer onto its plate; write the room scene and a close-up for checking.

Usage: python3 composite.py <scene> [--ring u,v,r] [--crop-aspect 1.706]
"""
import argparse
import os

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
ap = argparse.ArgumentParser()
ap.add_argument("scene")
ap.add_argument("--plate", required=True)
ap.add_argument("--ring", action="append", default=[], help="u,v,r gold ring in plate pixels")
ap.add_argument("--aspect", type=float, default=1008 / 591)
ap.add_argument("--zoom", default=None, help="u,v,half-size for the check crop")
a = ap.parse_args()

plate = Image.open(os.path.join(HERE, "..", "plates", a.plate)).convert("RGBA")
layer = Image.open(os.path.join(HERE, "..", "layers", f"{a.scene}_layer.png")).convert("RGBA")
out = Image.alpha_composite(plate, layer)
d = ImageDraw.Draw(out)
for r in a.ring:
    u, v, rad = (float(x) for x in r.split(","))
    d.ellipse([u - rad, v - rad, u + rad, v + rad], outline=(190, 158, 110, 240), width=6)
out = out.convert("RGB")
# crop to the schedule's placeholder aspect, centred
W, H = out.size
if W / H > a.aspect:
    nw = int(H * a.aspect); x0 = (W - nw) // 2
    out_c = out.crop((x0, 0, x0 + nw, H))
else:
    nh = int(W / a.aspect); y0 = (H - nh) // 2
    out_c = out.crop((0, y0, W, y0 + nh))
os.makedirs(os.path.join(HERE, "..", "scenes"), exist_ok=True)
out_c.save(os.path.join(HERE, "..", "scenes", f"{a.scene}.jpg"), quality=92)
if a.zoom:
    u, v, s = (int(float(x)) for x in a.zoom.split(","))
    z = out.crop((u - s, v - s, u + s, v + s)).resize((700, 700), Image.LANCZOS)
    z.save(os.path.join(HERE, "..", "layers", f"{a.scene}_zoom.jpg"), quality=90)
print("ok", out_c.size)

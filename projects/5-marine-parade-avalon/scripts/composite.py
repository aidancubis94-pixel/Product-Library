"""Composite a rendered product layer onto its plate, crop in on the products, write the room scene.

The layer is rendered at a multiple of the plate's resolution (place_products.py `scale`); the plate is
upscaled to match (from plates/up/<plate> when a Higgsfield upscale exists, else Lanczos), so a close crop
stays sharp.

Usage: python3 composite.py <scene> --plate p1.jpg --crop u,v,w [--aspect 1.708] [--width 3000]
         --crop: centre (u, v) and width w of the crop, in plate pixels; height = w / aspect
"""
import argparse
import os

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ap = argparse.ArgumentParser()
ap.add_argument("scene")
ap.add_argument("--plate", required=True)
ap.add_argument("--crop", default=None)
ap.add_argument("--aspect", type=float, default=726.0 / 425.2)
ap.add_argument("--width", type=int, default=3000, help="output width in px")
ap.add_argument("--layer", default=None, help="layer name if not <scene>")
a = ap.parse_args()

pdir = os.path.join(HERE, "..", "plates")
plate0 = Image.open(os.path.join(pdir, a.plate))
W, H = plate0.size
layer = Image.open(os.path.join(HERE, "..", "layers", f"{a.layer or a.scene}_layer.png")).convert("RGBA")
k = layer.size[0] / W
up = os.path.join(pdir, "up", a.plate)
plate = (Image.open(up) if os.path.exists(up) else plate0).convert("RGBA").resize(layer.size, Image.LANCZOS)
out = Image.alpha_composite(plate, layer).convert("RGB")

if a.crop:
    u, v, w = (float(x) for x in a.crop.split(","))
else:
    u, v, w = W / 2, H / 2, min(W, H * a.aspect)
h = w / a.aspect
assert w <= W + 1 and h <= H + 1, "crop larger than plate"
u = min(max(u, w / 2), W - w / 2)
v = min(max(v, h / 2), H - h / 2)
box = [round(c * k) for c in (u - w / 2, v - h / 2, u + w / 2, v + h / 2)]
out_c = out.crop(box)
ow = min(a.width, out_c.size[0]) if a.width else out_c.size[0]
out_c = out_c.resize((ow, round(ow / a.aspect)), Image.LANCZOS)
os.makedirs(os.path.join(HERE, "..", "scenes"), exist_ok=True)
out_c.save(os.path.join(HERE, "..", "scenes", f"{a.scene}.jpg"), quality=92)
print("ok", a.scene, out_c.size, "crop", box)

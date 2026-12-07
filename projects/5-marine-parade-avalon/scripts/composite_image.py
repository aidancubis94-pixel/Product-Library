"""Place a manufacturer's product image (a cut-out PNG with transparency) into a room plate, instead of a
rendered model, and write the room scene. Used where the image shows the product better than our model.

    python3 composite_image.py 06-intercom --plate m6.jpg --image ../ffe/pictures/control4-ds3-2kpfm-bl_cutout.png \
        --size 0.130,0.257 --ppm 455 --at 1324,740 --crop 1200,800,1300 --aspect 1.7065

--size: product width,height in metres; --ppm: plate pixels per metre on that wall; --at: product centre in
plate pixels; --crop/--aspect as composite.py; --gain matches the image to the plate's exposure. The plate is used at 2x (from plates/up/ when present).
"""
import argparse
import os

from PIL import Image, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
ap = argparse.ArgumentParser()
ap.add_argument("scene")
ap.add_argument("--plate", required=True)
ap.add_argument("--image", required=True)
ap.add_argument("--size", required=True)
ap.add_argument("--ppm", type=float, required=True)
ap.add_argument("--at", required=True)
ap.add_argument("--crop", required=True)
ap.add_argument("--aspect", type=float, default=1.7065)
ap.add_argument("--width", type=int, default=3000)
ap.add_argument("--gain", type=float, default=1.0, help="exposure match: scale the product image's brightness")
ap.add_argument("--tint", default="1,1,1", help="r,g,b multipliers to match the plate's light colour")
a = ap.parse_args()

K = 2
pdir = os.path.join(HERE, "..", "plates")
plate0 = Image.open(os.path.join(pdir, a.plate))
W, H = plate0.size
up = os.path.join(pdir, "up", a.plate)
plate = (Image.open(up) if os.path.exists(up) else plate0).convert("RGBA").resize((W * K, H * K), Image.LANCZOS)

prod = Image.open(os.path.join(HERE, a.image)).convert("RGBA")
prod = prod.crop(prod.split()[-1].getbbox())
sw, sh = (float(v) for v in a.size.split(","))
w, h = round(sw * a.ppm * K), round(sh * a.ppm * K)
prod = prod.resize((w, h), Image.LANCZOS)
tint = [float(t) * a.gain for t in a.tint.split(",")]
if tint != [1.0, 1.0, 1.0]:
    bands = [b.point(lambda v, t=t: min(255, round(v * t))) for b, t in zip(prod.convert("RGB").split(), tint)]
    prod = Image.merge("RGBA", (*bands, prod.split()[-1]))
cx, cy = (float(v) * K for v in a.at.split(","))
x0, y0 = round(cx - w / 2), round(cy - h / 2)

# flush mount: a soft contact shadow just below and right of the frame
shadow = Image.new("L", plate.size, 0)
shadow.paste(prod.split()[-1], (x0 + 2, y0 + 3))
shadow = shadow.filter(ImageFilter.GaussianBlur(3)).point(lambda v: int(v * 0.45))
dark = Image.new("RGBA", plate.size, (30, 22, 15, 0))
dark.putalpha(shadow)
out = Image.alpha_composite(plate, dark)
out.alpha_composite(prod, (x0, y0))

u, v, cw = (float(x) for x in a.crop.split(","))
ch = cw / a.aspect
box = [round(c * K) for c in (u - cw / 2, v - ch / 2, u + cw / 2, v + ch / 2)]
o = out.convert("RGB").crop(box)
ow = min(a.width, o.width)
o = o.resize((ow, round(ow / a.aspect)), Image.LANCZOS)
o.save(os.path.join(HERE, "..", "scenes", f"{a.scene}.jpg"), quality=92)
print("ok", a.scene, o.size)

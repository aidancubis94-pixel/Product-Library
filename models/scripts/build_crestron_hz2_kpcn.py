"""Crestron HZ2-KPCN Horizon 2 keypad (Style 1, five buttons) with HZ2-FP-G1 1-gang faceplate, textured white.

Sources:
  * spec-sheets/lighting/crestron-HZ2-KPCN_specsheet.pdf
      device 46 W x 105 H mm; button assembly 84 mm high; 17 mm overall depth,
      projects 12 mm from the wall (textured); Style 1 = five single buttons
  * HZ2-FP-G1 faceplate (Crestron product listing): 78 W x 120 H x 10 D mm
    https://www.crestron.com/Products/Catalog/Lighting-and-Environmental/Horizon/Faceplates/HZ2-FP-G1-A

Usage:  python build_crestron_hz2_kpcn.py [--finish white|black|almond] [--no-render]
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from common import *  # noqa

ap = argparse.ArgumentParser()
ap.add_argument("--finish", default="white", choices=["white", "black", "almond"])
ap.add_argument("--no-render", action="store_true")
ap.add_argument("--samples", type=int, default=128)
args = ap.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:])

FIN = {"white": "#EDECE7", "black": "#1E1E1F", "almond": "#E6DCC8"}[args.finish]
SLUG = "crestron-hz2-kpcn"
OUT = os.path.join(os.path.dirname(__file__), "..", "lighting", SLUG)

reset_scene()
vis = collection("Crestron HZ2-KPCN")
hid = collection("Crestron HZ2-KPCN - concealed")

tex = material(f"Horizon textured {args.finish}", srgb(FIN), roughness=0.62)
tex_btn = material(f"Horizon button {args.finish}", srgb(FIN), roughness=0.55)
shadow = material("Horizon gap", srgb("#6E6E6C"), roughness=0.7)
sensor = material("Light sensor lens", srgb("#2A2A2C"), roughness=0.08, coat=1.0)
body_mat = material("Keypad body (black PC)", srgb("#1C1C1C"), roughness=0.6)
metal = material("Zinc-plated steel", srgb("#B8BABD"), roughness=0.35, metallic=1.0)

# ---- HZ2-FP-G1 faceplate: 78 x 120 x 10 mm, opening fits the 46 x 105 mm device
FW, FH, FD = 78 * MM, 120 * MM, 10 * MM
DW, DH = 46 * MM, 105 * MM
plate = rounded_box("HZ2-FP-G1 faceplate", FW, FH, FD, r=2.0 * MM, center=(0, -FD / 2, 0))
win = rounded_box("cut window", DW + 0.6 * MM, DH + 0.6 * MM, FD * 3, r=1.0 * MM, center=(0, -FD / 2, 0))
boolean(plate, win)
cav = rounded_box("cut cavity", FW - 4 * MM, FH - 4 * MM, FD, r=1.5 * MM, center=(0, -FD / 2 + 2 * MM, 0))
boolean(plate, cav)
bevel(plate, 1.2 * MM, 5, angle=30)
link(assign(plate, tex), vis)

# ---- device front: projects 12 mm from wall (2 mm proud of the faceplate)
PROJ = 12 * MM
frame = rounded_box("HZ2 device frame", DW, DH, 4 * MM, r=1.0 * MM,
                    center=(0, -PROJ + 2 * MM + 0.6 * MM, 0), edge_bevel=0.5 * MM)
link(assign(frame, tex), vis)
objs = [plate, frame]

# button assembly: 84 mm, five buttons
BA = 84 * MM
GAP = 0.6 * MM
bh = (BA - 4 * GAP) / 5
bw = DW - 1.6 * MM
z = BA / 2
for i in range(5):
    cz = z - bh / 2
    b = rounded_box(f"Button {i + 1}", bw, bh, 2.2 * MM, r=0.5 * MM,
                    center=(0, -PROJ + 1.1 * MM, cz), edge_bevel=0.5 * MM, bevel_segments=4)
    link(assign(b, tex_btn), vis)
    objs.append(b)
    z -= bh + GAP
gapfill = rounded_box("Button bed", bw, BA, 1 * MM, center=(0, -PROJ + 2.8 * MM, 0))
link(assign(gapfill, shadow), vis)
objs.append(gapfill)

# top strip: ambient light sensor; bottom strip: setup button
strip = (DH - BA) / 2
ls = cylinder("Ambient light sensor", 1.3 * MM, 0.6 * MM, center=(6 * MM, -PROJ + 0.05 * MM, BA / 2 + strip / 2),
              axis='Y', verts=32)
link(assign(ls, sensor), vis)
sb = cylinder("Setup button", 2.6 * MM, 0.8 * MM, center=(0, -PROJ + 0.2 * MM, -BA / 2 - strip / 2),
              axis='Y', verts=48, edge_bevel=0.3 * MM)
link(assign(sb, tex_btn), vis)
objs += [ls, sb]

# ---- concealed: 5 mm of body behind the wall + metal backplate (51 mm screw centres)
body = rounded_box("Keypad body (in-wall)", 45 * MM, 100 * MM, 5 * MM, r=1 * MM, center=(0, 2.5 * MM, 0),
                   edge_bevel=0.4 * MM)
back = rounded_box("Metal backplate", 70 * MM, 115 * MM, 1 * MM, r=2 * MM, center=(0, 0.5 * MM, 0))
for s in (1, -1):
    boolean(back, cylinder("cut screw", 2 * MM, 5 * MM, center=(0, 0, s * 25.5 * MM), axis='Y'))
boolean(back, rounded_box("cut back window", 47 * MM, 102 * MM, 5 * MM, center=(0, 0.5 * MM, 0)))
link(assign(body, body_mat), hid)
link(assign(back, metal), hid)

root = parent_all("HZ2-KPCN + HZ2-FP-G1", objs + [body, back])
link(root, vis)
print("DIMS visible:", dims_report(objs))

variant = args.finish
if not args.no_render:
    studio('wall', size_hint=0.13)
    front = camera("Cam front", (0, -0.62, 0), (0, 0, 0), lens=135)
    tq = camera("Cam three-quarter", (-0.30, -0.50, 0.14), (0, -0.004, 0), lens=135)
    render(os.path.join(OUT, "renders", f"{SLUG}_{variant}_front.png"), front, samples=args.samples)
    render(os.path.join(OUT, "renders", f"{SLUG}_{variant}_three-quarter.png"), tq, samples=args.samples)
export(os.path.join(OUT, f"{SLUG}_{variant}.blend"), os.path.join(OUT, f"{SLUG}_{variant}.glb"), [vis, hid])
print("SAVED")

"""Dynalite Antumbra Button US/ANZ (PAxBPA), 2-, 4- or 6-button.

Source: spec-sheets/lighting/dynalite-antumbra-button-ANZ_PAxBPA_specsheet-R30.pdf
  * Front plate 75 W x 116 H mm, projects 9 mm from the wall
  * 36 mm overall depth (DACM module behind the wall), mounting plate screw centres 84 mm
  * Rocker panels: 1 panel = 2-button, 2 panels = 4-button, 3 panels = 6-button
  * Status indicator dots in the lower corner of each panel (portrait orientation, diagram A)
Finish and button count are not on the product list (models/OPEN-ITEMS.md #7);
white lacquer panels with an anodised aluminium frame are used until confirmed.

Usage:  python build_dynalite_antumbra_button.py [--buttons 2|4|6] [--finish white|black] [--no-render]
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from common import *  # noqa

ap = argparse.ArgumentParser()
ap.add_argument("--buttons", type=int, default=4, choices=[2, 4, 6])
ap.add_argument("--finish", default="white", choices=["white", "black"])
ap.add_argument("--no-render", action="store_true")
ap.add_argument("--samples", type=int, default=128)
args = ap.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:])

SLUG = "dynalite-antumbra-button"
OUT = os.path.join(os.path.dirname(__file__), "..", "lighting", SLUG)
panels = args.buttons // 2

reset_scene()
vis = collection("Dynalite Antumbra Button")
hid = collection("Dynalite Antumbra Button - concealed")

panel_mat = material(f"Antumbra lacquer {args.finish}",
                     srgb("#F1F0EC" if args.finish == "white" else "#1B1B1C"), roughness=0.25, coat=0.6)
alu = material("Antumbra frame (anodised aluminium)", srgb("#BFC1C3"), roughness=0.32, metallic=1.0)
led = material("Status LED", srgb("#FFFFFF"), roughness=0.3, emission=(1.0, 0.96, 0.9), emission_strength=25.0)
body_mat = material("DACM body (grey PC)", srgb("#5A5D61"), roughness=0.55)
metal = material("Zinc-plated steel", srgb("#B8BABD"), roughness=0.35, metallic=1.0)

W, H, PROJ = 75 * MM, 116 * MM, 9 * MM
# aluminium frame: rear 6 mm of the projection, slightly inset from the panel faces
frame = rounded_box("Antumbra frame", W - 0.6 * MM, H - 0.6 * MM, 6.2 * MM, r=1.5 * MM,
                    center=(0, -3.1 * MM, 0), edge_bevel=0.4 * MM)
link(assign(frame, alu), vis)
objs = [frame]

GAP = 0.5 * MM
ph = (H - (panels - 1) * GAP) / panels
z = H / 2
for i in range(panels):
    cz = z - ph / 2
    p = rounded_box(f"Rocker panel {i + 1}", W, ph, 3.0 * MM, r=1.5 * MM,
                    center=(0, -PROJ + 1.5 * MM, cz), edge_bevel=0.6 * MM, bevel_segments=5)
    link(assign(p, panel_mat), vis)
    objs.append(p)
    for k in range(4):  # four tiny indicator dots, lower-left corner
        d = cylinder(f"Panel {i + 1} indicator {k + 1}", 0.35 * MM, 0.2 * MM,
                     center=(-W / 2 + 6 * MM + k * 1.6 * MM, -PROJ - 0.02 * MM, cz - ph / 2 + 5 * MM),
                     axis='Y', verts=16)
        link(assign(d, led), vis)
        objs.append(d)
    z -= ph + GAP

# ---- concealed: mounting plate + DACM module (36 mm overall depth -> 27 mm behind wall)
mp = rounded_box("Mounting plate", 68 * MM, 110 * MM, 1.2 * MM, r=2 * MM, center=(0, 0.6 * MM, 0))
for s in (1, -1):
    boolean(mp, rounded_box("cut slot", 7 * MM, 4 * MM, 5 * MM, r=2 * MM, center=(0, 0, s * 42 * MM)))
boolean(mp, rounded_box("cut window", 50 * MM, 60 * MM, 5 * MM, r=2 * MM, center=(0, 0, 0)))
dacm = rounded_box("DACM module", 48 * MM, 65 * MM, 26 * MM, r=2 * MM, center=(0, 14 * MM, 0),
                   edge_bevel=0.8 * MM)
link(assign(mp, metal), hid)
link(assign(dacm, body_mat), hid)

root = parent_all(f"PA{args.buttons}BPA Antumbra Button", objs + [mp, dacm])
link(root, vis)
print("DIMS visible:", dims_report(objs), "DIMS all:", dims_report(objs + [mp, dacm]))

variant = f"{args.buttons}-button_{args.finish}"
if not args.no_render:
    studio('wall', size_hint=0.13)
    front = camera("Cam front", (0, -0.62, 0), (0, 0, 0), lens=135)
    tq = camera("Cam three-quarter", (-0.30, -0.50, 0.14), (0, -0.004, 0), lens=135)
    render(os.path.join(OUT, "renders", f"{SLUG}_{variant}_front.png"), front, samples=args.samples)
    render(os.path.join(OUT, "renders", f"{SLUG}_{variant}_three-quarter.png"), tq, samples=args.samples)
export(os.path.join(OUT, f"{SLUG}_{variant}.blend"), os.path.join(OUT, f"{SLUG}_{variant}.glb"), [vis, hid])
print("SAVED")

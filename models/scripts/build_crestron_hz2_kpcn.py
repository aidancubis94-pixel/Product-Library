"""Crestron HZ2-KPCN Horizon 2 keypad with HZ2-FP-G1 1-gang faceplate.

Default build matches the client reference image (models/reference/crestron-hz2-kpcn_reference.png):
brushed black metal (HZ2-KPCN-BR-BLK), Style 2 button assembly (4 single buttons + split rocker in the
lowest position), backlit engraving "GOOD MORNING / GOOD NIGHT / RELAX / ENTERTAIN / LIGHTS".

Sources:
  * spec-sheets/lighting/crestron-HZ2-KPCN_specsheet.pdf
      device 46 W x 105 H mm; 17-18 mm overall depth, projects 12 mm from the wall;
      button styles 1-6; finishes textured W/B/A, glass W/B, metal BR-BLK/BR-BRASS/DRK-BRZ/DRK-NKL
  * HZ2-FP-G1 faceplate (Crestron product listing): 78 W x 120 H x 10 D mm
  * Reference image: visible button window ~46.9 x 73.5 mm, centred on the faceplate; the light sensor
    and setup button strips of the device sit behind the faceplate. Buttons ~14.5 mm pitch.

Usage:
  python build_crestron_hz2_kpcn.py [--finish brushed-black|white|black|almond|...]
                                    [--style 1-6] [--labels "A|B|C|D|E"] [--no-render]
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from common import *  # noqa

FINISHES = {
    # name: (kind, hex)
    "brushed-black": ("brushed", "#4F5053"),
    "brushed-brass": ("brushed", "#B08D57"),
    "dark-bronze": ("brushed", "#4A3B2F"),
    "dark-nickel": ("brushed", "#55575A"),
    "white": ("textured", "#EDECE7"),
    "black": ("textured", "#1E1E1F"),
    "almond": ("textured", "#E6DCC8"),
    "glass-white": ("glass", "#F2F2F0"),
    "glass-black": ("glass", "#101012"),
}
# button heights in single-button units, top to bottom; 'R' = split rocker (1 unit), 'M' = medium
# rocker (3 units), 'L' = large rocker (5 units)
STYLES = {
    1: ["S", "S", "S", "S", "S"],
    2: ["S", "S", "S", "S", "R"],
    3: ["S", "S", "S", "R", "S"],
    4: ["S", "S", "S", "R", "R"],
    5: ["M", "S", "S"],
    6: ["L"],
}
UNITS = {"S": 1, "R": 1, "M": 3, "L": 5}

ap = argparse.ArgumentParser()
ap.add_argument("--finish", default="brushed-black", choices=list(FINISHES))
ap.add_argument("--style", type=int, default=2, choices=list(STYLES))
ap.add_argument("--labels", default="GOOD MORNING|GOOD NIGHT|RELAX|ENTERTAIN|LIGHTS",
                help="'|'-separated, one per button top to bottom; empty string for blank buttons")
ap.add_argument("--no-render", action="store_true")
ap.add_argument("--samples", type=int, default=128)
args = ap.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:])

kind, hexcol = FINISHES[args.finish]
layout = STYLES[args.style]
labels = args.labels.split("|") if args.labels else []
SLUG = "crestron-hz2-kpcn"
OUT = os.path.join(os.path.dirname(__file__), "..", "lighting", SLUG)
FONT = os.path.join(os.path.dirname(__file__), "fonts", "Inter-SemiBold.otf")

reset_scene()
vis = collection("Crestron HZ2-KPCN")
hid = collection("Crestron HZ2-KPCN - concealed")

if kind == "brushed":
    plate_mat = brushed_metal(f"Horizon {args.finish} (plate)", hexcol, roughness=0.30, direction='X')
    btn_mat = brushed_metal(f"Horizon {args.finish} (button)", hexcol, roughness=0.36, direction='X')
elif kind == "glass":
    plate_mat = material(f"Horizon {args.finish}", srgb(hexcol), roughness=0.05, coat=1.0)
    btn_mat = plate_mat
else:
    plate_mat = material(f"Horizon textured {args.finish}", srgb(hexcol), roughness=0.62)
    btn_mat = material(f"Horizon button {args.finish}", srgb(hexcol), roughness=0.55)
gap_mat = material("Horizon gap", srgb("#0C0C0D"), roughness=0.8)
engr = material("Backlit engraving (white)", srgb("#FFFFFF"), roughness=0.4,
                emission=(1.0, 1.0, 1.0), emission_strength=3.0)
body_mat = material("Keypad body (black PC)", srgb("#1C1C1C"), roughness=0.6)
steel = material("Zinc-plated steel", srgb("#B8BABD"), roughness=0.35, metallic=1.0)

# ---- HZ2-FP-G1 faceplate: 78 x 120 x 10 mm, near-square edges (per reference)
FW, FH, FD = 78 * MM, 120 * MM, 10 * MM
WW, WH = 46.9 * MM, 73.5 * MM          # visible button window (from reference image)
plate = rounded_box("HZ2-FP-G1 faceplate", FW, FH, FD, r=0.8 * MM, center=(0, -FD / 2, 0))
boolean(plate, rounded_box("cut window", WW, WH, FD * 3, r=0.5 * MM, center=(0, -FD / 2, 0)))
boolean(plate, rounded_box("cut cavity", FW - 4 * MM, FH - 4 * MM, FD, r=1 * MM,
                           center=(0, -FD / 2 + 2 * MM, 0)))
bevel(plate, 0.35 * MM, 3, angle=30)
link(assign(plate, plate_mat), vis)

# dark bed behind the buttons (shows as the thin gaps and window outline)
bed = rounded_box("Button bed", WW, WH, 1.5 * MM, center=(0, -FD + 2.2 * MM, 0))
link(assign(bed, gap_mat), vis)
objs = [plate, bed]

# ---- buttons: fill the window, ~0.45 mm gaps, faces 1 mm proud of the plate
GAP = 0.45 * MM
CLR = 0.35 * MM
units = sum(UNITS[b] for b in layout)
unit = (WH - 2 * CLR - (len(layout) - 1) * GAP) / units
bw = WW - 2 * CLR
front_y = -FD - 1.0 * MM
BT = 2.6 * MM
z = WH / 2 - CLR
cap = 2.6 * MM  # engraving cap height (measured from reference: ~2.6 mm)
for i, kindb in enumerate(layout):
    h = UNITS[kindb] * unit + (UNITS[kindb] - 1) * 0  # single assemblies have no inner gaps
    cz = z - h / 2
    b = rounded_box(f"Button {i + 1} ({kindb})", bw, h, BT, r=0.35 * MM,
                    center=(0, front_y + BT / 2, cz), edge_bevel=0.3 * MM, bevel_segments=3)
    link(assign(b, btn_mat), vis)
    objs.append(b)
    label = labels[i] if i < len(labels) else ""
    if label:
        t = text_mesh(f"Engraving {i + 1}", label, cap / 0.72, (0, front_y - 0.02 * MM, cz),
                      depth=0.0, font_path=FONT)
        link(assign(t, engr), vis)
        objs.append(t)
    if kindb == "R":  # split rocker: down chevron left, up chevron right
        for up, x in ((False, -bw / 2 + 6.5 * MM), (True, bw / 2 - 6.5 * MM)):
            c = chevron(f"Button {i + 1} chevron {'up' if up else 'down'}", 3.6 * MM, 1.7 * MM, 0.32 * MM,
                        (x, front_y - 0.02 * MM, cz), up=up)
            link(assign(c, engr), vis)
            objs.append(c)
    z -= h + GAP

# ---- concealed: device body behind the plate (46 x 105) and metal backplate
dev = rounded_box("HZ2 device (behind faceplate)", 46 * MM, 105 * MM, 7 * MM, r=1 * MM,
                  center=(0, -FD + 2.2 * MM + 0.75 * MM + 3.5 * MM, 0))
body = rounded_box("Keypad body (in-wall)", 45 * MM, 100 * MM, 5 * MM, r=1 * MM, center=(0, 2.5 * MM, 0),
                   edge_bevel=0.4 * MM)
back = rounded_box("Metal backplate", 70 * MM, 115 * MM, 1 * MM, r=2 * MM, center=(0, 0.5 * MM, 0))
for s in (1, -1):
    boolean(back, cylinder("cut screw", 2 * MM, 5 * MM, center=(0, 0, s * 25.5 * MM), axis='Y'))
boolean(back, rounded_box("cut back window", 47 * MM, 102 * MM, 5 * MM, center=(0, 0.5 * MM, 0)))
for o, m in ((dev, body_mat), (body, body_mat), (back, steel)):
    link(assign(o, m), hid)

root = parent_all("HZ2-KPCN + HZ2-FP-G1", objs + [dev, body, back])
link(root, vis)
print("DIMS visible:", dims_report(objs))

variant = f"{args.finish}_style{args.style}" + ("" if labels else "_blank")
if not args.no_render:
    studio('wall', size_hint=0.13)
    front = camera("Cam front", (0, -0.62, 0), (0, 0, 0), lens=135)
    tq = camera("Cam three-quarter", (-0.30, -0.50, 0.14), (0, -0.004, 0), lens=135)
    render(os.path.join(OUT, "renders", f"{SLUG}_{variant}_front.png"), front, samples=args.samples)
    render(os.path.join(OUT, "renders", f"{SLUG}_{variant}_three-quarter.png"), tq, samples=args.samples)
export(os.path.join(OUT, f"{SLUG}_{variant}.blend"), os.path.join(OUT, f"{SLUG}_{variant}.glb"), [vis, hid])
print("SAVED", variant)

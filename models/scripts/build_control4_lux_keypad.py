"""Control4 Lux Wired Keypad (C4-L-KCB) with Lux 1-gang faceplate, Snow White.

Source: spec-sheets/lighting/control4-lux-wired-keypad_C4-L-KCB_specsheet.pdf
  * Faceplate, 1-gang: 76.83 W x 122.29 H x 10.52 D mm (sheet p3)
  * Faceplate window: ~46.8 x 92.3 mm, 15 mm border (measured from the p3 drawing at 300 dpi)
  * Keypad body: 43.7 W x 115.0 H mm, 27.8 mm overall depth (sheet p2)
  * 6 button slots; buttons can be 1, 2 or 3 slots high, or a 6-slot rocker (sheet p4)
  * Each button has one backlit status dot near its right edge (sheet p3/p4)

Usage:  python build_control4_lux_keypad.py [--config 1,1,1,1,1,1] [--no-render]
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from common import *  # noqa

ap = argparse.ArgumentParser()
ap.add_argument("--config", default="1,1,1,1,1,1", help="button heights in slots, top to bottom, sum 6")
ap.add_argument("--no-render", action="store_true")
ap.add_argument("--samples", type=int, default=128)
args = ap.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:])
config = [int(c) for c in args.config.split(",")]
assert sum(config) == 6, "Lux keypads have 6 slots"

SLUG = "control4-lux-wired-keypad"
OUT = os.path.join(os.path.dirname(__file__), "..", "lighting", SLUG)
variant = "-".join(str(c) for c in config)

reset_scene()
vis = collection("Control4 Lux keypad")
hid = collection("Control4 Lux keypad - concealed")

# ---- materials (Snow White matched by eye; see models/OPEN-ITEMS.md #6)
snow = material("Snow White (plate)", srgb("#F2F1EC"), roughness=0.42)
snow_btn = material("Snow White (button)", srgb("#F4F3EE"), roughness=0.38)
gap = material("Keypad bezel (shadow)", srgb("#B9B8B2"), roughness=0.6)
led = material("Status LED", srgb("#FFFFFF"), roughness=0.3, emission=(1.0, 0.95, 0.85),
               emission_strength=25.0)
body_mat = material("Keypad body (black ABS)", srgb("#202020"), roughness=0.6)
metal = material("Zinc-plated steel", srgb("#B8BABD"), roughness=0.35, metallic=1.0)

# ---- faceplate (sits on wall, front face at y = -10.52 mm)
PW, PH, PD = 76.83 * MM, 122.29 * MM, 10.52 * MM
WW, WH = 46.8 * MM, 92.3 * MM
plate = rounded_box("Lux faceplate 1-gang", PW, PH, PD, r=1.2 * MM, center=(0, -PD / 2, 0))
win = rounded_box("cut window", WW, WH, PD * 3, r=0.4 * MM, center=(0, -PD / 2, 0))
boolean(plate, win)
cav = rounded_box("cut cavity", PW - 4 * MM, PH - 4 * MM, PD, r=1 * MM,
                  center=(0, -PD / 2 + 2.2 * MM, 0))
boolean(plate, cav)
bevel(plate, 0.7 * MM, 4, angle=30)
link(assign(plate, snow), vis)

# ---- keypad bezel visible through button gaps
bezel = rounded_box("Keypad bezel", WW - 0.2 * MM, WH - 0.2 * MM, 2 * MM,
                    center=(0, -PD + 4.5 * MM, 0))
link(assign(bezel, gap), vis)

# ---- buttons
CLEAR, GAP = 0.5 * MM, 0.7 * MM
BW = WW - 2 * CLEAR
slot = (WH - 2 * CLEAR - 5 * GAP) / 6
front_y = -PD + 0.25 * MM  # buttons sit 0.25 mm behind the plate face
BT = 3.0 * MM
z = WH / 2 - CLEAR
objs = [plate, bezel]
for i, n in enumerate(config):
    h = n * slot + (n - 1) * GAP
    cz = z - h / 2
    b = rounded_box(f"Button {i + 1} ({n} high)", BW, h, BT, r=0.6 * MM,
                    center=(0, front_y + BT / 2, cz), edge_bevel=0.45 * MM, bevel_segments=4)
    link(assign(b, snow_btn), vis)
    objs.append(b)
    # status dot(s): rocker gets two (up/down), others one
    dots = [cz + h * 0.32, cz - h * 0.32] if n == 6 else [cz]
    for j, dz in enumerate(dots):
        d = cylinder(f"Button {i + 1} LED {j + 1}", 0.7 * MM, 0.3 * MM,
                     center=(WW / 2 - 7.0 * MM, front_y - 0.05 * MM, dz), axis='Y', verts=24)
        link(assign(d, led), vis)
        objs.append(d)
    z -= h + GAP

# ---- concealed: keypad body + mounting yoke (behind wall surface)
body = rounded_box("Keypad body (in-wall)", 43.7 * MM, 115.0 * MM, 17.3 * MM, r=1 * MM,
                   center=(0, 17.3 * MM / 2, 0), edge_bevel=0.5 * MM)
yoke = rounded_box("Mounting yoke", 44.5 * MM, 118 * MM, 1.0 * MM, r=1 * MM, center=(0, 0.5 * MM, 0))
for s in (1, -1):
    hole = cylinder("cut screw", 1.9 * MM, 5 * MM, center=(0, 0, s * 52 * MM), axis='Y')
    boolean(yoke, hole)
link(assign(body, body_mat), hid)
link(assign(yoke, metal), hid)
term = rounded_box("RS-485 terminal block", 18 * MM, 9 * MM, 8 * MM, center=(0, 12.5 * MM, -45 * MM))
link(assign(term, material("Terminal (green)", srgb("#2E7D4F"), 0.5)), hid)

root = parent_all("C4-L-KCB + Lux 1-gang faceplate", objs + [body, yoke, term])
link(root, vis)
for o in (body, yoke, term):
    o.parent = root

print("DIMS visible:", dims_report(objs))
print("DIMS all:", dims_report(objs + [body, yoke, term]))

blend = os.path.join(OUT, f"{SLUG}_{variant}.blend")
glb = os.path.join(OUT, f"{SLUG}_{variant}.glb")

if not args.no_render:
    studio('wall', size_hint=0.13)
    front = camera("Cam front", (0, -0.62, 0), (0, 0, 0), lens=135)
    three_q = camera("Cam three-quarter", (-0.30, -0.50, 0.14), (0, -0.004, 0), lens=135)
    render(os.path.join(OUT, "renders", f"{SLUG}_{variant}_front.png"), front, samples=args.samples)
    render(os.path.join(OUT, "renders", f"{SLUG}_{variant}_three-quarter.png"), three_q,
           samples=args.samples)
export(blend, glb, [vis, hid])
print("SAVED", blend, glb)

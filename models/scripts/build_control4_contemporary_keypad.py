"""Control4 Decora Wired Keypad, Contemporary (C4-KCB-C) with Contemporary 1-gang faceplate (C4-FP1-C-xx).

Sources:
  * spec-sheets/lighting/control4-contemporary-faceplate_C4-FP1-C_dimensions.pdf (client supplied, 1:1 drawing)
      faceplate 74.88 W x 119.99 H mm; subplate 68.89 W x 114.00 H mm
      measured from the drawing at 300 dpi (scale verified against both dimensions):
        faceplate depth 6.6 mm, subplate 2.6 mm behind it (front face ~9.2 mm off the wall)
        window 34.0 x 62.2 mm, chamfered out to 36.8 x 65.0 mm at the face, centred
  * spec-sheets/lighting/control4-lighting-design-guide-rev-c.pdf p70 (Decora Wired Keypad, same mechanism)
      device/yoke 43.3 W x 104.9 H mm, body 30.1 mm deep, 21.3 mm behind the yoke
  * spec-sheets/lighting/control4-contemporary-wired-keypad_C4-KCB-C_datasheet.pdf
      6 slots: single-, double-, triple-high and up/down (single-high, split) buttons, 2-7 buttons;
      one RGB status LED per button; colours AU BI BL BR GR IV LA MB SW WH; faceplate metals CH MS SN VB

Usage:  python build_control4_contemporary_keypad.py [--config 1,1,1,1,1,1] [--keypad SW] [--plate SW] [--no-render]
        --config: top to bottom, 1/2/3 = single/double/triple high, U = up/down; slots must total 6
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from common import *  # noqa

ap = argparse.ArgumentParser()
ap.add_argument("--config", default="1,1,1,1,1,1")
ap.add_argument("--keypad", default="SW")
ap.add_argument("--plate", default=None)
ap.add_argument("--no-render", action="store_true")
ap.add_argument("--samples", type=int, default=128)
args = ap.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:])

config = [c.strip().upper() for c in args.config.split(",")]
SLOTS = {"1": 1, "2": 2, "3": 3, "U": 1}
assert all(c in SLOTS for c in config) and sum(SLOTS[c] for c in config) == 6, "slots must total 6"

# Control4 Contemporary colours: code -> (name, kind, hex, roughness)
# Shared Control4 colours reuse the values sampled from the Lux swatch page; BR/GR/IV estimated.
C4 = {
    "WH": ("White", "gloss", "#EEEDEA", 0.12),
    "LA": ("Light Almond", "gloss", "#E6E0D5", 0.12),
    "IV": ("Ivory", "gloss", "#EFE9D8", 0.12),
    "GR": ("Gray", "gloss", "#8E8F91", 0.12),
    "BR": ("Brown", "gloss", "#4A3A30", 0.12),
    "BL": ("Black", "gloss", "#262628", 0.10),
    "SW": ("Snow White", "matte", "#EDEDEA", 0.42),
    "BI": ("Biscuit", "matte", "#EAE5DC", 0.42),
    "AU": ("Aluminum", "matte-metallic", "#D4D5D6", 0.40),
    "MB": ("Midnight Black", "matte", "#151414", 0.45),
    "CH": ("Chrome", "mirror", "#EDEDED", 0.04),
    "MS": ("Matte Stainless", "metal", "#B9BABB", 0.36),
    "SN": ("Satin Nickel", "metal", "#BBB4AB", 0.30),
    "VB": ("Venetian Bronze", "metal", "#3E3631", 0.36),
}
KEYPAD_COLOURS = [c for c, v in C4.items() if v[1] not in ("metal", "mirror")]
assert args.keypad in KEYPAD_COLOURS, f"--keypad must be one of {KEYPAD_COLOURS}"
plate_code = args.plate or args.keypad
assert plate_code in C4, f"--plate must be one of {list(C4)}"

SLUG = "control4-contemporary-wired-keypad"
OUT = os.path.join(os.path.dirname(__file__), "..", "lighting", SLUG)
variant = "-".join(config) + f"_{args.keypad}-{plate_code}"


def c4_material(code, part):
    name, kind, hexcol, rough = C4[code]
    label = f"C4 {name} ({code}) {part}"
    if kind == "gloss":
        return material(label, srgb(hexcol), roughness=rough, coat=0.8)
    if kind == "matte":
        if code in ("CF", "MB"):  # dark satin: soften the sheen so it doesn't read grey under studio lights
            return material(label, srgb(hexcol), roughness=0.62, specular=0.22)
        return material(label, srgb(hexcol), roughness=rough)
    if kind == "matte-metallic":
        return material(label, srgb(hexcol), roughness=rough, metallic=0.55)
    if kind == "mirror":
        return material(label, srgb(hexcol), roughness=rough, metallic=1.0)
    return brushed_metal(label, hexcol, roughness=rough, direction='Z', strength=0.1)


def tapered_cutter(name, w_front, h_front, w_back, h_back, taper_depth, total_depth, y_front, r=0.6 * MM, seg=6):
    """Window cutter: rounded rect w_front x h_front at y_front tapering to w_back x h_back over
    taper_depth, then straight back for the rest of total_depth (+Y is into the wall)."""
    eps = 0.5 * MM
    rings = [(w_front + 2 * eps * (w_front - w_back) / (2 * taper_depth), h_front + 2 * eps * (h_front - h_back) / (2 * taper_depth), y_front - eps),
             (w_back, h_back, y_front + taper_depth),
             (w_back, h_back, y_front + total_depth)]
    bm = bmesh.new()
    loops = []
    for w, h, y in rings:
        pts = [p for p in __import__("common")._rounded_rect_points(w, h, r, seg)]
        loops.append([bm.verts.new((u, y, v)) for (u, v) in pts])
    bm.faces.new(loops[0])
    bm.faces.new(list(reversed(loops[-1])))
    n = len(loops[0])
    for a, b in zip(loops[:-1], loops[1:]):
        for i in range(n):
            bm.faces.new((a[i], b[i], b[(i + 1) % n], a[(i + 1) % n]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    obj = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(obj)
    return obj


reset_scene()
vis = collection("Control4 Contemporary keypad")
hid = collection("Control4 Contemporary keypad - concealed")

plate_mat = c4_material(plate_code, "faceplate")
btn_mat = c4_material(args.keypad, "button")
dark = args.keypad in ("BL", "BR", "MB")
bezel_mat = material("Keypad bezel", srgb("#151515" if dark else "#BDBCB6"), roughness=0.6)
led = material("Status LED", srgb("#FFFFFF"), roughness=0.3, emission=(1.0, 0.95, 0.85), emission_strength=25.0)
engr = material("Engraving (backlit)", srgb("#9A9A9A" if not dark else "#D8D8D8"), roughness=0.5,
                emission=(1, 1, 1), emission_strength=0.6 if dark else 0.0)
body_mat = material("Keypad body (black ABS)", srgb("#202020"), roughness=0.6)
steel = material("Zinc-plated steel", srgb("#B8BABD"), roughness=0.35, metallic=1.0)
sub_mat = material("Subplate (black PC)", srgb("#1A1A1A"), roughness=0.6)

# ---- geometry constants (see docstring)
FW, FH = 74.88 * MM, 119.99 * MM
SW_, SH_ = 68.89 * MM, 114.00 * MM
SUB_D = 2.6 * MM
PLATE_D = 6.6 * MM
FRONT = -(SUB_D + PLATE_D)          # plate front face, ~ -9.2 mm
WIN_IN = (34.0 * MM, 62.2 * MM)
WIN_OUT = (36.8 * MM, 65.0 * MM)
CHAMFER_D = 1.4 * MM

# ---- faceplate (snap-on cover)
plate = rounded_box("C4-FP1-C faceplate", FW, FH, PLATE_D, r=1.0 * MM, center=(0, FRONT + PLATE_D / 2, 0))
boolean(plate, tapered_cutter("cut window", *WIN_OUT, *WIN_IN, CHAMFER_D, PLATE_D * 2, FRONT))
boolean(plate, rounded_box("cut cavity", FW - 3 * MM, FH - 3 * MM, PLATE_D, r=1 * MM,
                           center=(0, FRONT + 1.8 * MM + PLATE_D / 2, 0)))
bevel(plate, 0.5 * MM, 3, angle=30)
link(assign(plate, plate_mat), vis)

# ---- keypad face visible through the window: bezel + buttons
bezel = rounded_box("Keypad bezel", WIN_IN[0] - 0.1 * MM, WIN_IN[1] - 0.1 * MM, 2 * MM,
                    center=(0, FRONT + 2.8 * MM, 0))
link(assign(bezel, bezel_mat), vis)
objs = [plate, bezel]

CLR, GAP = 0.45 * MM, 0.55 * MM
BW = WIN_IN[0] - 2 * CLR
slot = (WIN_IN[1] - 2 * CLR - 5 * GAP) / 6
BT = 2.4 * MM
front_y = FRONT - 0.3 * MM          # button faces 0.3 mm proud of the plate
z = WIN_IN[1] / 2 - CLR
for i, c in enumerate(config):
    n = SLOTS[c]
    h = n * slot + (n - 1) * GAP
    cz = z - h / 2
    if c == "U":  # split up/down: two halves side by side, chevrons
        hw = (BW - GAP) / 2
        for side, up in ((-1, False), (1, True)):
            cx = side * (hw + GAP) / 2
            b = rounded_box(f"Button {i + 1} {'up' if up else 'down'}", hw, h, BT, r=0.5 * MM,
                            center=(cx, front_y + BT / 2, cz), edge_bevel=0.35 * MM, bevel_segments=3)
            link(assign(b, btn_mat), vis)
            ch = chevron(f"Button {i + 1} chevron {'up' if up else 'down'}", 2.6 * MM, 1.2 * MM, 0.25 * MM,
                         (cx, front_y - 0.02 * MM, cz), up=up)
            link(assign(ch, engr), vis)
            objs += [b, ch]
        d = cylinder(f"Button {i + 1} LED", 0.6 * MM, 0.3 * MM, center=(BW / 2 - 4.0 * MM, front_y - 0.05 * MM, cz + h * 0.25),
                     axis='Y', verts=24)
    else:
        b = rounded_box(f"Button {i + 1} ({n} high)", BW, h, BT, r=0.5 * MM,
                        center=(0, front_y + BT / 2, cz), edge_bevel=0.35 * MM, bevel_segments=3)
        link(assign(b, btn_mat), vis)
        objs.append(b)
        d = cylinder(f"Button {i + 1} LED", 0.6 * MM, 0.3 * MM,
                     center=(BW / 2 - 4.0 * MM, front_y - 0.05 * MM, cz + (h / 2 - slot / 2 if n > 1 else 0)),
                     axis='Y', verts=24)
    link(assign(d, led), vis)
    objs.append(d)
    z -= h + GAP

# ---- concealed: subplate, yoke and keypad body (design guide p70)
sub = rounded_box("C4-FP1-C subplate", SW_, SH_, SUB_D, r=1.0 * MM, center=(0, -SUB_D / 2, 0))
boolean(sub, rounded_box("cut sub window", 38 * MM, 68 * MM, SUB_D * 3, r=1 * MM, center=(0, -SUB_D / 2, 0)))
link(assign(sub, sub_mat), hid)
yoke = rounded_box("Keypad yoke", 43.3 * MM, 104.9 * MM, 1.0 * MM, r=1 * MM, center=(0, 0.5 * MM, 0))
for s in (1, -1):
    boolean(yoke, cylinder("cut screw", 1.9 * MM, 5 * MM, center=(0, 0, s * 41.3 * MM), axis='Y'))
link(assign(yoke, steel), hid)
body = rounded_box("Keypad body (in-wall)", 43.3 * MM, 70 * MM, 21.3 * MM, r=1.5 * MM,
                   center=(0, 1.0 * MM + 21.3 * MM / 2, -2 * MM), edge_bevel=0.5 * MM)
link(assign(body, body_mat), hid)
front_mod = rounded_box("Keypad front module", WIN_IN[0] - 1 * MM, WIN_IN[1] + 6 * MM, 6.5 * MM, r=1 * MM,
                        center=(0, FRONT + 3.8 * MM + 3.25 * MM, 0))
link(assign(front_mod, body_mat), hid)

hidden = [sub, yoke, body, front_mod]
root = parent_all("C4-KCB-C + C4-FP1-C", objs + hidden)
link(root, vis)
print("DIMS visible:", dims_report(objs), "DIMS all:", dims_report(objs + hidden))

if not args.no_render:
    studio('wall', size_hint=0.13)
    front = camera("Cam front", (0, -0.62, 0), (0, 0, 0), lens=135)
    tq = camera("Cam three-quarter", (-0.30, -0.50, 0.14), (0, -0.004, 0), lens=135)
    render(os.path.join(OUT, "renders", f"{SLUG}_{variant}_front.png"), front, samples=args.samples)
    render(os.path.join(OUT, "renders", f"{SLUG}_{variant}_three-quarter.png"), tq, samples=args.samples)
export(os.path.join(OUT, f"{SLUG}_{variant}.blend"), os.path.join(OUT, f"{SLUG}_{variant}.glb"), [vis, hid])
print("SAVED", variant)

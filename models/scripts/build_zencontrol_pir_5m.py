"""zencontrol DALI-2 PIR sensor, 5 m (zc-pir-5m), recessed ceiling mount, white.

Source: spec-sheets/lighting/zencontrol-DALI-2-PIR-5m_datasheet.pdf (V3.8)
  * Flange diameter 56 mm, centre lens ring diameter 23 mm
  * Projects 7 mm below the ceiling (5 m model), 40 mm body above the ceiling
  * Ceiling cut-out 44-45 mm, spring-clip retention, flylead wiring
Ceiling at Z = 0, sensor faces -Z.

Usage:  python build_zencontrol_pir_5m.py [--no-render]
"""
import argparse
import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from common import *  # noqa

ap = argparse.ArgumentParser()
ap.add_argument("--no-render", action="store_true")
ap.add_argument("--samples", type=int, default=128)
args = ap.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:])

SLUG = "zencontrol-dali2-pir-5m"
OUT = os.path.join(os.path.dirname(__file__), "..", "lighting", SLUG)

reset_scene()
vis = collection("zencontrol zc-pir-5m")
hid = collection("zencontrol zc-pir-5m - concealed")

white = material("zencontrol white PC", srgb("#F1F1EE"), roughness=0.4)
lens_mat = material("Fresnel lens (milky)", srgb("#E9E9E6"), roughness=0.3, transmission=0.35)
ring_mat = material("Lens ring", srgb("#E4E4E0"), roughness=0.5)
dark = material("Sensor window", srgb("#3A3A3C"), roughness=0.15, coat=1.0)
steel = material("Spring steel", srgb("#C9CBCE"), roughness=0.3, metallic=1.0)
cable = material("Flylead (white PVC)", srgb("#EDEDED"), roughness=0.5)

# flange: Ø56, 3 mm thick at centre, thin feathered edge (built as stacked discs, bevelled)
fl = cylinder("Flange", 28 * MM, 2.6 * MM, center=(0, 0, -1.3 * MM), edge_bevel=1.2 * MM, bevel_segments=6)
link(assign(fl, white), vis)
# lens ring Ø23 standing 1.6 mm proud
ring = cylinder("Lens ring", 11.5 * MM, 1.6 * MM, center=(0, 0, -2.6 * MM - 0.8 * MM), edge_bevel=0.6 * MM,
                bevel_segments=4)
link(assign(ring, ring_mat), vis)
# small Fresnel dome to 7 mm total projection
lens = dome("Fresnel lens", 5.5 * MM, 7 * MM - 4.2 * MM, center=(0, 0, -4.2 * MM), direction=-1)
link(assign(lens, lens_mat), vis)
# ambient light / colour sensor window on the ring
win = cylinder("Light sensor window", 0.9 * MM, 0.3 * MM, center=(0, -8.2 * MM, -4.25 * MM), verts=24)
link(assign(win, dark), vis)
objs = [fl, ring, lens, win]

# ---- concealed: body Ø43 x 40 mm above ceiling + two spring clips + flylead
body = cylinder("Body (above ceiling)", 21.5 * MM, 40 * MM, center=(0, 0, 20 * MM), edge_bevel=1 * MM)
link(assign(body, white), hid)
clips = []
for s in (1, -1):
    c = rounded_box(f"Spring clip {'L' if s < 0 else 'R'}", 0.6 * MM, 34 * MM, 8 * MM, axis='Y',
                    center=(s * 24 * MM, 0, 17 * MM))
    c.rotation_euler = (0, math.radians(-s * 18), 0)
    link(assign(c, steel), hid)
    clips.append(c)
lead = cylinder("Flylead", 2.2 * MM, 60 * MM, center=(0, 0, 70 * MM), verts=24)
link(assign(lead, cable), hid)

root = parent_all("zc-pir-5m", objs + [body, lead] + clips)
link(root, vis)
print("DIMS visible:", dims_report(objs), "DIMS all:", dims_report(objs + [body] + clips))

if not args.no_render:
    studio('ceiling', size_hint=0.07)
    front = camera("Cam front", (0, 0, -0.42), (0, 0, 0), lens=135)
    tq = camera("Cam three-quarter", (-0.18, -0.26, -0.22), (0, 0, -0.002), lens=135)
    render(os.path.join(OUT, "renders", f"{SLUG}_front.png"), front, samples=args.samples)
    render(os.path.join(OUT, "renders", f"{SLUG}_three-quarter.png"), tq, samples=args.samples)
export(os.path.join(OUT, f"{SLUG}.blend"), os.path.join(OUT, f"{SLUG}.glb"), [vis, hid])
print("SAVED")

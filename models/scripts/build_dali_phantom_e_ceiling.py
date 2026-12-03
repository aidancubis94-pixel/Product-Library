"""DALI Phantom E-series in-ceiling speakers, round magnetic grille (E-80, E-80 WR, E-60, E-60 S).

Sources: spec-sheets/audio-visual/dali-phantom-E-series_catalogue-DE.pdf, dali-phantom-E-80-WR_brochure.pdf
  * E-80 / E-80 WR: grille 294 mm, cut-out 261 mm
  * E-60 / E-60 S: grille 258 mm, cut-out 225 mm
  * Frameless magnetic grille, ~5 mm proud of the ceiling, white (paintable); small DALI badge
Ceiling at Z = 0, faces -Z.

Usage: python build_dali_phantom_e_ceiling.py [--finish E-80|E-60] [--render]
"""
DEFAULT_FINISH = "E-80"
import argparse
import math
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
grille_d, cut_d, depth = {"E-80": (294, 261, 105), "E-60": (258, 225, 93)}[args.finish]
vis = collection(f"DALI Phantom {args.finish}")
hid = collection(f"DALI Phantom {args.finish} - concealed")
gm = perforated("Grille (white perforated)", "#F3F3F1", scale=2600.0, roughness=0.5)
g = cylinder("Grille", grille_d / 2 * MM, 4.5 * MM, center=(0, 0, -2.25 * MM), verts=160,
             edge_bevel=1.8 * MM, bevel_segments=5)
link(assign(g, gm), vis)
badge = rounded_box("DALI badge", 9 * MM, 6 * MM, 0.4 * MM, r=0.8 * MM, axis='Z',
                    center=(0, -(grille_d / 2 - 16) * MM, -4.6 * MM))
link(assign(badge, material("Badge (white)", srgb("#FAFAFA"), roughness=0.3)), vis)
frame = cylinder("Frame + driver (above ceiling)", cut_d / 2 * MM, depth * MM, center=(0, 0, depth / 2 * MM), verts=96)
link(assign(frame, material("Frame (black ABS)", srgb("#1B1B1B"), roughness=0.6)), hid)
finish("dali-phantom-e-ceiling", "audio-visual", vis, hid, [g, badge], [frame], f"DALI Phantom {args.finish}",
       mount='ceiling', variant=args.finish.lower(), no_render=not args.render, samples=args.samples, size_hint=0.45)

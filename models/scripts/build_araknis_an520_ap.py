"""Araknis Networks 520 series indoor access point (AN-520-AP-I), white, ceiling mount.

Source: spec-sheets/network-cameras/araknis-AN-520-AP-I_datasheet.pdf
  * 186.1 mm diameter x 39.5 mm; soft-domed white disc, small status LED
Ceiling at Z = 0, faces -Z.

Usage: python build_araknis_an520_ap.py [--render]
"""
DEFAULT_FINISH = "white"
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
vis = collection("Araknis AN-520-AP-I")
hid = collection("Araknis AN-520-AP-I - concealed")
R, D = 186.1 / 2 * MM, 39.5 * MM
white = material("Araknis housing (white)", srgb("#F3F3F1"), roughness=0.35)
body = cylinder("Body", R, D - 8 * MM, center=(0, 0, -(D - 8 * MM) / 2), verts=160, edge_bevel=12 * MM, bevel_segments=8)
link(assign(body, white), vis)
cap = dome("Domed face", R - 13 * MM, 8 * MM, center=(0, 0, -(D - 8 * MM) + 0.5 * MM), direction=-1, segments=160, rings=16)
link(assign(cap, white), vis)
led = cylinder("Status LED", 1.5 * MM, 0.3 * MM, center=(0, -R + 18 * MM, -D + 4.5 * MM), verts=24)
link(assign(led, material("LED (white)", srgb("#FFFFFF"), emission=(0.8, 0.9, 1.0), emission_strength=6)), vis)
bracket = cylinder("Mount bracket", 60 * MM, 4 * MM, center=(0, 0, 2 * MM))
link(assign(bracket, material("Bracket (white)", srgb("#E8E8E6"), 0.5)), hid)
finish("araknis-an-520-ap-i", "network-cameras", vis, hid, [body, cap, led], [bracket], "AN-520-AP-I",
       mount='ceiling', no_render=not args.render, samples=args.samples, size_hint=0.3)
